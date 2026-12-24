#!/usr/bin/env python3
"""공유 카드(1200×630) → pixel/icons/og.png.  그림을 바꾸면 주소 뒤 ?v= 도 올려야 카카오톡이 새로 읽는다.
카카오톡은 위아래를 잘라 2:1 로 보여주니 중요한 것은 위아래 12칸 안쪽에 둔다."""
import os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_pixel_town as t
A = 'pixel/assets/'; t.W = 240                                        # 지도를 옆으로 넓혀 그린다
im, _ = t.scene(False, ('store', 'table')); X, Y = 0, 290; im = im.crop((X, Y + t.TY, X + 240, Y + t.TY + 126))
I = lambda n: Image.open(A + n + '.png').convert('RGBA')
def shadow(cx, y, w):
    o = Image.new('RGBA', im.size)
    for x, j, k in ((2, 0, w-4), (0, 1, w), (0, 2, w), (2, 3, w-4)): o.paste((58, 60, 50, 72), (cx - w//2 + x, y + j, cx - w//2 + x + k, y + j + 1))
    im.alpha_composite(o)
hx, hy = 97, 102; shadow(hx, hy - 1, 18); shadow(hx - 25, hy + 3, 18)
for n in ('wear_check', 'hair_bun'): im.alpha_composite(I(n).crop((0, 0, 56, 48)), (hx - 25, hy - 45))
im.alpha_composite(I('cat').crop((0, 0, 30, 28)), (hx - 40, hy - 21))
logo = I('logo'); im.alpha_composite(logo, (240 - logo.width - 4, 9))
im = im.resize((1200, 630), 0).convert('RGB'); im.quantize(200, dither=0).save('pixel/icons/og.png', optimize=True); print(os.path.getsize('pixel/icons/og.png'))
