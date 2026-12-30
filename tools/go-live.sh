#!/bin/bash
# Publishes the app that is committed and built (app/dist), and waits until it can be seen:  bash tools/go-live.sh
# Then come the teachers: `library.py build` in each repository, commit, and push `main`; a GitHub Action makes their site.
cd "$(dirname "$0")/.." || exit 1
root=$(cd "$(git rev-parse --git-common-dir)/.." && pwd)
# Nothing of whoever works here goes out: their words, their address, the folders of their computer (docs/lessons-learnt.md)
said=$(git grep -nIiE "the owner (wants|said|asked|likes|of the app)|[/\\\\]Users[/\\\\]|$(git config user.email)" -- . ':!tools/go-live.sh' ':!app/src/core/academy')
[ -z "$said" ] || { echo "personal, not to be published:"; echo "$said" | cut -c1-200; exit 1; }
[ -f app/dist/sw.js ] || { echo "app/dist is not whole: npm run build"; exit 1; }
"$root/tools/.venv/Scripts/python" tools/publish.py 2>&1 | tail -1
git push -q --force-with-lease origin gh-pages || exit 1
branch=$(git branch --show-current)
git push -q origin "$branch:master" || exit 1
[ "$branch" = master ] || git -C "$root" merge -q --ff-only "$branch"
mine=$(ls app/dist/assets | grep '^index-.*js$')
for _ in $(seq 1 40); do
  live=$(curl -s "https://tutti-academy.github.io/?$RANDOM" | grep -o 'index-[A-Za-z0-9_-]*\.js' | head -1)
  [ -n "$live" ] && grep -q -- "$live" <<<"$mine" && { echo "live: $live"; exit 0; }
  sleep 4
done
echo "still the one of before: $live, and it should be $mine"
exit 1
