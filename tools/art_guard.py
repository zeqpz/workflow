"""Did a rework change drawings it was told to leave alone, and does every added picture say where it came from?

  python tools/art_guard.py BRANCH --base COMMIT [--repo DIR] [--in front,art] [--log docs/rework/log] [--also "brig\\.json$"]

For an owner who says "don't modify the art and don't replace it with script art". Compares BRANCH with COMMIT (the state before the rework) and fails
(exit 1) when a picture that shipped then is changed, renamed or deleted, or when an added one has no row in any .md under --log:

  | added picture path | source drawing | what was done |
  |---|---|---|
  | front/assets/worlds/bow.webp | front/assets/ui/card_red.webp | cut out along its ink line, nothing painted |

--also takes a pattern for files that are not pictures but carry the look (rig tables). Python standard library and git.
"""
import argparse, re, subprocess, sys
ap = argparse.ArgumentParser(); ap.add_argument("branch"); ap.add_argument("--base", required=True); ap.add_argument("--repo", default="."); ap.add_argument("--in", dest="folders", default="front,art")
ap.add_argument("--log", default="docs/rework/log"); ap.add_argument("--also", default="$^"); a = ap.parse_args()


def git(*args):
    r = subprocess.run(["git", "-C", a.repo, "-c", "core.quotepath=false", *args], capture_output=True, text=True, encoding="utf-8")
    if r.returncode: sys.exit(r.stderr.strip())
    return r.stdout


logs = [f for f in git("ls-tree", "-r", "--name-only", a.branch, a.log.rstrip("/") + "/").split("\n") if f.endswith(".md")]   # every stream's: a branch may hold merged ones
text = "\n".join(git("show", f"{a.branch}:{f}") for f in logs)
rows = dict(re.findall(r"^\|\s*`?([\w./ -]+\.(?:webp|png|jpe?g|svg|gif|avif))`?\s*\|\s*([^|]+?)\s*\|", text, re.M))
bad, added = [], 0
for ln in git("diff", "--no-renames", "--name-status", a.base, a.branch, "--", *a.folders.split(",")).splitlines():
    st, path = ln.split("\t", 1)
    if not re.search(r"\.(webp|png|jpe?g|svg|gif|avif)$", path) and not re.search(a.also, path): continue
    if st != "A": bad.append(f"{'changed' if st == 'M' else 'deleted'}: {path}")
    elif not any(path.endswith(k) for k in rows): bad.append(f"no source written down: {path}")
    else: added += 1
print(f"{a.branch}: {added} added pictures with a source, {len(bad)} problems"); print("\n".join(bad[:60])); sys.exit(bool(bad))
