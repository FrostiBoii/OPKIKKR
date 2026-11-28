#!/usr/bin/env bash
# Commit wijzigingen in data/ en push, met retry bij gelijktijdige wijzigingen.
set -e
git config user.name "opkikkr-bot"
git config user.email "opkikkr-bot@users.noreply.github.com"
git add data
if git diff --cached --quiet; then echo "geen wijzigingen"; exit 0; fi
git commit -m "${1:-data bijgewerkt}"
for i in 1 2 3 4 5; do
  git pull --rebase --autostash origin "${GITHUB_REF_NAME:-main}" && git push && exit 0
  sleep $((i * 5))
done
echo "push mislukt"; exit 1
