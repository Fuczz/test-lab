#!/usr/bin/env bash
# Luu thay doi vao Git (nhat ky kiem toan) roi bao cao vao Issue
set -euo pipefail
git config user.name "ai-agent"
git config user.email "ai-agent@users.noreply.github.com"
mkdir -p pending
git add -A data pending
git diff --cached --quiet || { git commit -qm "agent: issue #$ISSUE_NUMBER"; git pull -q --rebase; git push -q; }
gh label create approved --color 0E8A16 --force
gh issue comment "$ISSUE_NUMBER" --body-file result.md
