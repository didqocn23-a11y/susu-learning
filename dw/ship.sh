#!/usr/bin/env bash
# 커밋 + 푸시 + 텔레그램 발송. 사용법: bash dw/ship.sh 파일 "커밋 메시지" ["텔레그램 제목"]
set -e
FILE="$1"; MSG="$2"; TITLE="${3:-}"
REPO="github.com/didqocn23-a11y/susu-learning.git"

git add germany-study
git -c user.name="DW News Bot" -c user.email="dw-news-bot@users.noreply.github.com" commit -q -m "$MSG"

if [ -n "$GH_TOKEN" ]; then
  # 토큰을 설정에 남기지 않고 이번 푸시에만 쓴다
  git push -q "https://x-access-token:${GH_TOKEN}@${REPO}" master 2>&1 | tail -3 || echo "push 실패"
else
  echo "GH_TOKEN 없음: 로컬 커밋만 완료"
fi
git log --oneline -1

if [ -n "$TITLE" ]; then
  python3 -I "$(dirname "$0")/send.py" "$FILE" "$TITLE"
else
  python3 -I "$(dirname "$0")/send.py" "$FILE"
fi
