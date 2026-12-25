"""Would this push publish a private word? Looks inside every file version the commits bring along, pictures' hidden notes included.

    python tools/private_words.py origin/main..HEAD            what a push would add (every version, not only the last)
    python tools/private_words.py --tree HEAD                  everything in one commit
    python tools/private_words.py --files art/a.png b.md       files on disk
    python tools/private_words.py --files art/*.png --fix-png  ... and take the text notes out of the PNGs (pixels stay byte for byte)
        [--word WORD] (repeat it)   [--repo DIR]

It looks for this computer's user folder name by itself; add names, addresses or folder names with --word. Upper and lower case count as the
same, plain and UTF-16. Prints the files and never the words. Exit code 1 if anything was found. Python standard library and git.

Why: Blender writes the .blend's whole path into every PNG it renders ("File" text chunk), user folder and all. A look at the text files of
a diff does not find it, and a clean last commit does not help when an earlier one in the same push has it: then push one fresh commit.
In Blender: bpy.context.scene.render.use_stamp_filename = False.
"""
import argparse, glob, os, struct, subprocess, sys, zlib

NOTES = (b"tEXt", b"zTXt", b"iTXt", b"eXIf", b"tIME")
SIG = b"\x89PNG\r\n\x1a\n"


def chunks(b):
    i = 8
    while i + 12 <= len(b):
        n = struct.unpack(">I", b[i:i + 4])[0]
        yield b[i + 4:i + 8], b[i + 8:i + 8 + n], b[i:i + 12 + n]
        i += 12 + n


def unpacked(b):
    """A PNG's compressed notes as plain bytes (they cannot be searched as they lie in the file)."""
    out = []
    for kind, data, _ in chunks(b):
        if kind in (b"zTXt", b"iTXt"):
            for at in range(len(data)):
                if data[at:at + 1] == b"\x78":
                    try: out.append(zlib.decompressobj().decompress(data[at:], 1 << 20))
                    except zlib.error: continue
                    break
    return b"\0".join(out)


def found(b, words):
    low = b.lower()
    if any(w in low for w in words): return True
    return b.startswith(SIG) and any(w in unpacked(b).lower() for w in words)


def git(repo, *a, **k):
    return subprocess.run(["git", "-C", repo, *a], check=True, capture_output=True, **k).stdout


def blobs(repo, names):
    """names: [(object, path)] -> (path, bytes) for every file among them."""
    p = subprocess.Popen(["git", "-C", repo, "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    for oid, path in names:
        p.stdin.write(oid.encode() + b"\n"); p.stdin.flush()
        head = p.stdout.readline().split()
        if len(head) < 3: continue
        data = p.stdout.read(int(head[2])); p.stdout.read(1)
        if head[1] == b"blob": yield path, data
    p.stdin.close(); p.wait()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("range", nargs="?"); ap.add_argument("--tree"); ap.add_argument("--files", nargs="+")
    ap.add_argument("--word", action="append", default=[]); ap.add_argument("--repo", default="."); ap.add_argument("--fix-png", action="store_true")
    a = ap.parse_args()
    if sum(map(bool, (a.range, a.tree, a.files))) != 1: ap.error("give a range (A..B), --tree or --files")
    plain = [w.lower() for w in {os.path.basename(os.path.expanduser("~")), *a.word} if len(w) > 2]
    words = [w.encode(c) for w in plain for c in ("utf-8", "utf-16-le")]
    if a.files:
        paths = [p for f in a.files for p in (glob.glob(f, recursive=True) or [f]) if os.path.isfile(p)]
        items = ((p, open(p, "rb").read()) for p in paths)
    elif a.tree:
        rows = [r.split("\t", 1) for r in git(a.repo, "ls-tree", "-r", "-z", a.tree).decode("utf-8", "replace").split("\0") if r]
        items = blobs(a.repo, [(r[0].split()[2], r[1]) for r in rows])
    else:
        rows = git(a.repo, "rev-list", "--objects", a.range).decode("utf-8", "replace").splitlines()
        items = blobs(a.repo, [(r.split(" ", 1) + [""])[:2] for r in rows if " " in r])
        for line in git(a.repo, "log", "--format=%h%x00%an %ae %cn %ce %B%x01", a.range).split(b"\x01"):
            h, _, text = line.strip().partition(b"\0")
            if any(w in text.lower() for w in words): print("commit message or author:", h.decode()); a.said = True
    n, bad = 0, []
    for path, data in items:
        n += 1
        if found(data, words) or any(w in path.lower() for w in plain if not a.files): bad.append(path)
    for p in sorted(set(bad)): print("private word in", p)
    if a.fix_png and a.files:
        done = 0
        for p in bad:
            b = open(p, "rb").read()
            if not b.startswith(SIG): continue
            c = SIG + b"".join(raw for kind, _, raw in chunks(b) if kind not in NOTES)
            assert [d for k, d, _ in chunks(b) if k == b"IDAT"] == [d for k, d, _ in chunks(c) if k == b"IDAT"]
            open(p + ".tmp", "wb").write(c); os.replace(p + ".tmp", p); done += 1
        print(done, "pictures cleaned; look again before you commit")
    print(f"{n} file versions looked at, {len(set(bad))} with a private word")
    return 1 if bad or getattr(a, "said", False) else 0


if __name__ == "__main__": sys.exit(main())
