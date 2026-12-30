"""cards.html 의 카드를 한 장씩 1080×1080 PNG 로 저장한다 (macOS Quick Look 사용).

실행: python3 instagram_cards_src/render.py
결과: instagram_cards/01.png, 02.png, ...
"""
import pathlib
import re
import shutil
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "instagram_cards_src" / "cards.html"
OUT = ROOT / "instagram_cards"
SIZE = 1080
# Quick Look 은 항상 1024px 폭으로 그린 뒤 -s 크기로 확대하므로, 카드를 1024px 에 맞게 축소해 둔다
QL_VIEWPORT = 1024

html = SRC.read_text(encoding="utf-8")
count = len(re.findall(r'<section class="card', html))
OUT.mkdir(exist_ok=True)

with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    for n in range(1, count + 1):
        # n번째 카드만 화면 전체(1080×1080)에 보이도록 덮어쓰는 스타일
        only = (
            "body{display:block;padding:0;background:none;overflow:hidden}"
            ".card{display:none;transform:scale(%f);transform-origin:0 0}"
            ".card:nth-of-type(%d){display:flex}" % (QL_VIEWPORT / SIZE, n)
        )
        page = tmp / f"{n:02d}.html"
        page.write_text(html.replace("</style>", only + "</style>", 1), encoding="utf-8")
        subprocess.run(["qlmanage", "-t", "-s", str(SIZE), "-o", str(tmp), str(page)],
                       check=True, capture_output=True)
        shutil.move(tmp / f"{n:02d}.html.png", OUT / f"{n:02d}.png")
        print(OUT / f"{n:02d}.png")
