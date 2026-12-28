"""고양이가 쓰는 것. acc_이름.png 한 칸(30×28), 고양이 그림(cat.png) 위에 그대로 겹친다. gen_pixel_acc.build() 가 부른다.

고양이 자리: 귀 x5~9·14~18 y9~12, 머리 x4~19, 눈 x8·15 y16~17, 코 y18, 가슴 y20~24. 가운데는 x11.5.
"""
from PIL import Image
OUT = 'pixel/assets/'; N4 = ((1,0), (-1,0), (0,1), (0,-1))
P = {'k':'#3b2430','r':'#e0565e','R':'#b23a4c','p':'#ffb3c4','P':'#ee7f9a','w':'#fffaf0','W':'#ddd3d6','y':'#ffd04a','Y':'#d9942c','b':'#6fa3dc','B':'#4a74b4','g':'#8cc866','G':'#5c9a4a',
     's':'#f6d98e','S':'#dcae5c','n':'#b9764a','N':'#84492c','v':'#a98be0','V':'#7a5cb8','c':'#7fe0e8','C':'#3fa8c0','d':'#4b4660','D':'#75708c','o':'#f4a860','t':'#3f9470','T':'#2f7056','x':'#b4e6f6','X':'#74bcdc'}
hx = lambda c: tuple(int(c[i:i+2], 16) for i in (1, 3, 5)) + (255,)
# 이름: [(그림, 왼쪽 위 x, y, 테두리)]. 점은 빈칸
HATS = {
 # 별 60개 선물
 'cnight': [(["....vvvvv.....","..vvvyvvvvvv..",".vvvvvvvyvvvV.","vvyvvvvvvvvVVV"], 5, 7, 1), (["wwwwwwwwwwwwww"], 5, 11, 1), ([".yy","yyy","yy."], 18, 8, 1)],
 'conigiri': [(["....ww....","...wwww...","..wwwwwW..",".wwwddwwW.","wwwwddwwwW","wwwwddwwwW"], 7, 6, 1)],
 'cparfait': [(["....r.....","...rrr....","...www....",".wwwwwwW..","pPpppPppPp","wwwwwwwwww"], 7, 6, 1)],
 'ccake': [(["....gg....","...rrrr...","....rr....","wwwwwwwwww","ssrssrssrs","wwwwwwwwww"], 7, 6, 1)],
 'cduck': [(["....yy....","..yyyyyy..",".yyyyyyyy.","yykyyyykyy","yyyyooyyyy","YYYooooYYY"], 7, 6, 1)],
 'chero': [(["....rrr...","..rrRrrR..","..WWWWWW..",".WwwWWWWW.","WWwWWWWWWW","yyyybbyyyy"], 7, 6, 1)],
 'cpencil': [(["....dd....","...sdds...","..ssssss..",".ssssssSS.","yyYyyyYyyY","yyYyyyYyyY","PPPPPPPPPP"], 7, 5, 1)],
 'ccone': [(["w....................C","cw..................cC","cw..................cC","cw..................cC","cw..................cC",".cw................cC.",".cw................cC.",".cw................cC.","..cw..............cC..","..cw..............cC..","..cww............ccC..","...ccwwwwwwwwwwcccC...","....bbbbbbbyybbbbb...."], 1, 8, 1)],
 'ccomet': [(["....yy....","....yy..c.","yyyyyyyy.c",".yywyyyYc.","..yyyyYc..","..yyYyyY..",".yY...yYY."], 7, 5, 1)],
 'ctulip': [(["p...pp...p","pp.pppp.pp","pwpPwpPppp","pwppwppPpP","ppppppppPP",".GggGGggG."], 7, 6, 1)],
 'cbubble': [(["......xx..",".xx..xwxX.","xwxX.xxxX.","xxxXxxXXxx","xwwxxxxwxX","xwxxXxxxxX",".XXXXXXXX."], 7, 5, 1)],
 'cking': [(["....yy....","...ywyy...","yyyywyyyyY",".yywyyyyY.","..yyyyyY..",".yyyYYyyY.",".yY....YY."], 7, 5, 1)],
 'csprout': [([".gg...gg.","gggg.gggg",".ggGgGgg.","...gGg...","....G....","....G...."], 7, 4, 1)],
 'cribbon': [(["ppp....ppp","pPPp..pPPp","pPPPrrPPPp","pPPPrrPPPp","pPPp..pPPp",".pp....pp."], 7, 5, 1)],
 'cflower': [(["..w....p....y..",".www..ppp..yyy.",".wyw..pyp..yoy.","gwwwggpppggyyyg",".GgGggGgGggGgG."], 4, 7, 1)],
 'cstraw': [(["....ssssss....","...sSssssSs...","...ssssSsss...","...rrrrrrrr...","ssssssssssssss","SsSssSsSssSsSS"], 5, 6, 1)],
 'cparty': [(["..yy..","..yy..","..pp..",".pppb.",".bppp.",".pppy.","yppppp","pppbpp"], 9, 3, 1), (["wWwWwWwW"], 8, 11, 0)],
 'csanta': [(["....rrrr....","...rrrrrrr..","..rrrrrRrrr.",".rrrrrrrRRrr",".rrrrrrrr.RR","rrrrrrrrr..."], 6, 5, 1), (["wwwwwwwwwwwwww",".wWwwWwwWwwWw."], 5, 11, 1), ([".ww.","wwww","wwWw",".WW."], 17, 8, 1)],
 'ccrown': [(["y...yy...y","yy.yyyy.yy","yyyyyyyyyy","yryybbyyry","YYYYYYYYYY"], 7, 6, 1)],
 'calba': [(["...tttttt...","..tttwwttt..","..tttwwttt..",".tttttttttt.","TTTTTTTTTTTT"], 6, 7, 1), ([".TTTTTTTTTT."], 6, 12, 1)],
 'cberet': [([".....N......","...nnnnnnn..",".nnnnnnnnnn.","nnnnnnnnnnnN","nnnnnnnnnnNN",".NNNNNNNNN.."], 6, 6, 1)],
 'cbread': [([".nnnn..nnnn.","nnssnnnnssnn","nssssssssssn","nssssssssssn",".nssssssssn.",".nssSssSssn."], 6, 6, 1)],
 'cjjim': [(["wwwwwwwwww","wwwwwwwwww","WwwwwwwwwW","wWWWWWWWWw"], 7, 9, 1), ([".www.","wwWww","wWwWw","wwWww",".www."], 2, 9, 1), ([".www.","wwWww","wWwWw","wwWww",".www."], 17, 9, 1)],
 'chead': [(["...dddddddd...",".dddDDDDDDddd.","ddd........ddd","dd..........dd"], 5, 7, 1), (["dcc","dcc","dcC","dcC","ddd"], 2, 12, 1), (["ccd","ccd","Ccd","Ccd","ddd"], 19, 12, 1)],
}
FACE = {
 'cglass': [([".rrrr..rrrr.","r....rr....r","r....rr....r","r....rr....r",".rrrr..rrrr."], 6, 14, 0)],
 'cshade': [(["wwwwwwwwwwwwww",".BBBBB..BBBBB.",".BcBBB..BcBBB.",".BBBBB..BBBBB.","..BBB....BBB.."], 5, 14, 0)],
 'cheart': [([".PP.PP..PP.PP.","PpPPPP..PpPPPP","PPPPPPwwPPPPPP",".PPPP....PPPP.","..PP......PP.."], 5, 14, 0)],
}
NECK = {
 'cscarf': [(["rrrrrrrrrrrr",".rrwrrrrwrr.","..rrrwrrrr..","...rrrrrr...","....rwrr....",".....rr....."], 6, 20, 1)],
 'cpearl': [(["b..........b",".bw......wb.","..wbwbbwbw..",".....PP.....","....PpPP....",".....PP....."], 6, 20, 1)],
 'cmuff': [(["yybbyybbyybb",".ybbyybbyyb."], 6, 20, 1), (["yyy","bbb","yyy","b.b"], 13, 22, 1)],
 'cfish': [(["BBBBBBBBBBBB"], 6, 20, 1), (["b..bbb.","bbbbwbb","bbbbbbb","b..bbb."], 9, 21, 1)],
}
def make(parts):
    im = Image.new('RGBA', (30, 28))
    for rows, x, y, ol in parts:
        q = {(x+i, y+j): c for j, r in enumerate(rows) for i, c in enumerate(r) if c != '.'}
        if ol: [im.putpixel((a+i, b+j), hx(P['k'])) for a, b in q for i, j in N4 if (a+i, b+j) not in q and 0 <= a+i < 30 and 0 <= b+j < 28]
        for (a, b), c in q.items(): im.putpixel((a, b), hx(P[c]))
    return im
# 고양이가 물어간 물건 표시(작은 얼굴)
CATCH = ["dd.....dd","dpd...dpd","ddddddddd","dyddddydd","dkddddkdd","dddwpwddd",".dwwwwwd."]
def build():
    im = Image.new('RGBA', (11, 9)); q = {(x+1, y+1): c for y, r in enumerate(CATCH) for x, c in enumerate(r) if c != '.'}
    [im.putpixel((a+i, b+j), hx(P['k'])) for a, b in q for i, j in N4 if (a+i, b+j) not in q]; [im.putpixel(k, hx(P[c])) for k, c in q.items()]; im.save(OUT + 'catch.png', optimize=True)
    for k, parts in {**HATS, **FACE, **NECK}.items(): make(parts).save(OUT + f'acc_{k}.png', optimize=True)
if __name__ == '__main__': build()
