"""동네 지도(장소 고르기 화면). gen_pixel_places.py 가 끝에서 부른다.

town.png      모든 가게가 열린 180×1174 지도
town_lock.png 불 꺼진 가게들 — 열린 지도와 다른 칸만 있다. 게임이 잠긴 장소 자리만 덮어 그린다
town_cloud.png 맨 위를 떠다니는 구름
주인공·고양이·물결·연기·나비는 게임(main.js drawTown)이 그린다.
"""
import math, random
from PIL import Image
OUT = 'pixel/assets/'; W, H, TY = 180, 600, 574; OL = '#46303a'                # 위로 TY 칸 더 있다. 새 장소가 생기면 TY 를 늘리고 음수 자리에 그린다
hx = lambda c: tuple(int(c[i:i+2], 16) for i in (1, 3, 5)) + (255,)
def scene(dim, skip=()):
    """dim 이면 자취방 말고는 불을 꺼 둔다"""
    R=random.Random(11)
    im=Image.new('RGBA',(W,H+TY))
    N4=((1,0),(-1,0),(0,1),(0,-1))
    def p(x,y,c):
        x,y=int(x),int(y)
        if 0<=x<W and 0<=y+TY<H+TY:im.putpixel((x,y+TY),hx(c) if isinstance(c,str) else c)
    def r(x,y,w,h,c):[p(x+i,y+j,c) for j in range(int(h)) for i in range(int(w))]
    def box(x,y,w,h,c,hi=None,lo=None):
        r(x,y,w,h,OL);r(x+1,y+1,w-2,h-2,c)
        if hi:r(x+1,y+1,w-2,1,hi)
        if lo:r(x+1,y+h-2,w-2,1,lo)
    def art(rows,x,y,pal,ol=OL):
        q={(x+i,y+j):c for j,row in enumerate(rows) for i,c in enumerate(row) if c!='.'}
        if ol:[p(a+i,b+j,ol) for a,b in q for i,j in N4 if (a+i,b+j) not in q]
        [p(a,b,pal[c]) for (a,b),c in q.items()]
    def dark(x,y,m=.80):
        x,y=int(x),int(y)
        if 0<=x<W and -TY<=y<H:
            c=im.getpixel((x,y+TY));im.putpixel((x,y+TY),(int(c[0]*m),int(c[1]*(m+.04)),int(c[2]*(m+.08)),255))
    def shade(cx,cy,a,b,m=.80):[dark(cx+i,cy+j,m) for j in range(-b,b+1) for i in range(-a,a+1) if (i/a)**2+(j/max(b,.5))**2<=1]
    # 부드러운 얼룩 잡음
    G={}
    def noise(x,y,s,k=0):
        def v(i,j):
            if (i,j,k) not in G:G[i,j,k]=random.Random(i*7919+j*104729+k*31).random()
            return G[i,j,k]
        x/=s;y/=s;i,j=math.floor(x),math.floor(y);f,g=x-i,y-j;f,g=f*f*(3-2*f),g*g*(3-2*g)
        return (v(i,j)*(1-f)+v(i+1,j)*f)*(1-g)+(v(i,j+1)*(1-f)+v(i+1,j+1)*f)*g
    def tidy(m,n=2):                                              # 삐죽 튀거나 끊긴 한 칸을 없앤다
        for _ in range(n):
            o=set()
            for y in range(-TY-2,H+2):
                for x in range(-2,W+2):
                    c=sum((x+i,y+j) in m for i in(-1,0,1) for j in(-1,0,1))
                    if c>=5:o.add((x,y))
            m=o
        return m
    def curve(P,n=26):
        P=[P[0]]+P+[P[-1]];o=[]
        for a,b,c,d in zip(P,P[1:],P[2:],P[3:]):
            for t in range(n):
                t/=n;o.append(tuple(.5*((2*b[k])+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in range(3)))
        return o
    def path(P,rough=1.6,k=1):
        m=set()
        for x,y,w in curve(P):
            for j in range(-14,15):
                for i in range(-14,15):
                    X,Y=round(x)+i,round(y)+j
                    if math.hypot(X-x,Y-y)<w+(noise(X,Y,5,k)-.5)*2*rough:m.add((X,Y))
        return tidy(m)
    # ─── 풀밭: 큰 얼룩 세 톤
    T=['#97c06e','#a6cb79','#b4d687']
    for y in range(-TY,H):
        for x in range(W):
            n=noise(x,y,34,5)*.65+noise(x,y,13,6)*.35;p(x,y,T[0] if n<.36 else T[2] if n>.62 else T[1])
    def tuft(x,y,c='#7fae5c',hi=None):
        for i,j in((0,0),(0,-1),(-1,-2),(2,0),(2,-1),(2,-2),(4,0),(4,-1),(5,-2)):p(x+i,y+j,c)
        if hi:p(x+2,y-3,hi)
    # ─── 개울
    stream=path([(-12,214,8,),(20,208,7),(58,196,7),(96,190,6.5),(130,180,7),(160,176,8),(194,166,9)],1.8,3)
    # ─── 큰길과 문 앞 오솔길
    MAIN=[(78,620,10),(84,585,9),(96,552,8),(100,520,8),(88,488,9),(74,458,8),(76,428,8),(92,400,9),(103,372,8),(98,340,8),(82,308,8),(74,280,9),(80,250,8),(92,222,7),(95,190,7),(90,160,8),(98,130,8),(106,104,7),(99,74,8),(84,46,7),(77,18,7),(83,-10,8),(97,-36,7),(103,-64,7),(97,-94,7),(87,-124,7),(80,-150,7),(86,-182,7),(98,-212,7),(104,-244,7),(100,-278,7),(94,-308,7),(85,-338,7),(80,-364,7),(87,-396,7),(99,-428,7),(103,-458,7),(97,-490,6),(88,-516,5)]
    road=path(MAIN,1.8)
    for P in([(58,549,4),(64,557,4),(78,560,5),(94,554,5)],[(128,456,5),(118,464,5),(100,468,5),(80,462,5)],[(62,366,5),(72,374,5),(88,378,5),(102,372,5)],[(124,266,5),(114,274,5),(98,276,5),(78,272,5)],[(60,150,4),(70,156,4),(82,156,5),(92,152,5)],[(130,62,5),(119,70,5),(106,74,5),(94,72,5)],[(56,-31,4),(64,-23,4),(76,-19,5),(88,-18,5)],[(130,-130,5),(119,-122,5),(106,-118,5),(88,-122,5)],[(56,-223,4),(64,-215,4),(76,-211,5),(92,-210,5)],[(130,-322,5),(119,-314,5),(106,-310,5),(88,-314,5)],[(56,-415,4),(64,-407,4),(76,-403,5),(90,-402,5)]):road|=path(P,1.3,2)
    road=tidy(road,1)
    def ground(m,tone):
        lo,mid,hi,edge=tone
        for x,y in m:
            n=noise(x,y,9,8);p(x,y,hi if n>.66 else lo if n<.27 else mid)
        for x,y in m:
            if (x,y-1) not in m or (x,y-2) not in m:p(x,y,edge)          # 풀이 드리운 그늘
        for x,y in m:
            for i,j in N4:
                if (x+i,y+j) not in m:p(x+i,y+j,'#6f9c52' if j<=0 else '#c6e09b')
    ground({q for q in stream},('#79bfd6','#86cbe0','#98d8e8','#5a9fbe'))
    for _ in range(30):
        x,y=R.choice(sorted(stream))
        if all((x+i,y+j) in stream for i in range(-2,8) for j in(-2,-1,0,1,2)):r(x,y,R.choice([3,5]),1,'#cdf0f5');r(x+2,y+1,3,1,'#b0e4ee')
    ground(road-stream|{q for q in road if q in stream},('#dcb881','#e6c791','#efd6a5','#c89f69'))
    rd=sorted(road)
    def inside(x,y,a,b):return all((x+i,y+j) in road for i in range(-2,a+2) for j in range(-3,b+2))
    used=set()
    for _ in range(1030):                                             # 납작한 돌
        x,y=R.choice(rd);a,b=R.choice([(3,2),(4,3),(5,3),(4,2)])
        if inside(x,y,a,b) and not any((x+i,y+j) in used for i in range(-3,a+3) for j in range(-3,b+3)):
            for j in range(b):
                for i in range(a):
                    if (i in(0,a-1)) and (j in(0,b-1)) and a>3:continue
                    p(x+i,y+j,'#f7e6c0' if j==0 else '#d3b184' if j==b-1 else '#ecd3a4')
                    used.add((x+i,y+j))
    for _ in range(480):                                             # 잔돌
        x,y=R.choice(rd)
        if inside(x,y,1,1) and (x,y) not in used:p(x,y,'#cda46d');p(x+1,y,'#cda46d')
    edge=[(x,y) for x,y in rd if (x,y+1) not in road or (x-1,y) not in road or (x+1,y) not in road]
    free=lambda x,y,m=3:all((x+i,y+j) not in road and (x+i,y+j) not in stream for i in range(-m,m+1) for j in range(-m,m+1))
    for _ in range(165):                                             # 길가에 삐져나온 풀
        x,y=R.choice(edge);tuft(x-2,y+1,R.choice(['#7fae5c','#8bb865','#739f54']),R.choice([None,'#c6e09b']))
    for _ in range(220):
        x,y=R.randrange(W),R.randrange(-TY,H)
        if free(x,y):tuft(x,y,R.choice(['#8bb865','#86b260']))
    def flower(x,y,c,m='#ffd866'):p(x,y+2,'#6f9c52');[p(x+i,y+j,c) for i,j in N4];p(x,y,m)
    for _ in range(42):                                              # 꽃은 무리 지어 핀다
        x,y=R.randrange(4,W-4),R.randrange(-479,H-4);c=R.choice(['#fff9ea','#f7b0bd','#ffe08a','#c9b4ea'])
        for _ in range(R.randrange(3,7)):
            a,b=x+R.randrange(-8,9),y+R.randrange(-5,6)
            if free(a,b,2):flower(a,b,c,'#e59a38' if c=='#ffe08a' else '#ffd866')
    # ─── 나무
    GR=[('#4f8f55','#6bab61','#8cc674','#b0dc8c','#34614a'),('#5d9a4a','#7db656','#a0cd68','#c4e388','#3d6840'),('#3f8064','#569c72','#78b884','#a0d49c','#2c5650')]
    PK=('#d47c92','#ec9caf','#fabcc8','#ffdde0','#96506a');OR=('#cc7c42','#e89c54','#f8bc70','#ffdc98','#8c5038')
    def fluff(cs,pal):                                               # 여러 뭉치를 겹친 잎
        m={}
        for n,(cx,cy,q) in enumerate(cs):
            for j in range(-q-1,q+2):
                for i in range(-q-1,q+2):
                    if i*i+j*j<=q*q+q*.6:m[cx+i,cy+j]=(n,(i*.7+j)/q)
        for x,y in m:
            for i,j in N4:
                if (x+i,y+j) not in m:p(x+i,y+j,pal[4])
        for (x,y),(n,t) in m.items():
            t+=(noise(x,y,2.4,n+20)-.5)*.75;p(x,y,pal[3] if t<-.78 else pal[2] if t<-.22 else pal[1] if t<.5 else pal[0])
    def tree(x,y,pal,s=1.):
        shade(x+3,y,int(11*s),3);k=lambda v:round(v*s)
        r(x-3,y-k(9),6,k(9)+1,'#5a3a34');r(x-2,y-k(9),4,k(9),'#8a5c42');r(x-2,y-k(9),1,k(9),'#a87450');p(x-4,y,'#5a3a34');p(x+3,y,'#5a3a34')
        fluff([(x+k(6),y-k(11),k(6)),(x-k(7),y-k(11),k(6)),(x,y-k(9),k(6)),(x+k(5),y-k(18),k(6)),(x-k(4),y-k(19),k(7)),(x+k(1),y-k(14),k(6))],pal)
    def pine(x,y,h=30):
        shade(x+3,y,9,3);r(x-2,y-4,5,5,'#5a3a34');r(x-1,y-4,2,4,'#8a5c42');P=GR[2];m={}
        for t,(a,b,w) in enumerate([(h,h*.55,6),(h*.74,h*.3,9),(h*.5,3,11)]):
            n=int(a-b)
            for j in range(n+1):
                q=w*j/n
                for i in range(-math.ceil(q),math.ceil(q)+1):
                    if abs(i)<=q+(j%3==2)*.8:m[x+i,round(y-a+j)]=(i,j/n)
        for a,b in m:
            for i,j in N4:
                if (a+i,b+j) not in m:p(a+i,b+j,P[4])
        for (a,b),(i,t) in m.items():p(a,b,P[0] if t>.82 or i>4 else P[2] if i<-1 and (a+b)%4 else P[1])
    def bush(x,y,pal=GR[1],n=3,fl=None):
        shade(x+n*2,y+1,n*4,2);fluff([(x+i*5,y-3-(i%2)*2,4+(i%2)) for i in range(n)],pal)
        if fl:[(p(x+a,y+b,fl),p(x+a+1,y+b,fl),p(x+a,y+b-1,'#ffffff')) for a,b in((-2,-4),(3,-7),(5,-2),(9,-5))[:n+1]]
    def rock(x,y,s=0):shade(x+4,y+4,6,2);art([".aab..","aabbbc","abbbcc",".bccc."] if s else [".ab.","abbc",".cc."],x,y,{'a':'#dfdce2','b':'#b9b4c2','c':'#948ea4'},'#5c5468')
    # ─── 건물(위에서 비스듬히: 넓은 지붕 + 앞벽)
    def roof(x,y,w,h,c,inset=7,scal=5):                              # c = (밝은,보통,어두운,줄)
        for j in range(h):
            a=round(inset*(1-j/(h-1)));y0=y+j
            for i in range(a,w-a):
                row=j//4;q=(i+(row%2)*(scal//2+1))%scal;l=j%4
                col=c[3] if l==3 and q not in(0,scal-1) or l==2 and q in(0,scal-1) else c[0] if l==0 and q in(1,2) else c[2] if i>w-a-5 else c[1]
                p(x+i,y0,col)
            for i in(a-1,w-a):p(x+i,y0,OL)
        r(x+inset,y-1,w-2*inset,1,OL);r(x+inset,y,w-2*inset,2,c[0]);r(x-1,y+h,w+2,1,c[0]);r(x-2,y+h,1,2,OL);r(x+w+1,y+h,1,2,OL);r(x-1,y+h+1,w+2,1,c[2]);r(x-1,y+h+2,w+2,1,OL)
    def wall(x,y,w,h,c,lo,base):
        r(x-1,y,w+2,h+1,OL);r(x,y,w,h,c);r(x,y,w,3,lo);r(x,y+h-3,w,3,base);r(x,y+h-3,w,1,lo)
    def win(x,y,w,h,fr='#fff4da',gl='#ffdf8e'):
        box(x,y,w,h,fr);r(x+2,y+2,w-4,h-4,gl);r(x+2,y+2,w-4,1,'#fff3c4');r(x+2,y+h-3,w-4,1,'#f3bd5e')
    def bar(x,y,w,h,c='#fff4da'):r(x,y,w,h,c)
    def door(x,y,w,h,c,hi):box(x,y,w,h,c,hi);r(x+2,y+3,w-4,5,OL);r(x+3,y+3,w-6,4,'#ffdf8e');p(x+w-3,y+h//2+2,'#ffe08a');r(x-1,y+h-1,w+2,2,'#cbb8a4');r(x-1,y+h+1,w+2,1,OL)
    def awning(x,y,w,a,b,s=4,h=8):
        r(x-1,y-1,w+2,1,OL)
        for i in range(w):
            c=(a if i//s%2==0 else b);k=i%s;b2=h-(k in(0,s-1))
            for j in range(b2):p(x+i,y+j,c[1] if j>h-3 else c[0])
            p(x+i,y+b2,OL)
        r(x-1,y,1,h-1,OL);r(x+w,y,1,h-1,OL);[dark(x+i,y+h+j,.82) for i in range(w) for j in(1,2)]
    def pot(x,y,c,f):box(x,y,6,5,'#c87850','#e09a6c');art([".g.g.","ggggg"],x,y-2,{'g':'#6bab61'},None);p(x+1,y-3,f);p(x+4,y-3,f);p(x+2,y-4,f)
    RED=('#e8937a','#d4745f','#b65c50','#9c4a46');GN=('#8ccbaa','#64ab88','#4b8c70','#3a7560');BR=('#b98560','#98664a','#7c4f3c','#643e32');OG=('#f6c092','#e8a070','#cc7f58','#b06a4c')
    def room():
        x,y=18,494;shade(50,549,36,4)
        r(x+40,y-9,9,16,OL);r(x+41,y-8,7,14,'#c98468');r(x+41,y-8,2,14,'#e0a486');r(x+39,y-10,11,3,OL);r(x+40,y-9,9,1,'#e0a486')
        wall(x+3,y+26,48,27,'#fdeed0','#e0c49c','#c69c74');roof(x,y,54,26,RED)
        box(x+18,y+7,16,13,'#fdeed0');r(x+16,y+5,20,2,OL);r(x+17,y+5,18,1,RED[0]);win(x+21,y+9,10,9);r(x+25,y+10,2,7,'#fff4da')
        win(x+8,y+33,16,13);r(x+15,y+34,2,11,'#fff4da')
        for i in(0,1,2,9,10,11):
            for j in range(9):p(x+10+i,y+35+j,'#d8efc4' if (i+j)%2 else '#84bd74')
        box(x+7,y+46,18,4,'#a86c48','#c98a5e');[flower(x+10+i*4,y+44,c) for i,c in enumerate(('#ee7f86','#fff9ea','#ee7f86','#fff9ea'))]
        door(x+33,y+34,12,19,'#a4683f','#c4865a');[p(x+3+a,y+27+b,c) for a,b,c in((0,3,'#6bab61'),(1,4,'#6bab61'),(0,5,'#8cc674'),(1,6,'#6bab61'),(0,7,'#6bab61'),(2,3,'#8cc674'),(1,8,'#8cc674'),(0,10,'#6bab61'))]
    def store():
        x,y=106,404;None
        wall(x+2,y+22,62,30,'#fbfaf0','#cfdccc','#9fbcae');r(x-1,y-1,68,17,OL);r(x,y,66,15,'#7fbfa0');r(x+2,y+2,62,11,'#68aa8a');r(x+2,y+2,62,1,'#57967a');r(x,y,66,1,'#a4dcc0')
        box(x+8,y+4,13,7,'#e8eef0','#ffffff','#b4bcc8');[r(x+10+i*3,y+6,1,3,'#8c98a8') for i in range(3)];box(x+46,y+3,9,8,'#e8eef0','#ffffff','#b4bcc8');art([".d.","ddd",".d."],x+49,y+5,{'d':'#8c98a8'},None)
        r(x-1,y+15,68,10,OL);r(x,y+16,66,8,'#4b9678');r(x,y+16,66,2,'#fff6e0');r(x,y+22,66,2,'#ffd05a');art(["w.w.w",".www.","wwwww",".www.","w.w.w"][1:4],x+5,y+18,{'w':'#fff6e0'},None);r(x+14,y+19,30,2,'#fff6e0');r(x+50,y+19,10,2,'#ffe9a8')
        for a in(x+5,x+44):
            win(a,y+29,17,18,'#d4e4dc','#fff0bc')
            for j in range(3):r(a+2,y+35+j*4,13,1,'#b98560');[r(a+3+i*3,y+33+j*4,2,2,['#e0676c','#6fa3dc','#7cc49c','#f0a860','#b48cd4'][(i*2+j)%5]) for i in range(4)]
        box(x+24,y+28,18,24,'#b8e0ea','#dff4f8');r(x+32,y+29,2,22,OL);[p(x+26+i,y+38-i,'#ffffff') or p(x+27+i,y+38-i,'#ffffff') for i in range(4)];[p(x+36+i,y+42-i,'#ffffff') for i in range(4)];r(x+30,y+39,1,5,OL);r(x+35,y+39,1,5,OL);r(x+22,y+52,22,2,'#c4544c');r(x+22,y+54,22,1,OL)
    def cafe():
        x,y=16,312;None
        wall(x+3,y+24,52,29,'#c08a62','#94644a','#7c4f3c');[r(x+4+i*8+(j%2)*4,y+28+j*4,5,1,'#a87450') for j in range(6) for i in range(6) if x+4+i*8+(j%2)*4<x+50];roof(x,y,58,24,BR)
        r(x+7,y+3,16,13,OL);r(x+8,y+4,14,11,'#f8e8c8');art([".s..s","s..s.","ccccc.","cwwwccc","ccccc.c","ccccccc",".ccc..."],x+11,y+5,{'s':'#c4a484','c':'#b5654a','w':'#fff9ea'},None)
        awning(x+3,y+27,52,('#e0676c','#c4505c'),('#fff6e0','#e4d4bc'),4,8)
        win(x+7,y+37,24,13);r(x+18,y+38,2,11,'#fff4da');art(["ccc","ccc"],x+11,y+45,{'c':'#fff9ea'},None);art(["gg","gg",".b"],x+24,y+43,{'g':'#6bab61','b':'#b5654a'},None);door(x+38,y+35,13,18,'#5c3c34','#7c5444')
    def bakery():
        x,y=104,208;    r(x+8,y-8,9,14,OL);r(x+9,y-7,7,12,'#c98468');r(x+7,y-9,11,3,OL);r(x+8,y-8,9,1,'#e0a486')
        wall(x+3,y+24,54,31,'#fde2c8','#e4b494','#c88a6c');roof(x,y,60,24,OG)
        art(["...hhhhhh...",".hhbhhbhhbh.","hhbbhbbhbbhh","bbbbbbbbbbbb",".dddddddddd."],x+24,y+6,{'h':'#ffdc98','b':'#e8a454','d':'#c07c3c'})
        awning(x+3,y+27,54,('#f4a894','#d88474'),('#fff6e0','#e4d4bc'),5,8)
        win(x+26,y+37,27,14);[art([".bb.","bbbb"],x+29+i*7,y+40,{'b':c},None) for i,c in enumerate(('#d9954c','#e8b468','#c88444'))];r(x+28,y+42,23,1,'#b98560');[art(["bbb"],x+29+i*6,y+46,{'b':c},None) for i,c in enumerate(('#e8b468','#c88444','#d9954c','#e8b468'))];r(x+28,y+47,23,1,'#b98560');door(x+9,y+36,13,19,'#a85c48','#cc8468')
    def works():                                                     # 준비 중: 파란 천막을 씌운 공사장
        x,y=18,-467;shade(50,-414,36,4)
        wall(x+4,y+18,48,34,'#dccab4','#b8a48c','#a08c78');[r(x+6+i*9+(j%2)*5,y+23+j*5,6,1,'#c0ac94') for j in range(6) for i in range(5) if x+6+i*9+(j%2)*5<x+46]
        box(x+30,y+34,13,18,'#5c4c54');r(x+12,y+30,12,12,OL);r(x+13,y+31,10,10,'#5c4c54')
        for j in range(20):
            for i in range(56):
                e=round(1.5*math.sin(i*.42));
                if j<18+e:p(x+i,y+j,'#8cc0e0' if (i+j//2)%11==0 else '#5c94c0' if (i-j//2)%13==0 or j>15+e else '#74acd4')
                elif j==18+e:p(x+i,y+j,OL)
        r(x-1,y,1,18,OL);r(x+56,y,1,18,OL);r(x,y-1,56,1,OL);r(x,y,56,1,'#b0d8ec')
        for a in(x-3,x+58):r(a,y+4,3,50,OL);r(a+1,y+4,1,49,'#e0b070')
        r(x-3,y+26,64,3,OL);r(x-2,y+27,62,1,'#e0b070')
    def bathhouse():
        x,y=14,96
        r(x+45,y-36,13,44,OL);r(x+46,y-35,11,43,'#c98468');r(x+46,y-35,3,43,'#e0a486');r(x+55,y-35,2,43,'#a8644c');[r(x+46+(j%2)*3,y-32+j*4,6,1,'#a8644c') for j in range(10)]
        r(x+44,y-38,15,5,OL);r(x+45,y-37,13,3,'#e0a486');[r(x+46,y-28+j*6,11,3,'#fff9ea') for j in range(3)]
        wall(x+3,y+24,58,31,'#eaf4f4','#bcd4dc','#6fa8c8');[(r(x+4,y+32+j*6,56,1,'#d0e4ea')) for j in range(4)];[r(x+10+i*8,y+27,1,24,'#d0e4ea') for i in range(7)]
        roof(x,y,64,24,('#9accdf','#6fa8c8','#5088ac','#3f7494'))
        for j in range(-9,10):
            for i in range(-9,10):
                if i*i+j*j<=92:p(x+22+i,y+11+j,OL if i*i+j*j>72 else '#fff9ea')
        art(["..r..r..r..",".r..r..r...",".r..r..r...","..r..r..r..","r.r..r..r.r","r.........r","rr.......rr",".rrr...rrr.","...rrrrr..."],x+17,y+7,{'r':'#e0504c'},None)
        for a,c,d,t in((x+8,'#5a94c8','#4478a8',["w.w","www",".w."]),(x+34,'#e8746c','#c0544f',[".w.","www","w.w"])):
            box(x+a-x,y+32,22,23,'#7c5444');r(a+1,y+33,20,21,'#5c4038');r(a+10,y+44,2,10,OL);r(a-1,y+31,24,3,OL);r(a,y+32,22,1,'#d8a470')
            for i in range(20):
                if i%7!=6:r(a+1+i,y+34,1,9,d if i%7==5 else c);p(a+1+i,y+43,OL)
            art(t,a+9,y+37,{'w':'#fff9ea'},None);r(a-1,y+54,24,2,'#cbb8a4');r(a-1,y+56,24,1,OL)
    def pcroom():
        x,y=104,6
        wall(x+2,y+8,62,47,'#9c8ccc','#7464a4','#544880');r(x-1,y-1,68,12,OL);r(x,y,66,10,'#7c6cb0');r(x+2,y+2,62,6,'#6858a0');r(x,y,66,1,'#a898d8');box(x+48,y-6,12,10,'#c4c8d8','#eef0f8','#98a0b8');[r(x+50+i*3,y-4,1,5,'#98a0b8') for i in range(3)];r(x+10,y-9,1,9,OL);r(x+7,y-9,7,1,OL);r(x+8,y-6,5,1,OL)
        box(x+4,y+9,58,18,'#342a58','#54487c');r(x+5,y+25,56,1,'#ff8cc0')
        art(["aaaaa..bbbbb","aa..aa.bb...","aa..aa.bb...","aaaaa..bb...","aa.....bb...","aa.....bbbbb"],x+9,y+13,{'a':'#ff8cc0','b':'#7ce4f0'},None)
        art([".yyyyyyyyyy.","yy.yyyyyyoyy","y...yyyyoyoy","yy.yyyyyyoyy","yyyyyyyyyyyy","yyyy....yyyy","yy........yy"],x+27,y+13,{'y':'#ffdf8e','o':'#342a58'},None);art(["www.w.w","..w.w.w","www.www","w.....w","www...w"],x+46,y+14,{'w':'#fff9ea'},None)
        for a in(x+6,x+46):
            win(a,y+31,15,17,'#544880','#5c4e94');box(a+3,y+35,9,7,'#2c2640');r(a+4,y+36,7,5,'#7ce4f0' if a<x+30 else '#ff9cc8');r(a+5,y+39,4,1,'#8cd884');r(a+6,y+42,3,3,'#2c2640')
        box(x+23,y+30,21,25,'#b8d8f0','#e4f4fc');r(x+33,y+31,1,23,OL);[p(x+25+i,y+41-i,'#ffffff') or p(x+26+i,y+41-i,'#ffffff') for i in range(5)];r(x+31,y+42,1,5,OL);r(x+35,y+42,1,5,OL);r(x+21,y+55,25,2,'#ff8cc0');r(x+21,y+57,25,1,OL)
    def flowershop():
        x,y=16,-85
        wall(x+3,y+24,56,31,'#fdf6e4','#e4d4bc','#c8b090');roof(x,y,62,24,('#ffc0d0','#f090ac','#d06c8c','#a84c6c'))
        r(x+22,y+4,18,14,OL);r(x+23,y+5,16,12,'#fff6e4');art(["r.r.r","rrrrr","rrrrr",".rrr.","..g..","g.g.g",".ggg."],x+29,y+7,{'r':'#f07c9c','g':'#5c9a54'},None)
        awning(x+3,y+27,56,('#8cc878','#6aa85c'),('#fff6e0','#e4d4bc'),4,8)
        win(x+8,y+37,22,13);r(x+18,y+38,2,11,'#fff4da');[flower(x+12+i*5,y+45,c) for i,c in enumerate(('#ee7f86','#fff9ea','#c9b4ea'))];door(x+38,y+35,13,20,'#5c9a78','#8cc4a0')
        for a,f in((x+2,'#f07c9c'),(x+11,'#ffd95c'),(x+20,'#b498e4'),(x+53,'#ffd95c')):
            box(a,y+53,8,7,'#c4d0d8','#eef4f6','#8ea0ae');art([".ff.ff.","fwffwff","fffffff","gfgfgfg"],a+1,y+49,{'g':'#6bab61','f':f,'w':'#fff6e4'})
    def laundromat():
        x,y=104,-186
        wall(x+2,y+8,62,47,'#fdf4d0','#e4d8a8','#3f9c90');r(x-1,y-1,68,12,OL);r(x,y,66,10,'#6cc4b8');r(x+2,y+2,62,6,'#54b0a4');r(x,y,66,1,'#a4e8dc')
        box(x+46,y-7,13,11,'#e8eef0','#ffffff','#b4bcc8');r(x+49,y-5,7,1,'#98a4b0');r(x+49,y-3,7,1,'#98a4b0')
        box(x+4,y+9,58,18,'#3f9c90','#6cc4b8');art(["..aaa.aaa..",".aaaaaaaaa.","aaaaaaaaaaa","aa.aaaaa.aa","...aaaaa...","...aaaaa...","...aaaaa...","...aaaaa..."],x+9,y+13,{'a':'#fff9ea'},None)
        for a,b,q in((x+30,y+18,5),(x+42,y+16,3),(x+51,y+19,4)):
            for j in range(-q,q+1):
                for i in range(-q,q+1):
                    if i*i+j*j<=q*q+1:p(a+i,b+j,'#fff9ea' if i*i+j*j>(q-1)**2 else '#a4e0ec')
            p(a-q//2,b-q//2,'#ffffff')
        for a,c in((x+5,'#f48c80'),(x+43,'#7c94dc')):
            win(a,y+30,19,18,'#fff4da','#fff0bc');box(a+3,y+33,13,13,'#f4f8fa','#ffffff');r(a+4,y+34,11,2,c)
            for j in range(-3,4):
                for i in range(-3,4):
                    if i*i+j*j<=11:p(a+9+i,y+41+j,OL if i*i+j*j>7 else '#7cc4dc' if j<1 else '#fff9ea')
        door(x+26,y+33,15,22,'#e8a84c','#ffd088')
    def stationer():
        x,y=16,-277
        wall(x+3,y+8,56,47,'#fff4d4','#ecd8a4','#e8605c');r(x-1,y-1,64,13,OL);r(x,y,62,11,'#f0b040');r(x,y,62,1,'#ffdc88');r(x,y+9,62,2,'#c88c2c')
        # 지붕 위 큰 연필
        r(x+7,y-10,36,10,OL);[r(x+43+i,y-10+(i+1)//2,1,10-(i+1)//2*2,OL)for i in range(9)];r(x+8,y-9,6,8,'#f8a8bc');r(x+8,y-9,6,2,'#ffd8e2');r(x+14,y-9,3,8,'#c4d0d8');r(x+17,y-9,25,8,'#ffd050');r(x+17,y-9,25,2,'#fff0a0');r(x+17,y-3,25,2,'#dca034')
        [r(x+42+i,y-9+(i+1)//2,1,8-(i+1)//2*2,'#f8dcb4'if i<5 else OL)for i in range(7)]
        for i,c in enumerate(('#e8605c','#ffffff','#5cb0d8','#ffffff','#8cc868')):r(x+8+i*10,y+3,6,5,c);r(x+9+i*10,y+5,4,1,OL if c=='#ffffff' else '#fffaf0')
        awning(x+3,y+14,56,('#e8605c','#c8484c'),('#fff6e0','#e4d4bc'),4,8)
        win(x+7,y+27,26,18);[box(x+9+i*6,y+37-(i%2)*2,5,7+(i%2)*2,c)for i,c in enumerate(('#f07c9c','#5cb0d8','#ffd050','#8cc868'))]
        door(x+39,y+33,14,22,'#5c94d0','#a4ccf4')
        for a,c,h in((x-1,'#e8605c','#ff9c90'),(x+9,'#4c9cd4','#94d0f4')):
            box(a,y+40,9,8,'#d4eef6','#ffffff');[r(a+1+i*2+j%2,y+42+j*2,1,1,k)for j in range(3)for i,k in enumerate(('#f07c9c','#ffc040','#6cb040'))];box(a,y+48,9,9,c,h);r(a+3,y+51,3,3,OL)
    def vetclinic():
        x,y=104,-378
        wall(x+2,y+8,62,47,'#f4fafe','#ccdce8','#f08c74');r(x-1,y-1,68,12,OL);r(x,y,66,10,'#f4a088');r(x+2,y+2,62,6,'#e88870');r(x,y,66,1,'#ffd0c0')
        r(x+23,y-13,20,20,OL);r(x+24,y-12,18,18,'#fffaf0');r(x+30,y-10,6,14,'#58b48c');r(x+26,y-6,14,6,'#58b48c');r(x+30,y-10,6,1,'#94dcb8')
        box(x+4,y+11,58,14,'#5c9cd8','#a4ccf4')
        def pw(a,b):r(a+1,b+3,5,3,'#fffaf0');r(a+2,b+2,3,1,'#fffaf0');[r(q,b+w,1,2-(w==0),'#fffaf0')for q,w in((a,1),(a+2,0),(a+4,0),(a+6,1))]
        pw(x+9,y+15);pw(x+50,y+15);art([".www....www.","wwwww..wwwww","wwwwwwwwwwww","wwwwwwwwwwww","wwwww..wwwww",".www....www."],x+27,y+15,{'w':'#fffaf0'},None)
        win(x+6,y+30,19,17,'#fff4da','#fff0bc');win(x+42,y+30,19,17,'#fff4da','#fff0bc')
        art(["t...t","ttttt","tktkt","ttwtt","ttttt"],x+13,y+41,{'t':'#f0a050','k':OL,'w':'#fffaf0'},None);art(["tt.uu.tt","ttuuuutt","tukuukut",".uwkkwu.",".uuwwuu."],x+48,y+41,{'t':'#a86c40','u':'#f0c890','k':OL,'w':'#fffaf0'},None)
        door(x+27,y+32,13,23,'#58b48c','#a0e4c4');pw(x+30,y+44)
    # ─── 다리
    bx=[x for x in range(W) for y in(190,) if (x,y) in road];x0,x1=min(bx)-1,max(bx)+1
    for y in range(176,206):
        if any((x,y+d) in stream for x in(x0,x1) for d in(-2,0,2)):
            k=(y-176)%4;r(x0,y,x1-x0+1,1,'#9c6c48' if k==3 else '#dca870' if k==0 else '#c98f5c')
    ys=[y for y in range(176,206) if any((x,y+d) in stream for x in(x0,x1) for d in(-2,0,2))]
    for x in(x0-2,x1):
        r(x,ys[0]-3,3,len(ys)+4,OL);r(x+1,ys[0]-2,1,len(ys)+2,'#e8bc84')
        for y in(ys[0]-5,ys[0]+len(ys)//2-3,ys[-1]-2):box(x-1,y,5,7,'#c98f5c','#f0cc98')
    [dark(x,ys[-1]+2+j) for x in range(x0,x1) for j in(0,)]
    for x,y in((14,206),(34,202),(150,172),(168,176)):rock(x,y,x%4==2)
    art([".y.....","yyo....",".yyyyyy",".yyyyy.","..yyy.."][1:],128,176,{'y':'#fff9ea','o':'#f0a04c'},'#5c5468')
    art([".pp.","pyyp",".pp."],56,193,{'p':'#fabcc8','y':'#ffe08a'},'#d47c92');art(["ggg.","gggg",".gg."],62,198,{'g':'#7db656'},'#4f8f55')
    # ─── 뒤에서 앞으로(아래쪽일수록 나중에)
    Z=[]
    z=lambda y,f,*a,**k:Z.append((y,f,a,k))
    def locked(f,sh,b):
        shade(*sh)
        if not dim:return f()
        t=im.copy();f();q=im.load();o=t.load()
        for Y in range(b[1],b[3]):
            for X in range(b[0],b[2]):
                if q[X,Y+TY]!=o[X,Y+TY]:
                    c=q[X,Y+TY];v=.3*c[0]+.59*c[1]+.11*c[2]
                    if c[:3] in(hx('#ffdf8e')[:3],hx('#fff3c4')[:3],hx('#f3bd5e')[:3]):c=(104,100,130);v=108
                    q[X,Y+TY]=tuple(int((a*.55+v*.45)*m) for a,m in zip(c[:3],(.74,.74,.88)))+(255,)
    z(549,room);z(457,locked,store,(140,457,37,4),(100,400,178,463));z(366,locked,cafe,(50,367,38,4),(10,308,80,371));z(264,locked,bakery,(136,265,36,3),(98,190,172,267));z(151,locked,bathhouse,(50,151,39,4),(8,56,86,156));z(62,locked,pcroom,(138,62,37,4),(100,-6,174,66));z(-30,locked,flowershop,(50,-30,39,4),(6,-104,90,-22));z(-131,locked,laundromat,(138,-131,37,4),(98,-204,176,-126));z(-222,locked,stationer,(50,-222,39,4),(6,-296,92,-214));z(-323,locked,vetclinic,(138,-323,37,4),(98,-398,176,-318));z(-414,works)
    for a in[(10,450,GR[0]),(30,462,PK,.85),(168,350,GR[1]),(148,362,GR[0],.8),(168,520,PK),(142,532,GR[1],.9),(172,566,GR[0]),(14,268,GR[1]),(36,254,OR,.85),(128,146,GR[1],.9),(172,150,GR[0]),(172,598,PK,.8)]:z(a[1],tree,*a)
    for a in[(150,140,30),(164,120,34),(140,112,28),(8,62,30),(26,54,32),(44,42,28),(10,30,34),(32,22,30),(52,12,26),(8,290,26),(178,392,28),(150,-34,30),(170,-24,34),(134,-54,28),(160,-62,32),(178,-70,28),(130,-84,32),(150,-94,30),(172,-102,34),(12,-92,30),(34,-98,32),(56,-90,28),(70,-108,32),(16,-122,34),(46,-126,30),(116,-116,30),(138,-124,34),(162,-132,30),(98,-132,28),(74,-136,30),(28,-146,32),(120,-148,30),(4,-140,30),(178,-146,30),(54,-154,28),(88,-158,30),(148,-156,30)]:
        a=(a[0],a[1]-384 if a[1]<-20 else a[1])+tuple(a[2:]);z(a[1],pine,*a)
    for a in[(150,-28,30),(166,-14,34),(174,-44,28),(142,-52,26),(172,-76,32),(156,-84,28),(20,-122,30),(36,-134,28),(8,-140,32),(48,-150,26),(14,-164,30),(34,-172,28)]:z(a[1],pine,*a)
    for a in[(136,-8,PK,.85),(130,-78,PK),(50,-118,PK,.8),(56,-172,GR[1],.8)]:z(a[1],tree,*a)
    for a in[(118,-26,GR[1],3,'#f7b0bd'),(4,-10,GR[0],2),(146,-108,GR[1],3,'#fff9ea'),(66,-138,GR[0],2),(142,-210,GR[1],3,'#ffe08a')]:z(a[1],bush,*a)
    for a in[(148,-216,32),(168,-204,30),(176,-236,34),(154,-242,28),(168,-268,30),(150,-276,26),(12,-316,32),(30,-324,28),(46,-338,30),(16,-350,34),(36,-362,28),(8,-376,28)]:z(a[1],pine,*a)
    for a in[(132,-274,OR,.8),(52,-312,GR[0],.85),(56,-368,PK,.8)]:z(a[1],tree,*a)
    for a in[(116,-222,GR[1],3,'#ffe08a'),(4,-206,GR[0],2),(148,-300,GR[1],3,'#f7b0bd'),(66,-332,GR[0],2),(144,-402,GR[1],3,'#fff9ea')]:z(a[1],bush,*a)
    for a in[(6,470),(160,500,GR[1],3,'#ee7f86'),(8,372,GR[0],2),(132,298,GR[1],3,'#fff9ea'),(50,436,GR[1],2),(118,350,GR[0],2),(122,572,GR[1],3,'#f7b0bd'),(44,182,GR[0],3),(44,286,GR[0],2),(140,322,GR[1],3,'#ffe08a')]:z(a[1],bush,*a)
    for a in[(158,318,1),(112,300),(164,430-150),(54,416),(118,524,1)]:z(a[1],rock,*a)
    # 소품
    def fence(x,y,n):
        for i in range(n):r(x+i*6,y-7,4,8,OL);r(x+i*6+1,y-6,2,6,'#fff6e0');p(x+i*6+1,y-7,'#fff6e0')
        r(x-1,y-4,n*6,3,OL);r(x,y-3,n*6-2,1,'#e8d8c0')
        for i in range(n):r(x+i*6+1,y-4,2,3,'#fff6e0')
    def laundry(x,y):
        for a in(x,x+34):shade(a+1,y,3,1);r(a-1,y-20,3,21,OL);r(a,y-19,1,19,'#c98f5c')
        for i in range(1,34):p(x+i,y-17+round(1.6*math.sin(i/34*math.pi)),'#7c5444')
        art(["gG.gg","gGggG","ggGgg",".gGg.",".ggG.",".Ggg."],x+5,y-15,{'g':'#a6cb79','G':'#e2f2c8'});art(["wwwww","wbwbw","wwwww","wbwbw","wwwww"],x+14,y-15,{'w':'#fff9ea','b':'#8cbce0'});art(["p.p","p.p","ppp"][::-1],x+24,y-15,{'p':'#f4a9b4'})
    def mail(x,y):shade(x+2,y,4,1);r(x+1,y-6,3,7,OL);r(x+2,y-6,1,6,'#c98f5c');box(x-2,y-13,9,8,'#e0676c','#f49c94');r(x,y-10,5,1,OL);r(x+6,y-15,2,4,'#ffd05a')
    def garden(x,y):
        box(x,y-12,30,14,'#9c6c50','#b98560','#7c5040')
        for j in(0,1):[art(["g.g",".g."],x+3+i*7,y-10+j*6,{'g':'#6bab61'},None) or p(x+4+i*7,y-8+j*6,('#f0a04c','#e0676c')[j]) or p(x+5+i*7,y-8+j*6,('#f0a04c','#e0676c')[j]) for i in range(4)]
    def table(x,y,a,b):
        shade(x+1,y+1,11,3);r(x-1,y-12,3,13,OL);r(x,y-12,1,12,'#d8c8b8')
        for s in(-11,7):box(x+s,y-5,6,6,'#c98f5c','#e8bc84')
        for j in range(-6,5):
            w=round(12*math.sqrt(max(0,1-(j/6.2)**2)))
            for i in range(-w,w+1):
                t=int((math.atan2(j*2+2,i)+math.pi)/(math.pi/4));p(x+i,y-15+j,(a if t%2 else b)[1 if j>1 else 0])
            p(x-w-1,y-15+j,OL);p(x+w+1,y-15+j,OL)
        r(x-6,y-22,13,1,OL);[p(x+i,y-10,OL) for i in range(-10,11)];r(x,y-23,1,2,OL)
    def menu(x,y):shade(x+4,y,6,1);box(x,y-12,10,12,'#a86c48');r(x+2,y-10,6,8,'#3f4c48');[r(x+3,y-9+i*2,q,1,'#f0ead8') for i,q in enumerate((4,3,4))];p(x,y,OL);p(x+9,y,OL)
    def bike(x,y):
        shade(x+11,y+1,13,2)
        art(["...............kkkkkk",
             "....kkk......kkkwwwwk",
             "....kkk.......kkkkkkk",
             ".....r........r......",
             ".....rrrrrrrrrr......",
             "..kkkrr......rkkk....",
             ".k..rkrr....rk.r.k...",
             "k...rk.rr..rrk..rk...",
             "k..grrrrrrrr.k..g.k..",
             "k....k..k....k....k..",
             ".k..k.........k..k...",
             "..kk...........kk...."],x,y-11,{'k':OL,'r':'#e0676c','b':'#c98f5c','w':'#f0cc98','g':'#b9b4c2'},None)
    def vend(x,y):shade(x+6,y,8,2);box(x,y-21,12,22,'#e0676c','#f49c94','#b84c58');r(x+2,y-19,8,9,OL);r(x+3,y-18,6,7,'#dff4f8');[r(x+3+i*2,y-17+j*3,1,2,['#7cc49c','#f0a860','#6fa3dc'][(i+j)%3]) for i in range(3) for j in(0,1)];r(x+3,y-6,6,3,OL)
    def lamp(x,y):
        shade(x+1,y,4,1);r(x-1,y-22,3,23,OL);r(x,y-21,1,21,'#8c7c94');r(x-2,y,5,1,OL);art([".kkk.","kyyyk","kywyk","kyyyk",".kkk."],x-2,y-28,{'k':OL,'y':'#ffdf8e','w':'#fffbe8'},None)
    def bench(x,y):shade(x+8,y+1,10,2);[r(x+a,y-2,2,4,OL) for a in(1,14)];box(x,y-9,17,4,'#c98f5c','#e8bc84');box(x-1,y-5,19,4,'#c98f5c','#e8bc84')
    def cone(x,y):shade(x+3,y+1,4,1);art(["..o..","..o..",".www.",".ooo.","ooooo"],x,y-4,{'o':'#f08c4c','w':'#fff9ea'})
    def planks(x,y):shade(x+9,y+1,12,2);[box(x+(j%2),y-3-j*3,20,4,'#dcb07c','#f4d4a4') for j in range(3)]
    def crate(x,y):shade(x+5,y+1,7,1);box(x,y-7,12,8,'#c98f5c','#e8bc84','#a06c48');r(x+1,y-4,10,1,'#a06c48');[art(["bbb"],x+1+i*3,y-8,{'b':c},None) for i,c in enumerate(('#e8b468','#d9954c','#f4c47c'))]
    def petals(x,y):[p(x+R.randrange(-14,15),y+R.randrange(-2,8),R.choice(['#fabcc8','#ffdde0'])) for _ in range(16)]
    z(594,laundry,20,594);z(560,mail,72,548);z(560,garden,128,560)
    z(492,bike,140,490);z(452,lamp,98,446)
    z(414,table,20,414,('#e0676c','#c4505c'),('#fff6e0','#e4d4bc'));z(369,menu,76,366);z(392,bench,122,392);z(330,lamp,114,336)
    z(-414,cone,84,-420);z(-292,bench,24,-304);z(-252,lamp,120,-250);z(-364,lamp,64,-364);z(-388,mail,122,-396);z(-100,bench,24,-112);z(-60,lamp,120,-58);z(-172,lamp,64,-172);z(-196,mail,122,-204);z(184,bench,14,182);z(20,lamp,62,22);None;z(240,lamp,66,240);z(500,lamp,112,506)
    z(441,petals,30,462);z(521,petals,166,524)
    for y,f,a,k in sorted(Z,key=lambda q:q[0]):
        if f.__name__ not in skip and getattr(a[0] if a else 0,'__name__','') not in skip:f(*a,**k)
    # 맨 위는 구름에 가려진, 아직 모르는 곳
    def cloud(x,y,s):
        m={}
        for cx,cy,q in((0,0,9),(-11,3,7),(11,3,8),(-20,6,5),(21,6,5),(4,5,8),(-5,6,7)):
            for j in range(-q,q+1):
                for X in range(math.floor(x+(cx-q)*s),math.ceil(x+(cx+q)*s)+1):
                    if ((X-x)/s-cx)**2+j*j<=q*q and cy+j<8:m[X,y+cy+j]=1
        for (a,b),t in m.items():p(a,b,'#dfeaf4' if (a,b+1) not in m or (a,b+2) not in m else '#ffffff' if (a,b-3) not in m else '#f6faff')
    return im,cloud

def build():
    a, _ = scene(False); b, _ = scene(True); a.save(OUT + 'town.png', optimize=True)
    o = Image.new('RGBA', (W, H+TY)); pa, pb, po = a.load(), b.load(), o.load()
    for y in range(H+TY):
        for x in range(W):
            if pa[x, y] != pb[x, y]: po[x, y] = pb[x, y]
    o.save(OUT + 'town_lock.png', optimize=True)
    c = Image.new('RGBA', (64, 24)); m = [(0,0,9),(-11,3,7),(11,3,8),(-20,6,5),(21,6,5),(4,5,8),(-5,6,7)]
    q = {(x, y) for x in range(64) for y in range(18) if any(((x-32)/1.15-u)**2 + (y-10-v)**2 <= k*k for u, v, k in m)}
    for x, y in q: c.putpixel((x, y), hx('#dfeaf4' if (x, y+1) not in q or (x, y+2) not in q else '#ffffff' if (x, y-3) not in q else '#f6faff'))
    c.save(OUT + 'town_cloud.png')
