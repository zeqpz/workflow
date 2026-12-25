"""Is every file on Engine exactly the pushed commit's? One fingerprint over the whole bundle, both sides, nothing downloaded.

    python tools/engine_upload/bundle_sha.py REPO COMMIT front=frontend/ --team TEAM --game SLUG [--skip REGEX ...]
    python tools/engine_upload/bundle_sha.py REPO COMMIT front=frontend/ --since OLD_COMMIT       which files to upload

The fingerprint is the SHA-256 of the sorted "key md5" lines. Engine's scratch listing gives the same MD5 as each file's etag, so the
script printed here, run in the logged-in studio tab (.../games/<slug>/files), works out the same number from the listing and answers only
{files, sameAsGit}. Use it when the upload script's dry run crawls: it downloads the whole repo from raw GitHub, which slows down after a
few hundred files (2026-12-24: 193 in the first minute, then 10 to 20 per half minute). Upload with CFG.only = the --since list, then run this.
Test pages and mock_rgs.py are left out as in github_upload_tab.js; give the game's own exceptions with --skip. Standard library and git."""
import argparse, hashlib, json, re, subprocess, sys

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("repo"); ap.add_argument("commit"); ap.add_argument("part", help="bundle=folder, e.g. front=frontend/")
ap.add_argument("--team", default="YOUR-TEAM"); ap.add_argument("--game", default="YOUR-GAME-SLUG")
ap.add_argument("--skip", action="append", default=[]); ap.add_argument("--since")
a = ap.parse_args()
bundle, folder = a.part.split("="); folder = folder.rstrip("/") + "/"
SKIP = [re.compile(r) for r in (r"(^|/)__pycache__/", r"(^|/)mock_rgs\.py$", r"^[^/]*/[^/]*_test\.html$", *a.skip)]
git = lambda *x, **k: subprocess.run(["git", "-C", a.repo, *x], check=True, capture_output=True, **k).stdout
keep = lambda p: not any(s.search(p) for s in SKIP)
key = lambda p: bundle + "/" + p[len(folder):]

if a.since:
    out = git("diff", "--name-status", "--no-renames", "-z", a.since, a.commit, "--", folder).decode().split("\0")
    rows = [(s, p) for s, p in zip(out[::2], out[1::2]) if keep(p)]
    print("only:", json.dumps([key(p) for s, p in rows if s != "D"]))
    print("gone from the commit (stale on Engine):", json.dumps([key(p) for s, p in rows if s == "D"]))
    sys.exit()

files = [(r.split("\t")[0].split()[2], r.split("\t")[1]) for r in git("ls-tree", "-r", "-z", a.commit, folder).decode().split("\0") if r]
files = [(h, p) for h, p in files if keep(p)]
data, at, lines = git("cat-file", "--batch", input="".join(h + "\n" for h, _ in files).encode()), 0, []
for h, p in files:
    nl = data.index(b"\n", at); n = int(data[at:nl].split()[2]); at = nl + 1 + n + 1
    lines.append(f"{key(p)} {hashlib.md5(data[nl + 1:nl + 1 + n]).hexdigest()}")
lines.sort(key=str.encode)
sha = hashlib.sha256("\n".join(lines).encode()).hexdigest()
print(f"{len(lines)} files  {sha}\n\nIn the studio tab:\n")
print(f"""const li = await (await fetch('/api/file/game/{a.team}/{a.game}/scratch/{bundle}')).json(), en = new TextEncoder();
const cmp = (a, b) => {{ const x = en.encode(a), y = en.encode(b); for (let i = 0; i < Math.min(x.length, y.length); i++) if (x[i] !== y[i]) return x[i] - y[i]; return x.length - y.length; }};
const rows = li.map(f => f.key + ' ' + String(f.etag).replace(/"/g, '')).sort(cmp);
const h = [...new Uint8Array(await crypto.subtle.digest('SHA-256', en.encode(rows.join('\\n'))))].map(b => b.toString(16).padStart(2, '0')).join('');
JSON.stringify({{ files: li.length, sameAsGit: h === '{sha}' }})""")
