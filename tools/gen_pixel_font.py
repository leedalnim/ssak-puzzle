#!/usr/bin/env python3
"""작은 글씨용 도트 글꼴: Galmuri9(보통 굵기)를 반 칸 굵게 하고, 자주 쓰는 한글 2350자와 게임 속 글자만 남긴다.

    python3 -I tools/gen_pixel_font.py <Galmuri9.woff2>      # npm 의 galmuri 꾸러미 안 dist/ 에 있다 (OFL)
"""
import glob, sys
from fontTools import subset
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

HALF = 50                                              # 글꼴 한 칸 = 100
want = {chr(c) for c in range(32, 127)} | {bytes((a, b)).decode('euc-kr') for a in range(0xB0, 0xC9) for b in range(0xA1, 0xFF)}
for f in glob.glob('pixel/*.js') + glob.glob('pixel/*.html') + glob.glob('pixel/**/*.json', recursive=True): want |= set(open(f, encoding='utf-8').read())
f = TTFont(sys.argv[1]); o = subset.Options(); o.layout_features = []; o.hinting = False
s = subset.Subsetter(o); s.populate(text=''.join(want)); s.subset(f)
gs, new = f.getGlyphSet(), {}
for n in f.getGlyphOrder():
    r, p = DecomposingRecordingPen(gs), TTGlyphPen(None); gs[n].draw(r); r.replay(p); r.replay(TransformPen(p, (1, 0, 0, 1, HALF, 0))); new[n] = p.glyph()
for n, g in new.items():
    f['glyf'][n] = g
    if g.numberOfContours > 0: g.flags[0] |= 0x40      # 겹친 윤곽 표시
f['OS/2'].usWeightClass = 700
f.flavor = 'woff2'; f.save('pixel/assets/Galmuri9-Half.woff2'); print(len(new), '자')
