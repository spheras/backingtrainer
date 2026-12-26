"""Puts the built app in the local gh-pages branch, in a folder of its own. It never pushes.
  python tools/publish.py [folder]     (default: v2; run `npm run build` in app/ first)
Everything else in the branch stays as it is. Then:  git push origin gh-pages"""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from bt import library

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "app/dist"
WHERE = sys.argv[1] if len(sys.argv) > 1 else "v2"
HOLD = {
    f.parent.name
    for f in (DIST / "content").glob("*/piece.json")
    if json.loads(f.read_text(encoding="utf8")).get("private")
}  # still under copyright: only for the copy at home


def git(*a, cwd=ROOT):
    return subprocess.run(
        ["git", *a], cwd=cwd, check=True, capture_output=True, text=True, encoding="utf8"
    ).stdout.strip()


assert (DIST / "index.html").exists(), "build it first: npm run build"
assert HOLD, "which pieces are private is not known: python -m bt.legacy"
assert WHERE.strip("/. ") == WHERE and WHERE, "a folder is needed"
if subprocess.run(
    ["git", "rev-parse", "-q", "--verify", "refs/heads/gh-pages"], cwd=ROOT, capture_output=True
).returncode:
    git("branch", "gh-pages", "origin/gh-pages")
tmp = Path(tempfile.mkdtemp(prefix="bt-pages-")) / "site"
git("worktree", "add", str(tmp), "gh-pages")
try:
    to = tmp / WHERE
    shutil.rmtree(to, ignore_errors=True)
    shutil.copytree(DIST, to, ignore=lambda d, n: [x for x in n if Path(d).name == "content" and x in HOLD])
    i = to / "content/index.json"
    d = json.loads(i.read_text(encoding="utf8"))
    d["pieces"] = [p for p in d["pieces"] if p["id"] not in HOLD]
    i.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf8")
    (tmp / ".nojekyll").touch()
    # The titles in Spanish, and what each score asks for (app/scripts/traits.ts)
    for name in ("es", "traits"):
        e = to / f"content/{name}.json"
        e.write_text(
            json.dumps(
                {k: v for k, v in json.loads(e.read_text(encoding="utf8")).items() if k not in HOLD},
                ensure_ascii=False,
                separators=(",", ":"),
            ),
            encoding="utf8",
        )
    library.seal(to / "content")  # the lists have just changed
    git("-c", "core.autocrlf=false", "add", "-A", "-f", WHERE, ".nojekyll", cwd=tmp)
    outside = [
        f
        for f in git("diff", "--cached", "--name-only", cwd=tmp).splitlines()
        if not f.startswith(WHERE + "/") and f != ".nojekyll"
    ]
    assert not outside, outside
    if git("status", "--porcelain", cwd=tmp):
        git("commit", "-m", f"BackingTrainer 2 in /{WHERE}/ ({git('rev-parse', '--short', 'HEAD')})", cwd=tmp)
    size = sum(f.stat().st_size for f in to.rglob("*") if f.is_file())
    print(
        f"{len(d['pieces'])} pieces, {size / 1e6:.0f} MB in gh-pages:/{WHERE}/, commit {git('rev-parse', '--short', 'gh-pages')}. Not pushed."
    )
finally:
    git("worktree", "remove", "--force", str(tmp))
