#!/usr/bin/env bash
set -euo pipefail

REPO_NAME="yijianclass-仪器工作原理-skill"

read -r -p "GitHub username: " GH_USER
if [ -z "$GH_USER" ]; then
  echo "ERROR: GitHub username is required." >&2
  exit 1
fi

git branch -M main
git remote remove origin 2>/dev/null || true
git remote add origin "https://github.com/${GH_USER}/${REPO_NAME}.git"
echo "Pushing to https://github.com/${GH_USER}/${REPO_NAME}.git"
git push -u origin main
