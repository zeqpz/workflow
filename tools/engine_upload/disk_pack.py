"""Route D, step 1: pack what an Engine upload still needs into files the dashboard tab can take, straight from a local commit (no GitHub).

  python tools/engine_upload/disk_pack.py COMMIT OUT_DIR --repo DIR --front front [--bundle front] [--have LISTING.json] [--only path,path] [--max 9]
  python tools/engine_upload/disk_pack.py - OUT_DIR --folder dist                  a finished build that is not in git (Vite's dist)

COMMIT   what goes up. The bytes are the git blobs (LF), never the working tree's: Engine's etags are their MD5s.
--front  the folder of the repo that is the bundle's root; --bundle front|math is its name on Engine.
--skip   a pattern for files that are not part of the game (default: mock_rgs.py, __pycache__, *_test.html).
--have   what is there now: [[key, etag], ...], written by disk_upload_tab.js; only what differs is packed. Without it everything is.
--max    MB a file: the browser tool's file_upload takes about 10 MB at a time.

Writes OUT_DIR/part1.bin, part2.bin, ... and prints the lines to paste into disk_upload_tab.js: each part's SHA-256 and the SHA-256 of the whole list.
A part is: 4 bytes (little endian) length of the head, the head as JSON {"all": [[key, size, md5], ...], "send": [...]}, then the files' bytes in order.
Python standard library and git.
"""
import argparse, hashlib, json, os, re, subprocess
ap = argparse.ArgumentParser(); ap.add_argument("commit"); ap.add_argument("out"); ap.add_argument("--repo", default="."); ap.add_argument("--front", default="front"); ap.add_argument("--bundle", default="front")
ap.add_argument("--folder"); ap.add_argument("--have"); ap.add_argument("--only"); ap.add_argument("--skip", default=r"(^|/)(mock_rgs\.py$|__pycache__/|[^/]*_test\.html$)"); ap.add_argument("--max", type=float, default=9); a = ap.parse_args()
root = a.front.strip("/") + "/"
git = lambda *x, **k: subprocess.run(["git", "-C", a.repo, *x], capture_output=True, check=True, **k).stdout
files = []   # [key on Engine, blob]
for rec in [] if a.folder else git("ls-tree", "-r", "-z", a.commit, root).decode("utf-8").split("\0"):
    if rec:
        meta, path = rec.split("\t", 1)
        if not re.search(a.skip, path): files.append([f"{a.bundle}/" + path[len(root):], meta.split()[2]])
body = {}
for d, _, names in os.walk(a.folder) if a.folder else []:
    for n in names:
        path = os.path.relpath(os.path.join(d, n), a.folder).replace("\\", "/")
        if not re.search(a.skip, path) and "/." not in "/" + path: body[f"{a.bundle}/{path}"] = open(os.path.join(d, n), "rb").read()
if not files and not body: raise SystemExit(f"nothing in {a.folder}" if a.folder else f"nothing under {root} in {a.commit}")
raw, at = git("cat-file", "--batch", input="".join(b + "\n" for _, b in files).encode()) if files else b"", 0
for key, blob in files:
    end = raw.index(b"\n", at); size = int(raw[at:end].split()[2]); body[key] = raw[end + 1:end + 1 + size]; at = end + 2 + size
every = sorted([k, len(b), hashlib.md5(b).hexdigest()] for k, b in body.items())
have = dict((k, e.strip('"')) for k, e in json.load(open(a.have, encoding="utf-8"))) if a.have else {}
send = [r for r in every if have.get(r[0]) != r[2] and (not a.only or r[0] in a.only.split(","))]
extra = sorted(set(have) - set(body))
parts, room = [[]], 0
for r in send:
    if parts[-1] and room + r[1] > a.max * 1e6: parts.append([]); room = 0
    parts[-1].append(r); room += r[1]
os.makedirs(a.out, exist_ok=True); shas = []
if send:
    for i, p in enumerate(parts, 1):
        head = json.dumps({"all": every, "send": p}, separators=(",", ":")).encode(); data = len(head).to_bytes(4, "little") + head + b"".join(body[r[0]] for r in p)
        open(os.path.join(a.out, f"part{i}.bin"), "wb").write(data); shas.append(hashlib.sha256(data).hexdigest()); print(f"part{i}.bin  {len(p)} files  {len(data) / 1e6:.2f} MB")
print(f"{len(every)} files in the build, {len(send)} to send ({sum(r[1] for r in send) / 1e6:.2f} MB), {len(extra)} on Engine that the build does not have", *extra[:20], sep="\n  ")
print("\nPaste into disk_upload_tab.js:\n  shas:", json.dumps(shas) + ",\n  files:", len(send))
