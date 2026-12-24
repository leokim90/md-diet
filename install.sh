#!/bin/sh
# md-diet 스킬을 ~/.claude/skills/ 에 설치한다. 압축을 푼 폴더에서 실행: sh install.sh
set -e
src="$(cd "$(dirname "$0")" && pwd)/skills/md-diet"
dst="$HOME/.claude/skills/md-diet"
[ -f "$src/SKILL.md" ] || { echo "skills/md-diet 폴더를 찾지 못했습니다. 압축을 푼 폴더에서 실행하세요."; exit 1; }
command -v python3 >/dev/null || { echo "python3 가 필요합니다 (3.9 이상)."; exit 1; }
mkdir -p "$HOME/.claude/skills"
# 이미 설치돼 있으면 지우지 않고 skills 폴더 밖으로 옮긴다(안에 두면 스킬이 두 개로 잡힌다)
if [ -e "$dst" ]; then
  old="$HOME/.claude/md-diet.old-$(date +%Y%m%d-%H%M%S)"
  mv "$dst" "$old"
  echo "기존 설치본을 옮겼습니다: $old"
fi
cp -R "$src" "$dst"
echo "설치했습니다: $dst"
echo "Claude Code 를 새로 열고 프로젝트 폴더에서 \"CLAUDE.md 줄여줘\" 라고 말하세요."
echo "먼저 크기만 보려면: python3 \"$dst/scripts/diet.py\" measure"
