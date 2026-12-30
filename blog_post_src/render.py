"""images.html 의 이미지를 1200×675 PNG 로 저장한다 (macOS Quick Look + sips 사용).

실행: python3 blog_post_src/render.py
결과: blog_post/02.png, 04.png, 06.png (각 <section> 의 data-out 값이 파일명)

Quick Look 은 1024px 폭의 정사각형으로 그린 뒤 -s 크기로 확대하므로,
이미지를 1024px 폭에 맞게 축소해 1200×1200 으로 받는다.
sips -c 는 가운데를 기준으로 자르므로(위에서 262px 지점부터), 이미지를 그 위치에 놓는다.
"""
import pathlib
import re
import shutil
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "blog_post_src" / "images.html"
OUT = ROOT / "blog_post"
W, H = 1200, 675
QL_VIEWPORT = 1024
CROP_TOP = (W - H) // 2  # sips 가운데 자르기가 시작하는 행 (262)

html = SRC.read_text(encoding="utf-8")
names = re.findall(r'<section class="img[^"]*" data-out="(\d+)"', html)
OUT.mkdir(exist_ok=True)

with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    for n, name in enumerate(names, start=1):
        # n번째 이미지만 페이지 왼쪽 위에 보이도록 덮어쓰는 스타일
        only = (
            "body{display:block;padding:0;background:#fff;overflow:hidden}"
            ".img{display:none;transform:translateY(%fpx) scale(%f);transform-origin:0 0}"
            ".img:nth-of-type(%d){display:flex}" % (CROP_TOP * QL_VIEWPORT / W, QL_VIEWPORT / W, n)
        )
        page = tmp / f"{name}.html"
        page.write_text(html.replace("</style>", only + "</style>", 1), encoding="utf-8")
        subprocess.run(["qlmanage", "-t", "-s", str(W), "-o", str(tmp), str(page)],
                       check=True, capture_output=True)
        png = tmp / f"{name}.html.png"
        subprocess.run(["sips", "-c", str(H), str(W), str(png)],
                       check=True, capture_output=True)
        shutil.move(png, OUT / f"{name}.png")
        print(OUT / f"{name}.png")
