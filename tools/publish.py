"""Puts the built app in the local gh-pages branch. It never pushes.
  python tools/publish.py     (run `npm run build` in app/ first)
The first version of the app stays beside it, in old/. Then:  git push --force-with-lease origin gh-pages"""

import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from bt import library

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "app/dist"
KEPT = {".git", ".nojekyll", "old"}  # what is not of the app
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
if subprocess.run(
    ["git", "rev-parse", "-q", "--verify", "refs/heads/gh-pages"], cwd=ROOT, capture_output=True
).returncode:
    git("branch", "gh-pages", "origin/gh-pages")
tmp = Path(tempfile.mkdtemp(prefix="bt-pages-")) / "site"
# As it is there: with the line ends of Windows, old/ would look changed
git("-c", "core.autocrlf=false", "worktree", "add", str(tmp), "gh-pages")
try:
    assert (tmp / "old").is_dir(), "the first version is not in old/"
    assert not KEPT & {x.name for x in DIST.iterdir()}, "the app would write over what is not its own"
    for x in tmp.iterdir():
        if x.name not in KEPT:
            shutil.rmtree(x) if x.is_dir() else x.unlink()
    shutil.copytree(
        DIST,
        tmp,
        dirs_exist_ok=True,
        ignore=lambda d, n: [x for x in n if Path(d).name == "content" and x in HOLD],
    )
    i = tmp / "content/index.json"
    d = json.loads(i.read_text(encoding="utf8"))
    d["pieces"] = [p for p in d["pieces"] if p["id"] not in HOLD]
    i.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf8")
    (tmp / ".nojekyll").touch()
    # The titles in Spanish, and what each score asks for (app/scripts/traits.ts)
    for name in ("es", "traits"):
        e = tmp / f"content/{name}.json"
        e.write_text(
            json.dumps(
                {k: v for k, v in json.loads(e.read_text(encoding="utf8")).items() if k not in HOLD},
                ensure_ascii=False,
                separators=(",", ":"),
            ),
            encoding="utf8",
        )
    library.seal(tmp / "content")  # the lists have just changed
    git("-c", "core.autocrlf=false", "add", "-A", "-f", ".", cwd=tmp)
    assert not git("diff", "--cached", "--name-only", "--", "old", cwd=tmp), "old/ has changed"
    # One commit and nothing behind it: each version of the pieces would weigh for ever, and what matters is in master
    title = f"Tutti Academy ({git('rev-parse', '--short', 'HEAD')})"
    alone = git("commit-tree", git("write-tree", cwd=tmp), "-m", title, cwd=tmp)
    git("reset", "--soft", alone, cwd=tmp)
    size = sum(f.stat().st_size for f in tmp.rglob("*") if f.is_file() and f.name != ".git")
    print(
        f"{len(d['pieces'])} pieces, {size / 1e6:.0f} MB in gh-pages, commit {git('rev-parse', '--short', 'gh-pages')}. Not pushed."
    )
finally:
    git("worktree", "remove", "--force", str(tmp))
