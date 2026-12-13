"""텔레그램으로 마크다운 파일을 보낸다. 사용법: python3 -I dw/send.py 파일 [맨 앞 제목]"""
import os, sys, json, urllib.request, urllib.parse

tok, cid = os.environ.get("TELEGRAM_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
if not tok or not cid:
    print("telegram: 토큰 없음, 건너뜀"); sys.exit(0)

text = open(sys.argv[1], encoding="utf-8").read().replace("**", "*")
if len(sys.argv) > 2:
    text = sys.argv[2] + "\n\n" + text

# "## " 섹션 단위로 3900자 이하 덩어리로 나눈다 (텔레그램 한도 4096자)
chunks, cur = [], ""
for part in text.split("\n## "):
    seg = part if not cur and not chunks else "## " + part
    if cur and len(cur) + len(seg) + 1 > 3900:
        chunks.append(cur); cur = seg
    else:
        cur = cur + "\n" + seg if cur else seg
if cur:
    chunks.append(cur)

def send(c, md):
    d = {"chat_id": cid, "text": c}
    if md:
        d["parse_mode"] = "Markdown"
    try:
        r = urllib.request.urlopen(f"https://api.telegram.org/bot{tok}/sendMessage",
                                   urllib.parse.urlencode(d).encode(), timeout=30)
        return json.load(r).get("ok")
    except Exception:
        return False

res = [send(c, True) or send(c, False) for c in chunks]
print(f"telegram: {sum(map(bool, res))}/{len(res)} 전송 성공")
