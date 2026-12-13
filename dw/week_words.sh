#!/usr/bin/env bash
# 지난 7일 daily 파일에서 '오늘의 큰 그림'과 단어 줄만 뽑는다.
SINCE="$(TZ=Asia/Seoul date -d '-7 days' +%Y-%m-%d)"
for f in $(ls germany-study/daily/*.md 2>/dev/null | sort | tail -n 7); do
  d="$(basename "$f" .md)"
  [[ "$d" > "$SINCE" ]] || continue
  echo "### $d"
  grep -h -A1 '^## 오늘의 큰 그림' "$f"
  grep -h -A2 '^  - \*\*' "$f"
done
