#!/usr/bin/env bash
# Приглашает участников с правом записи (push) в ParallelNoMinded/ai4business.
# Нужны: GitHub CLI (gh), вход владельцем репозитория (gh auth login).
# GitHub приглашает в личный репозиторий только по логину, не по email.
# Файл со списком логинов (по одному в строке) в репозиторий не коммитим: он в .gitignore.
#   ./scripts/invite_collaborators.sh collaborators.txt
set -euo pipefail
REPO="ParallelNoMinded/ai4business"
LIST="${1:-collaborators.txt}"
grep -v '^\s*#' "$LIST" | sed 's/\s//g' | grep -v '^$' | sort -u | while read -r login; do
  if gh api -X PUT "repos/$REPO/collaborators/$login" -f permission=push >/dev/null 2>&1; then
    echo "приглашён: $login"
  else
    echo "ОШИБКА: $login (проверьте логин)" >&2
  fi
done
