# 내 방 꾸미기(미니룸) 그림: 물건마다 한 겹씩 그려 room.png 한 장에 모으고, 자리표는 pixel/room.js 로 낸다.
# 2:1 쿼터뷰. 바닥 좌표 (x: 오른쪽 아래로, y: 왼쪽 아래로), z 는 위로. 화면 = (x-y, (x+y)/2 - z)
import os, math; from PIL import Image
OL='#3b2430'; hx=lambda c:tuple(int(c[i:i+2],16) for i in(1,3,5))+(255,)
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','pixel')
W,H=180,146; OX,OY=90,52; N=90; FAR,WH=200,120                # 벽과 바닥은 화면 끝까지 이어진다(테두리에서 잘린다)
O=hx(OL)
class L:                                       # 물건 한 겹(테두리는 다 그린 뒤 한 번에)
    def __init__(s): s.im=Image.new('RGBA',(W,H)); s.q=s.im.load()
    def set(s,a,b,c):
        if c and 0<=a<W and 0<=b<H: s.q[a,b]=hx(c) if isinstance(c,str) else c
    def face(s,kind,k,u0,u1,v0,v1,c):          # top: 높이 k, (u,v)=(x,y) / left: y=k 면, (x,z) / right: x=k 면, (y,z)
        f=c if callable(c) else (lambda u,v:c)
        for b in range(H):
            for a in range(W):
                X,Y=a+.5-OX,b+.5-OY
                if kind=='top': u=(X+2*(Y+k))/2; v=u-X
                elif kind=='left': u=X+k; v=(u+k)/2-Y
                else: u=k-X; v=(k+u)/2-Y
                if u0<=u<u1 and v0<=v<v1: s.set(a,b,f(u-u0,v-v0))
    def box(s,x,y,z,w,d,h,t,l,r,edge=None):
        s.face('left',y+d,x,x+w,z,z+h,l); s.face('right',x+w,y,y+d,z,z+h,r); s.face('top',z+h,x,x+w,y,y+d,t)
        if edge:                                # 앞쪽 모서리에 밝은 줄
            s.face('left',y+d,x,x+w,z+h-1,z+h,edge); s.face('right',x+w,y,y+d,z+h-1,z+h,edge)
    def art(s,rows,x,y,z,pal,ox=0,oy=0):       # 정면 그림을 바닥 자리에 세운다(가운데 아래 기준)
        a0=round(OX+x-y)-max(map(len,rows))//2+ox; b0=round(OY+(x+y)/2-z)-len(rows)+oy
        for j,r in enumerate(rows):
            for i,c in enumerate(r):
                if c!='.': s.set(a0+i,b0+j,pal[c])
    def ell(s,x,y,z,rw,rh,c,hi=None,lo=None):
        cx,cy=OX+x-y,OY+(x+y)/2-z
        for b in range(H):
            for a in range(W):
                p,q=(a+.5-cx)/rw,(b+.5-cy)/rh
                if p*p+q*q<1: s.set(a,b,hi if hi and (p+.35)**2+(q+.4)**2<.22 else lo if lo and (p+.25)**2+(q+.3)**2>1.05 else c)
    def done(s,out=True):
        if out:
            src=s.im.copy().load()
            for b in range(H):
                for a in range(W):
                    if not src[a,b][3] and any(0<=a+i<W and 0<=b+j<H and src[a+i,b+j][3] for i,j in((1,0),(-1,0),(0,1),(0,-1))): s.q[a,b]=O
        return s.im
def mul(c,k): c=hx(c) if isinstance(c,str) else c; return tuple(min(255,int(v*k)) for v in c[:3])+(255,)
def wood(c): return dict(t=mul(c,1.12),l=c,r=mul(c,.82),edge=mul(c,1.25))
class Room:
    def __init__(s): s.im=Image.new('RGBA',(W,H)); s.items=[]
    def add(s,depth,fn,out=True): s.items.append((depth,fn,out))
    def flat(s,fn,out=True): l=L(); fn(l); s.im.alpha_composite(l.done(out))
    def shade(s,x,y,w,d):
        l=L(); l.face('top',0,x,x+w,y,y+d,(60,30,50,50)); s.im.alpha_composite(l.im)
    def build(s):
        for _,fn,out in sorted(s.items,key=lambda t:t[0]): s.flat(fn,out)
        return s.im
def walls(wl,wr,skirt,edge):                     # 벽지: 왼벽, 오른벽, 걸레받이(왼·오·윗줄), 모서리
    def f(l):
        l.face('right',0,0,FAR,0,WH,wl); l.face('left',0,0,FAR,0,WH,wr)
        l.face('right',0,0,FAR,0,4,skirt[0]); l.face('left',0,0,FAR,0,4,skirt[1]); l.face('right',0,0,FAR,4,5,skirt[2]); l.face('left',0,0,FAR,4,5,skirt[2])
        for z in range(WH): l.set(OX-1,OY-z-1,edge)
    return f
def ground(fl):
    def f(l): l.face('top',0,0,FAR,0,FAR,fl)
    return f
def dots(a,b,k=10): return lambda u,v: b if int(v)%k<2 and (int(u)+(k//2 if int(v)//k%2 else 0))%k<2 else a
def stripes(a,b): return lambda u,v: b if int(u)%8<3 else a
def planks(a,h,l):
    def f(u,v):
        n=int(v)//7; 
        return l if int(v)%7==6 or (int(u)+n*19)%34==0 else h if int(v)%7==0 else a
    return f
def check(a,b): return lambda u,v: a if (int(u)//9+int(v)//9)%2 else b
def plaid(a,b,c): return lambda u,v: a if (int(u)//4%2==0==int(v)//4%2) else (c if int(u)//4%2 and int(v)//4%2 else b)
# ── 벽에 붙는 것: side 'L' 왼벽(x=0, u=y) / 'R' 오른벽(y=0, u=x)
def onwall(l,side,u,z,w,h,c): l.face('right' if side=='L' else 'left',0,u,u+w,z,z+h,c)
def window(side,u,z,cur,cur2,view='hill'):
    night=view=='night'
    def f(l):
        def pane(a,b):
            if a<2 or a>=28 or b<2 or b>=28 or 14<=a<16 or 15<=b<16.5: return '#fffaf0' if side=='R' else '#efe4da'
            hill=6+3*math.sin(a/4)
            if night: return '#fff0b8' if (a-21)**2+(b-22)**2<9 else '#fff6d0' if (int(a),int(b)) in((6,23),(10,19),(25,13),(5,14)) else '#33426a' if b<hill+2 else '#2b3568'
            if view=='sea': return '#f6e0a8' if b<5+math.sin(a/3) else '#ffffff' if b<6+math.sin(a/3) else ('#8fdcea' if (int(a)+int(b)*3)%9<2 else '#5cb8d8') if b<15 else '#fff3b0' if (a-21)**2+(b-23)**2<8 else '#ffffff' if 19<b<22 and 5<a<11 else '#c4ebf6'
            if view=='snow': return '#ffffff' if b<hill+1 or (int(a)*5+int(b)*7)%31==0 else '#6f9a86' if b<hill+6-abs(int(a)%8-3.5)*1.6 else '#b4c8de'
            if view=='sunset': return '#7c5a86' if b<hill else '#a8688c' if b<hill+3 else '#fff0b0' if (a-9)**2+(b-13)**2<13 else '#ffb27a' if b<15 else '#ff9a86' if b<21 else '#d98aa8'
            return '#7fb56c' if b<hill else '#a5cf86' if b<hill+3 else '#ffffff' if (20<b<23 and 4<a<11) or (17<b<20 and 18<a<25) else '#b8e4ee' if b>16 else '#cdeef2'
        onwall(l,side,u,z,30,30,pane); onwall(l,side,u-2,z-3,34,3,'#e0a862')
        for x0 in(u-6,u+27): onwall(l,side,x0,z-4,9,36,lambda a,b:cur2 if int(a)%3==2 else (mul(cur,1.06) if int(a)%3==0 else cur)); onwall(l,side,x0,z+9,9,2,'#f5b83c')
        onwall(l,side,u-7,z+32,44,2,'#8a5430')
    return f
def frame(side,u,z,w,h,art0,pal,bg='#fffaf0',fr='#d99a5e'):
    def f(l):
        art=art0
        onwall(l,side,u,z,w,h,fr); onwall(l,side,u+1.5,z+1.5,w-3,h-3,bg); k=max(1,int(min((w-4)/len(art[0]),(h-4)/len(art)))); art=[''.join(c*k for c in q) for q in art for _ in range(k)]; R=len(art); C=len(art[0]); x0=(w-C)/2; z0=(h-R)/2
        def px(a,b):
            i,j=int(a-x0),R-1-int(b-z0); i=C-1-i if side=='L' else i
            return pal[art[j][i]] if 0<=i<C and 0<=j<R and a>=x0 and b>=z0 and art[j][i]!='.' else None
        onwall(l,side,u,z,w,h,px)
    return f
def garland(side,u,z,cols):
    def f(l):
        for i in range(44): onwall(l,side,u+i,z-4*math.sin(i/44*math.pi*2)**2,1,1.2,OL)
        for n,i in enumerate(range(3,44,7)): onwall(l,side,u+i-1,z-4*math.sin(i/44*math.pi*2)**2-4,3,4,cols[n%len(cols)])
    return f
def shelf(side,u,z,c,books):
    def f(l):
        y0=u
        if side=='R': l.box(u,0,z,34,7,3,**wood(c))
        else: l.box(0,u,z,7,34,3,**wood(c))
        x=u+2
        for w,h,q in books:
            if side=='R': l.box(x,1,z+3,w,5,h,mul(q,1.2),q,mul(q,.8))
            else: l.box(1,x,z+3,5,w,h,mul(q,1.2),q,mul(q,.8))
            x+=w
    return f
# ── 가구
def extrude(l,kind,ks,u,z,w,h,f,side):            # 납작한 모양을 두께만큼 겹쳐 세운다. 마지막 면만 앞면 색
    for k in ks[:-1]: l.face(kind,k,u,u+w,z,z+h,lambda a,b: side if f(a,b) else None)
    l.face(kind,ks[-1],u,u+w,z,z+h,f)
def bed(x,y,f,a,b,c,pil,pat=None,head=None,low=False):    # 머리맡은 오른벽(y=0) 쪽. pat 이불 무늬, head 머리판 위에 얹는 모양
    q=pat or plaid(a,b,c); t=0 if not low else -5
    def g(l):
        if not low: l.box(x,y,0,34,48,7,**wood(f))
        l.box(x+1,y+2,7+t if not low else 0,32,45,6,'#fffaf0','#f0e6da','#d9cbc0')
        if not low: l.box(x-1,y,0,36,4,24,**wood(f))
        if head: extrude(l,'left',[y+n for n in range(5)],x-1,23,36,14,head,mul(f,.8))
        l.box(x+4,y+5,13+t,13,12,3,'#ffffff','#f0e8e4','#d8ccd0'); l.box(x+18,y+5,13+t,13,12,3,'#ffffff','#f0e8e4','#d8ccd0')
        z=6 if not low else 1; l.box(x,y+17,z,34,31,8 if not low else 7,q,lambda u,v:mul(q(u,v),.94),lambda u,v:mul(q(u,v),.80)); l.face('top',14 if not low else 8,x,x+34,y+17,y+20,'#fffdf6'); l.box(x+11,y+9,16+t,14,7,4,mul(pil,1.15),pil,mul(pil,.8))
        if not low: l.box(x-1,y+48,0,36,3,11,**wood(f))
    return g
def dotted(a,c,k=9): return lambda u,v: c if (int(u)%k<2 and (int(v)+int(u)//k%2*(k//2))%k<2) else a
def berries(u,v): i,j=int(u)%11,(int(v)+int(u)//11%2*5)%11; return '#5c9a52' if (i,j) in((4,3),(5,3),(6,3)) else '#ffffff' if (i,j)==(5,5) else '#e0465a' if 4<=j<=6 and 3+(j>5)<=i<=7-(j>5) else '#fff0ee'
def fishes(a,c): return lambda u,v: c if ((lambda i,j: abs(j-3)<=(1.6 if 3<=i<=5 else .6 if i in(2,6) else 1.6 if i==8 else .6 if i==7 else -1))(int(u)%12,(int(v)+int(u)//12%2*5)%10)) else a
def catears(c,p):
    def f(u,v):
        for x0 in(1,25):
            m=abs(u-(x0+5)); 
            if v<11-m*1.9: return p if v<7-m*1.9 and v>1 else c
        return None
    return f
def bearears(c,p):
    def f(u,v):
        for x0 in(6,30): 
            d=((u-x0)**2+(v-4)**2)**.5
            if d<5.6: return p if d<2.8 else c
        return c if v<2 else None
    return f
def cloudy(c):
    def f(u,v): return c if any((u-x)**2+(v-y)**2<q*q for x,y,q in((5,0,5.5),(13,3,7),(23,3,7.5),(31,0,5.5))) else None
    return f
def heartop(c):
    def f(u,v): x=(u-18)/8.5; y=(v-3)/8.5; return c if (x*x+y*y-.55)**3-x*x*y*y*y<0 or v<1 else None
    return f
def desk(x,y,c):                               # 왼벽(x=0)에 붙은 책상
    def g(l):
        for q in(y+1,y+33): l.box(x+1,q,0,16,3,18,**wood(mul(c,.92)))
        l.box(x+1,y+22,5,15,11,13,**wood(mul(c,.96))); l.face('right',x+16,y+27,y+29,12,14,'#8a5430'); l.box(x,y,18,20,38,3,**wood(c))
    return g
def laptop(x,y,scr):
    def g(l): l.box(x+3,y,21,10,15,1.5,'#b4aebc','#8a8494','#7a7488'); l.box(x+1,y,22,1.5,15,11,'#6c6678','#5a5468',lambda u,v:'#5a5468' if u<1 or u>=14 or v<1 or v>=10 else scr(u,v))
    return g
def chair(x,y,c):
    def g(l):
        l.box(x+4,y+5,0,3,3,8,OL,OL,OL); l.box(x+1,y+6,0,9,1.5,2,'#6c6688','#4a4660','#302c44'); l.box(x,y,8,12,12,3,mul(c,1.15),c,mul(c,.8)); l.box(x+10,y+1,11,2.5,10,12,mul(c,1.15),c,mul(c,.86))
    return g
def shelfcase(x,y,c,w=36):                      # 오른벽에 붙는 책장
    def g(l):
        l.box(x,y,0,w,11,34,**wood(c)); cols=['#e8785a','#7fb0d8','#f5c04e','#8cc07c','#f29cb2','#a98be0']
        for r in range(3):
            z=2+r*11
            for k in range(2):
                x0=x+2+k*(w/2-1); ww=w/2-3
                def inner(u,v,r=r,k=k):
                    n=int(u)//3; h=[8,7,8,6,8][(n+r)%5]
                    if (r+k)%3==2: return '#fff0d8' if 4<u<11 and v<5 else '#f29cb2' if 5<u<10 and v<8 else mul(c,.55)
                    if n<4+(r+k)%2 and v<h: return mul(cols[(n+r*2+k)%6],.8 if int(u)%3==2 else 1.05 if v>h-2 else 1)
                    return mul(c,.55)
                l.face('left',y+11,x0,x0+ww,z,z+9.5,inner)
    return g
def sofa(x,y,c,pat,ear=None):                            # 왼벽을 등지고 앉는 소파. 뒤에서 앞으로: 등받이, 안쪽 팔걸이, 앉는 자리, 앞 팔걸이
    def g(l):
        A=(mul(c,1.18),c,mul(c,.84)); P=(mul(pat,1.1),mul(pat,.94),mul(pat,.86)); line=mul(c,.68)
        l.box(x,y,0,7,38,23,mul(c,1.2),mul(c,.96),mul(c,.9))
        if ear:
            def e(u,v):
                for m in(6,32):
                    d=((u-m)**2+(v-3)**2)**.5
                    if d<5.5: return ear if d<2.7 else mul(c,.9)
                    if 21>u>=17 and 0: return None
                return None
            extrude(l,'right',[x+1,x+2,x+3,x+4,x+5],y,22,38,9,e,mul(c,1.2))
            for u in(13,24): l.face('right',x+7,y+u,y+u+2,17,19,OL)
            l.face('right',x+7,y+17,y+22,14,18,mul(c,1.12)); l.face('right',x+7,y+18.5,y+20.5,16,17.5,OL)
        l.box(x+7,y,0,14,5,15,*A); l.box(x+7,y+5,0,13,28,8,*A)
        for q in (5,19): l.box(x+7,y+q,8,13,14,4,*P); l.face('right',x+20,y+q+13,y+q+14,8,12,line); l.face('top',12,x+7,x+20,y+q+13,y+q+14,mul(pat,.8))
        l.box(x+7,y+33,0,14,5,15,*A); l.face('left',y+38,x+6,x+7,0,15,line)
    return g
def tower(x,y,a,b):
    def g(l):
        sis=lambda u,v:'#d8b07c' if int(v)%3==2 else '#f2d8a8'; sis2=lambda u,v:'#b98f5e' if int(v)%3==2 else '#d9b884'
        l.box(x,y,0,24,20,3,**wood('#c98f5c')); l.box(x+13,y+3,3,9,13,12,'#fbe8c4','#f2d8a8',lambda u,v:'#5a4038' if (u-6.5)**2+(v-5)**2<16 else '#d9b884'); l.box(x+3,y+6,3,4,4,30,sis,sis,sis2); l.box(x+12,y+2,15,12,16,3,mul(b,1.12),b,mul(b,.82)); l.box(x-1,y+1,33,14,14,3,mul(a,1.12),a,mul(a,.82))
        for z in range(8): l.set(round(OX+x+24-y-3),round(OY+(x+y+26)/2-16+z),OL)
    return g
def rug(x,y,w,d,a,b,c,pat=None):
    def g(l):
        def f(u,v):
            p,q=(u-w/2)/(w/2),(v-d/2)/(d/2); m=(p*p+q*q)**.5
            if m>=1: return None
            if m>.93: return a
            if m>.83: return b
            return pat(u,v) if pat and pat(u,v) else c
        l.face('top',0,x,x+w,y,y+d,f)
    return g
def table(x,y,c):
    def g(l): l.box(x+7,y+7,0,3,3,9,**wood(mul(c,.85))); l.box(x,y,9,18,18,2.5,**wood(c))
    return g
def tv(x,y,c):                                  # 오른벽 쪽 낮은 장 위
    def g(l):
        l.box(x,y,0,26,12,9,**wood('#d99a5e')); l.face('left',y+12,x+12,x+13,1,8,'#9a5c3a')
        l.box(x+4,y+2,9,18,8,15,mul(c,1.15),lambda u,v:'#fffaf0' if False else ('#bfeaf0' if v>8 else '#9cd8e4') if 2<=u<12.5 and 3<=v<12.5 else '#ffe08a' if 14<=u<16.5 and (9<v<11 or 5<v<7) else c,mul(c,.8))
    return g
PL={'g':'#5c9a52','L':'#9ccb68','G':'#3f7a4a','c':'#fff4e0','C':'#e0c8a8','t':'#e8875f','T':'#bf6444','n':'#8a5a3a','y':'#ffe08a','Y':'#f0b84c','p':'#fbc8d4','P':'#f29cb2','w':'#ffffff','W':'#e4dce0','k':OL,'u':'#d9a066','U':'#f2c890','d':'#a8703f','r':'#e0565e','b':'#7fb0e8','B':'#5a88c8','o':'#f4a860'}
PLANT=["......gg........","..gg.gLLg..gg...",".gLLggLLg.gLLg..",".gLLLgLGggLLLg..","..gLLGLGgLLGg...","gg.gLGgGgLGg.gg.","gLLggGgGgGg.gLLg",".gLLGgGGgGggLLg.","..ggGGGGGGGGgg..","....gGGgGGgg....","......nGn.......","...tttttttttt...","...TTTTTTTTTT...","....tttttttT....","....tttttttT....",".....ttttTT....."]
LAMP=["....yyyyy....","...yycccyy...","..yyccccyyY..","..yycccccyY..",".yyyccccyyyY.",".YYYYYYYYYYY.","......n......","......n......","......n......","......n......","......n......","......n......","......n......","......n......","......n......","......n......","....nnnnn....","...nnnnnnn..."]
BEAR=["..uu......uu..",".uUUu....uUUu.",".uUuuuuuuuuUu.","..uuuuuuuuuu..",".uuukuuuukuuu.",".uuuukkkkuuuu."[:0]or".uuuUUUUUUuuu.",".uuuUUkkUUuuu.","..uuuUUUUuuu..","...rrrrrrrr...",".uuuurrruuuuu.","uuuuUUUUUUuuuu","uuuUUUUUUUUuuu",".uuUUUUUUUUuu.",".uuuUUUUUUuuu.","UUUuuuuuuuuUUU","UUUu......uUUU"]
GIFT=["..rr..rr..",".rwwrrwwr.","rrrrrrrrrr","ppprrrrppp","PpprrrrppP","PpprrrrppP","PpprrrrppP","PPPrrrrPPP"]
CUSH=["..yyyyyy..",".yyyyyyyyY","yyyyoyyyyY","yyyyyyyyyY",".YYYYYYYY."]
MOON=lambda u,v:['#6fd0e4','#78a8f0','#9c8cf0','#d08cea','#f49cc4'][min(4,int(u//3))]
def spr(rows,x,y,z=0,ox=0,oy=0): return lambda l:l.art(rows,x,y,z,PL,ox,oy)

def bricks(a,b): return lambda u,v: b if int(v)%6==5 or (int(u)+(6 if int(v)//6%2 else 0))%12==0 else a
def clouds(a,c):
    def f(u,v):
        n=int(v)//18; x=(int(u)+n*13)%30-9; y=int(v)%18-7; return c if (abs(x)<6 and 0<=y<3) or (abs(x+1)<3 and 0<=y<5) else a
    return f
def stars(a): return lambda u,v:'#ffe9a0' if (int(u)*7+int(v)*13)%97==0 or (int(u)%22==9 and int(v)%20 in(9,10,11)) else a
def grass(u,v): k=(int(u)*11+int(v)*17)%53; return '#ffffff' if (int(u)*7+int(v)*5)%131==0 else '#6fae5a' if k<5 else '#a4d47e' if k<9 else '#8cc46c'
def polka(c,k=12): return lambda u,v: c if int(u)%k<3 and (int(v)+int(u)//k%2*(k//2))%k<3 else None
def wardrobe(x,y,c):
    def g(l):
        l.box(x,y,0,30,13,35,**wood(c)); 
        for a in(2,16): l.face('left',y+13,x+a,x+a+12,8,32,mul(c,1.14)); l.face('left',y+13,x+a+1.5,x+a+10.5,10,30,mul(c,1.02))
        l.face('left',y+13,x+2,x+28,2,6.5,mul(c,1.1)); l.face('left',y+13,x+14,x+16,8,32,mul(c,.7))
        for a in(12,16): l.face('left',y+13,x+a,x+a+1.8,18,22,'#ffe08a')
        l.face('left',y+13,x+13,x+17,3.5,5,'#ffe08a')
    return g
def washer(x,y):
    def f(u,v):
        d=((u-10)**2+(v-10)**2)**.5
        if d<8: return '#8a94ac' if d>=6.4 else '#ffffff' if (int(u),int(v)) in((7,13),(8,14),(12,7)) else '#f29cb2' if (u-8)**2+(v-7)**2<6 else '#ffd86a' if (u-12.5)**2+(v-8.5)**2<5 else '#7cc4e4' if v<11 else '#c4e8f4'
        if v>=20: return '#e0665c' if 2<=u<4.5 and 21<=v<23.5 else '#5a5468' if 11<=u<18 and 21<=v<23.5 else '#e4eaf2'
        return '#f8fafc'
    return lambda l: (l.box(x,y,0,20,16,25,'#ffffff',f,'#c4ccd8'), l.art(["bbbbbb",".tttt.","tttttt","tttttt"],x+12,y+8,25,{'b':'#8ab8e8','t':'#ffffff'}))
def fireplace(x,y):
    br=bricks('#c4705c','#e0a890')
    def f(u,v):
        m=abs(u-16)
        if m<8 and v<15-max(0,m-5): 
            h=9-m*.9+(int(u)%3==1)*3
            return '#6a4632' if v<2.5 else '#fff0a0' if v<h*.5 else '#ffb84c' if v<h*.78 else '#f0703c' if v<h else '#3a2430'
        return br(u,v)
    return lambda l: (l.box(x,y,0,32,10,25,'#d88470',f,lambda u,v:mul(br(u,v),.8)), l.box(x-1,y,25,34,12,3,**wood('#e8d8c0')), l.art(["..y..",".yoy.","..w..","..w..","..w.."],x+7,y+7,28,{'y':'#ffd457','o':'#f0703c','w':'#ffffff'}))
def vanity(x,y):
    def m(u,v): d=((u-9)/9)**2+((v-11)/11)**2; return None if d>=1 else '#f7a8ba' if d>=.68 else '#ffffff' if int(u+v)%13 in(0,1) else '#c8ecf4'
    c='#fff0f2'
    return [lambda l:(desk(x,y,c)(l),extrude(l,'right',[x+1,x+2,x+3],y+10,21,18,22,m,'#e2849a'),l.box(x+10,y+4,21,4,4,5,'#ffe0f0','#f4a8cc','#d880a8'),l.box(x+9,y+30,21,5,5,3,'#b8dcf4','#8cc0e4','#6ca0c4')),
     lambda l:(l.box(x+25,y+14,0,2,2,8,'#e8c060','#d9a43c','#b8842c'),l.box(x+33,y+14,0,2,2,8,'#e8c060','#d9a43c','#b8842c'),l.box(x+25,y+22,0,2,2,8,'#e8c060','#d9a43c','#b8842c'),l.box(x+33,y+22,0,2,2,8,'#e8c060','#d9a43c','#b8842c'),l.box(x+23,y+12,8,13,13,4,'#ffc4d0','#f29cb2','#d87c94'))]
def tea(x,y):
    c='#e0a870'
    return [lambda l:l.box(x+2,y,0,12,12,4,'#f7a8b8','#ec8ca0','#cc6c84'),
     lambda l:(l.box(x+4,y+17,0,3,3,8,**wood(c)),l.box(x+16,y+17,0,3,3,8,**wood(c)),l.box(x+16,y+31,0,3,3,8,**wood(c)),l.box(x+2,y+15,8,19,21,3,**wood(c)),l.art(["...r...","..www..",".wwwww.",".pwpwp.",".uuuuu.","wwwwwww"],x+9,y+23,11,{'r':'#e0465a','w':'#ffffff','p':'#f29cb2','u':'#f2d8a8'}),l.art(["www.","wwwk","wwwk","www."],x+17,y+31,11,{'w':'#a8d4ec','k':'#7cb0d0'})),
     lambda l:l.box(x+24,y+20,0,12,12,4,'#a8d4b8','#84bc9c','#649c7c')]
def fridge(x,y,c):
    def g(l):
        l.box(x,y,0,20,14,32,mul(c,1.15),c,mul(c,.82)); l.face('left',y+14,x,x+20,20,21,mul(c,.6))
        for z,h in((11,7),(23,6)): l.face('left',y+14,x+2.5,x+4.5,z,z+h,'#fffaf0')
        for a,b,q in((11,26,'#ffd86a'),(14,23,'#f29cb2'),(10,14,'#7fb0e8')): l.face('left',y+14,x+a,x+a+3,b,b+3,q)
    return g
HEART=[".rr.rr.","rrrrrrr","rrrrrrr",".rrrrr.","..rrr..","...r..."]
TUX=["k...k","kkkkk","kykyk","kwwwk"]; BEARF=["u...u","uuuuu","ukuku","ucncu",".ucu."]; NEON=["m.....m","mm...mm","mmmmmmm","m.....m","mo...om","m.....m",".mmmmm."]
YARN=["..yyyy..",".yYyyyy.","yyyYyyyy","yYyyYyyY","yyYyyYyy",".yyYyyY.","..yyyy.."]
SH=(60,30,50,50)
def shadow(*r): return lambda l: l.face('top',0,r[0],r[0]+r[2],r[1],r[1]+r[3],SH)
WOOD='#d99a5e'
# ── 액자와 벽 장식 더. 왼벽 그림은 좌우를 뒤집어야 바로 보인다
def paint(u,z,w,h,f,side='R'): return lambda l: onwall(l,side,u,z,w,h,f)
def rows(u,z,art,pal,side='R'):
    R_,C_=len(art),max(map(len,art))
    def f(a,b): i,j=int(a),R_-1-int(b); i=C_-1-i if side=='L' else i; return pal.get(art[j][i]) if 0<=j<R_ and 0<=i<len(art[j]) else None
    return paint(u,z,C_,R_,f,side)
def scene(u,z,w,h,f,fr=WOOD):                    # 그림을 함수로 그린 액자. f(가로, 세로) 는 안쪽 좌표
    def g(a,b): i=w-1-int(a); j=int(b); return fr if i<1 or i>=w-1 or j<1 or j>=h-1 else mul(fr,1.2) if i==1 or j==h-2 and False else f(i-1,j-1)
    return paint(u,z,w,h,g,'L')
def photo(name,bg,fr):                           # 우리 고양이 사진
    im=Image.open(OUT+'/assets/'+name).convert('RGBA').crop((3,8,21,21)); q=im.load()
    def f(i,j): c=q[i,12-j] if 0<=i<18 and 0<=j<13 else (0,0,0,0); return c if c[3] else bg
    return scene(61,34,20,17,f,fr)
def sea(i,j): return '#fff3b0' if (i-12)**2+(j-10)**2<5 else '#ffffff' if (i in(4,5,6) and j==7-abs(i-5) or i==5 and 5<j<10) else '#e0665c' if j==5 and 3<=i<=7 else '#4ca8cc' if j<5 and (i+j*3)%7 else '#8fdcea' if j<5 else '#c8ecf6'
def mount(i,j): h=11-abs(i-6)*1.3; k=8-abs(i-13)*1.2; return '#ffffff' if j<h and j>7 else '#7f9cc0' if j<h else '#a4bcd8' if j<k else '#8cc07c' if j<3 else '#ffd0a0' if j<10 else '#ffb49c'
def fish(i,j):
    A=["....bbbb.....","..bbBbBbbb..b","bwkbBbBbBbbbb","bbbbBbBbBbbbb",".wwwwwwwww..b","...wwwww....."]; j=5-(j-5); i-=2
    return {'b':'#6f9cc4','B':'#3f6488','w':'#eef6fa','k':OL}.get(A[j][i],'#fff2d6') if 0<=j<6 and 0<=i<13 else '#fff2d6'
def bouquet(i,j):
    A=["...pp..yy...","..pPpyyoyy..","..ppp.yyy...",".bb.g..g.pp.","bBbbg.g.pPp.",".bb..gg..pp.","...g.gg.g...","....gggg....","...wwwwww...","...wqwwqw...","....wwww....","....wwww...."]; j=11-j; i-=2
    return {'p':'#f29cb2','P':'#e0566a','y':'#ffd457','o':'#e8893c','b':'#8ab8e8','B':'#4c7cc0','g':'#5c9a52','w':'#ffffff','q':'#9cc4dc'}.get(A[j][i],'#e4f0dc') if 0<=j<12 and 0<=i<12 else '#e4f0dc'
def calendar(i,j): return '#e0665c' if j>10 else '#ffffff' if (i%3==2 or j%3==2 or j>8 or j<1) else '#f29cb2' if (i//3,j//3)==(3,1) else '#c8c0d0'
def ring(cx,cy,r0,r1,c): return lambda a,b: c(a,b) if callable(c) and r0<=((a-cx)**2+(b-cy)**2)**.5<r1 else c if not callable(c) and r0<=((a-cx)**2+(b-cy)**2)**.5<r1 else None
def clock(a,b):
    d=((a-8.5)**2+(b-8.5)**2)**.5; i,j=int(a),int(b)
    return None if d>=8.5 else '#e8785a' if d>=6.6 else OL if (i==8 and 8<=j<13) or (j==8 and 8<=i<12) else '#c8a888' if (i,j) in((8,3),(8,14),(3,8),(14,8)) else '#fffaf0'
def mirror(a,b):
    d=((a-7.5)/7.5)**2+((b-10)/10)**2; return None if d>=1 else '#f0b84c' if d>=.66 else '#ffffff' if int(a-b*.6)%11 in(0,1) else '#bfe4ee'
def wreath(a,b):
    i,j=int(a),int(b); d=((a-9)**2+(b-9)**2)**.5
    if 7<=i<=10 and j<=3 or (4<=i<=13 and 1<=j<=4 and abs(i-8.5)>1.5 and abs(j-2.5)<abs(i-8.5)*.7): return '#e0465a' if (i+j)%4 else '#ff8090'
    return None if not 4.4<=d<8.6 else '#ffd457' if (i*5+j*3)%17==0 else '#e0465a' if (i*3+j*7)%19==0 else '#3f7a4a' if (i+j)%3==0 else '#6fae5a'
def cork(a,b):
    i,j=int(a),int(b)
    if i<1 or i>=27 or j<1 or j>=17: return '#a86a40'
    for x,y,w,h,c in((3,8,7,7,'#fff6b0'),(12,9,6,6,'#fbc8d4'),(20,7,5,7,'#c4e8f0'),(5,2,8,5,'#ffffff'),(16,2,6,5,'#d0ecc0')):
        if x<=i<x+w and y<=j<y+h: return '#e0465a' if (i==x+w//2 and j==y+h-1) else mul(c,.8) if (j-y)%2==1 and x<i<x+w-1 and j<y+h-2 else c
    return '#d9a870' if (i*7+j*5)%11 else '#c08c58'
def rainbow(a,b):
    i,j=int(a),int(b); d=((a-14)**2+(b-3)**2)**.5
    if any((a-x)**2+(b-y)**2<q for x,y,q in((4,4,9),(8,3,7),(1.8,3,4),(24,4,9),(20,3,7),(26.2,3,4))): return '#ffffff' if j>1 else '#dce8f4'
    return ['#b48ce0','#7fb0f0','#8cd08c','#ffe07a','#ffb070','#f4808c'][min(5,int((d-6)/1.25))] if 6<=d<13.5 and j>=3 else None
def beads(a,b):
    i,j=int(a),int(b); n,x=i//6,i%6
    if j>=20: return '#c98f5c'
    top=[4,0,2,0,4][n] if n<5 else 99; k=(20-j)
    if n>4 or j<top: return None
    if k%6 in(3,4,5) and 1<=x<=3 and not (k%6!=4 and x!=2): return ['#f4808c','#ffd86a','#8cd0a8','#8ab8f0','#c09ce8'][(n+k//6)%5]
    return '#e8d8c0' if x==2 else None
def lights(l):
    for i in range(44): onwall(l,'R',42+i,57-4*math.sin(i/44*math.pi*2)**2,1,1.2,'#5c7a4a')
    for n,i in enumerate(range(3,42,8)):
        z=57-4*math.sin(i/44*math.pi*2)**2-6; A=["..y..","yyyyy",".yyy.",".y.y."]; onwall(l,'R',40+i,z+1,5,4,lambda a,b:{'y':'#ffe27a' if int(b)>1 else '#ffc84c'}.get(A[3-int(b)][int(a)]))
CUCKOO=["......r......",".....rRr.....","....rRrRr....","...rRrRrRr...","..rRrRrRrRr..",".rRuuuuuuuRr.","..uukkkkkuu..","..uukyykkuu..","..uuuuuuuuu..","..uuwwwwwuu..","..uuwkwwwuu..","..uuwkkwwuu..","..uuwwwwwuu..","..uuuuuuuuu..",".TTTTTTTTTTT.","....y...y....","....y...y....","....g...g....","....g...y....","........g...."]
HANG=["......t......",".....t.t.....","....t...t....","...t.....t...","..t.gg.gg.t..",".tggLggLggLt.",".gLggGLgGggg.","ggwwwwwwwwwgg","gGwwwwwwwwwLg","Lg.wwwwwww.gg","gg..wwwww..Gg","G....t.t....g","g.....t.....L","......t......"]
BONE=["bb.........b..b.........","bbb....b..bb..bb..bbbb..",".bbb..bb..b...b..bbbbbb.","..bbb.b..bb..bb..bbkbbbb","...bbbbbbbbbbbbbbbbbbbbb","..bbb.b..bb..bb..bbbbbb.",".bbb..bb..b...b..bbbbb..","bbb....b..bb..bb..bbb...","bb.........b..b........."]
XP={'r':'#d8604e','R':'#b8443c','u':'#c98f5c','k':'#4a3028','y':'#ffd457','w':'#fffaf0','T':'#8a5430','g':'#6fae5a','L':'#a4d47e','G':'#3f7a4a','t':'#c8a888','b':'#ffffff'}
DUCK=["...yyyy...","..yyyyyy..","..yykyyyoo","..yyyyyyoo","y..yyyyy..","yyyyyyyyy.","yyyYYyyyyy","yyyyYYyyyy",".yyyyyyyy.","..YYYYYY.."]
CACT=[".....p....","....ggg...",".g..gLg...","gLg.gLg.g.","gLg.gLggLg",".gggGLggLg","...gGLggg.","....GLg...",".tttttttt.",".TTTTTTTT.","..tttttt..","..tttttT..","...tttt..."]
BOOKS=["...bbbbbbbb.","...bwwwwwwb.",".rrrrrrrrrr.",".rrrrrrrrww.","..yyyyyyyyyy","..yyyyyyyyww",".ppppppppp..",".wwppppppp..","gggggggggggg","ggggggggggww"]
BOWL=["..wwwwwww..",".w.......w.","waaaaaaaaaw","waaoaaaaaaw","waooooaoaaw","wakooooooaw","waooooaoaaw",".waaaaagaw.",".wuuuuguuw.","..wwwwwww.."]
CUSHH=[".rrr...rrr.","rRrrr.rrrrr","rrrrrrrrrrr","rrrrrrrrrrr",".rrrrrrrrr.","..rrrrrrr..","...rrrrr...","....rrr....",".....r....."]
XT={**PL,'a':'#a8dcec','L':'#a4d47e','R':'#ff9ca4'}
def sprx(art,x,y,z=0): return lambda l:l.art(art,x,y,z,XT)
# ── 종류마다 3의 배수가 되게 채운 것들
def shaped(f):                                   # 화면에서 똑바로 보이는 모양 러그. f(가로, 세로): 가운데가 0, 위가 +
    def g(l):
        for k,dim in((0,.74),(1,1)): l.face('top',k,14,114,16,116,lambda u,v:(lambda c:c and mul(c,dim))(f(u-v,50-(u+v)/2)))
    return g
def inheart(X,Y): X,Y=X/33,(Y+2)/17; return (X*X+Y*Y-1)**3-X*X*Y*Y*Y<0
def heartrug(X,Y): return None if not inheart(X,Y) else '#fff0f3' if not inheart(X*1.13,Y*1.16+.6) else '#f8a4b8' if int(X+80)%12<3 and int(Y+40+int(X+80)//12%2*4)%8<2 else '#f07e98'
def pawrug(X,Y):
    for x,y,a,b,c in((0,-5,22,11,'#fbc0c8'),(-29,3,8,6,'#fbc0c8'),(-11,12,8,6,'#fbc0c8'),(11,12,8,6,'#fbc0c8'),(29,3,8,6,'#fbc0c8')):
        if ((X-x)/a)**2+((Y-y)/b)**2<1: return '#ee94a4' if ((X-x)/a)**2+((Y-y)/b)**2>.72 else c
    return '#fff8ee' if (X/43)**2+(Y/21.5)**2<1 else None
def bowhead(u,v):
    d=((u-18)**2+v*v)**.5
    return None if d>=14 and v>=2 else '#fff6ec' if d<3.5 or d>=14 else ['#b48ce0','#7fb0f0','#8cd08c','#ffe07a','#ffb070','#f4808c'][min(5,int((d-3.5)/1.75))]
def shellhead(u,v):
    t=math.atan2(v+1,u-18); d=((u-18)**2+(v+1)**2)**.5; e=13+1.4*abs(math.sin(t*4.5))
    return None if d>=e and v>=2 else '#f4a08c' if d<3 or abs(math.sin(t*4.5))<.3 else '#ffd4c4'
def vend(x,y):
    def f(u,v):
        i,j=int(u),int(v)
        if 2<=i<14 and 13<=j<30: 
            if j in(13,18,24) : return '#8a94ac'
            return ['#e0465a','#5cb0e0','#ffd457','#6fae5a','#f0963c'][(i//3+(j//6)*2)%5] if i%3!=1 and (j-14)%6<4 else '#eaf6fa'
        if 16<=i<19: return '#ffe08a' if j in(26,27) else '#2b2840' if 20<=j<23 else '#ffffff' if j in(16,17) else '#c23c48'
        if 3<=i<14 and 4<=j<9: return '#3a2430' if j<8 else '#8c2c3c'
        return '#ffffff' if 10<=j<11 else '#e0565e'
    return lambda l:(l.box(x,y,0,20,15,33,'#f48c88',f,'#b03c48'),l.face('right',x+20,y+3,y+12,12,24,'#c85058'))
def aqua(x,y):
    A=["...oo......",".oowoo..o..","okowooooo..","ooowooo.o..",".oo.oo....."]
    def f(u,v):
        i,j=int(u),int(v)
        if j>=15: return '#5a5468'
        if j<2: return '#f0dca0' if (i*7+j)%5 else '#d8b868'
        for x0,y0,c,q in((3,8,'#f0803c','#ffffff'),(18,5,'#ffd457','#fff6cc')):
            a,b=i-x0,j-y0
            if 0<=b<5 and 0<=a<11:
                t=A[4-b][a]
                if t!='.': return {'o':c,'w':q,'k':OL}[t]
        if i in(15,16) and j<9+(i==16) or i==29 and j<11 or i in(2,) and j<6: return '#5cae6a' if j%3 else '#8cd08c'
        if (i,j) in((8,3),(9,5),(24,12),(25,13),(14,12)): return '#ffffff'
        return '#8cd4ec' if j>11 else '#6cc0e0'
    return lambda l:(l.box(x,y,0,32,13,9,**wood('#b87c50')),l.face('left',y+13,x+15.5,x+16.5,1,8,'#7c4c30'),l.face('left',y+13,x+13,x+14.5,4,6,'#ffe08a'),l.face('left',y+13,x+17.5,x+19,4,6,'#ffe08a'),l.box(x,y,9,32,13,16,'#a8e0f0',f,lambda u,v:'#5a5468' if v>=15 else '#4ca0c4'),l.face('top',25,x+3,x+29,y+3,y+10,'#5a5468'))
def piano(x,y):
    c='#7c4a34'
    return [lambda l:(l.box(x,y,0,9,36,26,mul(c,1.25),c,mul(c,1.02)),l.face('right',x+9,y+3,y+33,14,23,mul(c,1.18)),l.face('right',x+9,y+12,y+24,14,21,lambda u,v:'#3a2430' if int(v)%2==0 and 1<u<11 and int(u*3+v)%4 else '#fffaf0'),
      l.box(x+9,y+1,0,6,2.5,9,mul(c,1.2),c,mul(c,.9)),l.box(x+9,y+32.5,0,6,2.5,9,mul(c,1.2),c,mul(c,.9)),l.box(x+9,y,9,8,36,3,lambda u,v:mul(c,1.2) if v<2 or v>=34 else '#2b2032' if u<4.5 and int(v)%4 in(0,1) and int(v)//4%4!=3 else '#ddd2d0' if int(v)%4==3 else '#ffffff',mul(c,1.05),mul(c,.95))),
     lambda l:(l.box(x+24,y+12,0,2,2,8,**wood(c)),l.box(x+32,y+12,0,2,2,8,**wood(c)),l.box(x+24,y+22,0,2,2,8,**wood(c)),l.box(x+32,y+22,0,2,2,8,**wood(c)),l.box(x+23,y+11,8,12,14,3,'#e8707c','#cc505e','#a83c4c'))]
def kotatsu(x,y):
    q=plaid('#e8707c','#f4a08c','#ffe0c8')
    return [lambda l:(l.box(x,y,0,28,34,3,q,lambda u,v:mul(q(u,v),.94),lambda u,v:mul(q(u,v),.82)),l.box(x+2,y+2,3,24,30,7,q,lambda u,v:mul(q(u,v+3),.92),lambda u,v:mul(q(u,v+3),.8)),l.box(x+3,y+4,10,22,26,2,**wood('#c98a50')),
      l.art(["..ooo...",".ogooo..","ooooogo.","ooooooooo","ddddddddd",".ddddddd."],x+13,y+18,12,{'o':'#f79a3c','g':'#6fae5a','d':'#a8703f'}),l.art(["ww.","wwk","ww."],x+20,y+27,12,{'w':'#ffffff','k':'#b8c4d8'}))]
GUITAR=["...kk...","..yTTy..","..yTTy..","...TT...","...TT...","...TT...","...TT...","...TT...","...TT...","..uTTu..",".uuTTuu.",".uuTTuu.","..uTTu..","..ukku..",".uukkuu.","uuuuuuuu","uuTTTTuu","uuuuuuuu",".uuuuuu.","..uuuu.."]
MOONA=["......yyyy........","....yyyyy.........","...yyyyy......s...","..yyyyy......sss..","..yyyy......sssss.",".yyyyy.......sss..",".yykyyy......s.s..",".yyyyyyy..........",".Yypyyyyy...y.....",".Yyyyyyyyyyyy..s..","..Yyyyyyyyyy..sss.","...YYyyyyyY....s..",".....YYYY........."]
STARL=["......y......",".....yyy.....",".yyyyyyyyyyy.","..yywyyyyyY..","...yykykyY...","...yyyryyY...","..yyyyyyyyY..","..yyY...YyY..","......d......","......d......","....ddddd...."]
GACHA=["..rrrrrrr..",".rwwwwwwwr.",".wpaaayaaw.",".waygapapw.",".wpabayagw.",".wgypabpyw.",".rrrrrrrrr.",".rryyyyyrr.",".rryRwRyrr.",".rryyyyyrr.",".rrrkkkrrr.",".qqqqqqqqq."]
CAKE3=["......r......",".....www.....","....wwwww....","....pPpPp....","....ppppp....","..wwwwwwwww..","..yyryyyryy..","..yyyyyyyyy..","wwwwwwwwwwwww","pPppPppPppPpp","ppppppppppppp",".UUUUUUUUUUU."]
TULIPB=["..r.r...y.y..",".rrrrr.yyyyy.",".rwrrR.ywyyU.",".rwrrRgywyyU.","..rRR.g.yUU..","...g.pppp.g..",".g.g.pwpP.gg.",".gggggpPggg..","WWWWWWWWWWWWW","xwxxxxxxxxxXX",".xwxxxxxxxXX.",".xwxxxxxxxXX.","..xxxxxxxXX.."]
MINIW=["ttttttttttttt","twwwtttttywtT","TTTTTTTTTTTTT","wwwwkkkkkwwwW","wwwkxxxxxkwwW","wwkxwxxxxxkwW","wwkxxxxxxxkwW","wwkrrwrrwwkwW","wwkrwwrrrrkwW","wwwkrrwrrkwwW","wwwwkkkkkwwwW","wwwwwwwwwwwwW",".kk.......kk."]
TROPHY=["......y......",".....yyy.....","...yywyyyY...","....yyyyY....","....yY.yY....","......z......",".....zzz.....","......z......","......z......","...yyyyyyY...","...yYyYyYY...","..nnnnnnnnn..",".nnnyyyyynnN.",".NNNNNNNNNNN."]
CUPP=["...y...r.....",".b.y...r.g...",".b.y.o.r.g...",".b.y.o.r.g...",".bPyPoPrPgP..","PPPPPPPPPPPp.","wwwwwwwwwwww.","PPPPPyPPPPPp.","PPPPyyyPPPPp.","PPPPPyPPPPPp.","wwwwwwwwwwww.","PPPPPPPPPPPp.",".pppppppppp.."]
PUPPY=["..tt.....tt..",".ttuuuuuuutt.","tttuuuuuuuttt","ttukkuuukkutt","t.ukwuuukwu.t","..uuuuuuuuu..","..wwwkkkwww..","...wwwkwww...","..rrrryrrrr..","..uuwwwwwuu..",".uuuwwwwwuuu.",".uuuwwwwwuuu.",".ww.wwwww.ww."]
GLOBE=["....aaaaa....","..aggaaaagn..",".agggaaaaaan.",".aggggaaggan.","aaggaaaggggan","aaagaaaggggan","aaaggaaagggan",".aaggaaaggnn.",".aaagaaaaan..","..aaaaaaan.n.","....aaaaa.n..",".....nnnnn...","......n......","...ooooooo..."]
def neon(art,pal): w=max(map(len,art))+4; b=['n'*w]; return rows(65-w//2,37,['m'*w]+b+['n'*2+r.replace('.','n').ljust(w-2,'n') for r in art]+b+['m'*w],{'n':'#3a3254','m':'#5c5280',**pal})
CUPN=["...pp....pp.......", "...pp....pp.......", ".....pp....pp.....", ".....pp....pp.....", "..................", "yyyyyyyyyyyyyy....", "yyyyyyyyyyyyyyyyy.", "yywwwwwwwwwwyy.yyy", "yywwwwwwwwwwyy..yy", "yy..........yy.yyy", "yyy........yyyyyy.", ".yyyyyyyyyyyy.....", "..yyyyyyyyyy......", "..................", "cccccccccccccc...."]
INVAD=[''.join(c*2 for c in q) for q in ["..g.....g..","...g...g...","..ggggggg..",".gg.ggg.gg.","ggggggggggg","g.ggggggg.g","g.g.....g.g","...gg.gg..."] for _ in (0,1)]
NOREN=["TTTTTTTTTTTTTTTTTTTTTTTTTTTT", ".bbbbbbbbbbbbbbbbbbbbbbbbbb.", ".bbbbbbbbwwbbwwbbwwbbbbbbbb.", ".bbbbbbbbwwbbwwbbwwbbbbbbbb.", ".bbbbbbbbwwbbwwbbwwbbbbbbbb.", ".bbbbbbbbbbbbbbbbbbbbbbbbbb.", ".bbbbbwwbbbbbbbbbbbbwwbbbbb.", ".bbbbwwbbbbbbbbbbbbbbwwbbbb.", ".bbbbwwwbbbbbbbbbbbbwwwbbbb.", ".bbbbbwwwwbbbbbbbbwwwwbbbbb.", ".bbbbbbbwwwwwwwwwwwwbbbbbbb.", ".bbbbbbbbbbbbbbbbbbbbbbbbbb.", ".bbbbbbbb.bbbbbbbb.bbbbbbbb.", ".bbbbbbbb.bbbbbbbb.bbbbbbbb.", ".bbbbbbbb.bbbbbbbb.bbbbbbbb.", ".bbbbbbbb.bbbbbbbb.bbbbbbbb.", ".BBBBBBBB.BBBBBBBB.BBBBBBBB."]
ROBOT=["....r....","....k....",".aaaaaaa.",".awwawwa.",".awkawka.",".aaaaaaa.",".aakkkaa.","..WWWWW..","wWWyWrWWw","wWWWWWWWw","wWWWWWWWw","..kk.kk..",".WWW.WWW."]
MUSH=["...rrrrr...",".rrwwrrrrr.","rrrwwrrwwrr","rrrrrrrwwrr","rwwrrrrrrrr","rrrrrrrrwrr",".UUUUUUUUU.","...cccccc..","...ckcckc..","...cccccc..","...cppppc..","....cccc..."]
# ── 벽지·바닥·러그·소품 늘리기(6개씩)
def hsh(i,j): n=(i*374761393+j*668265263)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff; return ((n^(n>>16))&1023)/1023
def noise(x,y):
    i,j=math.floor(x),math.floor(y); a,b=x-i,y-j; a,b=a*a*(3-2*a),b*b*(3-2*b)
    return (hsh(i,j)*(1-a)+hsh(i+1,j)*a)*(1-b)+(hsh(i,j+1)*(1-a)+hsh(i+1,j+1)*a)*b
def marble(a,cloud,vein,fine,grout,k=26,hi=None):   # 대리석: 큰 결 하나, 잔결 하나, 옅은 얼룩. 장마다 무늬가 다르다
    def f(u,v):
        i,j=int(u)//k,int(v)//k; x,y=u%k,v%k
        if x<1 or y<1: return grout
        if hi and (x<2 or y<2): return hi
        x,y=(x,y) if (i+j)%2 else (y,x); x+=i*61+j*17; y+=j*47+i*29
        n=noise(x/15,y/15); t=(x*.8+y*.35)/27+n*.95+noise(x/6,y/6)*.1; d=abs(t%1-.5); m=noise(x/19+7,y/19+3); e=abs(((y*.85-x*.3)/31+m*.9)%1-.5)
        return vein if d<.026 else fine if e<.018 and m>.3 else cloud if .026<=t%1-.5<.17 or e<.05 and m>.5 else a
    return f
def motif(bg,arts,pal,kw,kh):                    # 작은 그림을 엇갈려 찍은 벽지. 위아래는 z 가 위라 뒤집는다
    def f(u,v):
        j=int(v)//kh; q=int(u)+(kw//2 if j%2 else 0); art=arts[(q//kw+j)%len(arts)]; x,y=q%kw,len(art)-1-int(v)%kh
        c=art[y][x] if 0<=y<len(art) and x<len(art[y]) else '.'; return pal.get(c) or bg
    return f
def gingham(a,b,c,k=5): return lambda u,v: c if int(u)//k%2 and int(v)//k%2 else b if int(u)//k%2 or int(v)//k%2 else a
def bands(cs,k=9): return lambda u,v: mul(cs[int(v)//k%len(cs)],1.035) if int(v)%k==k-1 else cs[int(v)//k%len(cs)]
def wains(top,a,hi,lo,h=34):                     # 아래쪽은 나무 판, 위쪽은 벽지
    def f(u,v):
        if v>=h: return top(u,v)
        if v>=h-2: return hi
        if v>=h-3: return lo
        x=int(u)%16; y=int(v); return lo if x==0 else hi if x==1 else lo if (x in(4,13) and 9<=y<=27) or (y==27 and 4<=x<=13) else hi if y==9 and 4<=x<=13 else a
    return f
SBERRY=["..g.g..",".ggggg.",".rrrrr.","rrwrrwr","rrrrrrr",".rwrrr.","..rrr..","...r..."]
SFLOW=["..w..",".www.","wwyww",".www.","..w.."]
PAWS=[".p...p.","pp.p.pp","...p...",".ppppp.","ppppppp","ppppppp",".pp.pp."]
TULW=["r.r.r","rrrrr","rrrrr",".rrr.","..g..","g.g.g","gggg.","..g.."]; DAIW=[".w.w.","wwyww",".www.",".w.w.","..g..",".gg..","..g..","..g.."]
def herring(cs,line,w=5,n=3):
    def f(u,v):
        i,j=int(u)//w,int(v)//w; k=(i-j)%(2*n); x,y=int(u)%w,int(v)%w; flat=k<n; i0,j0=(i-k,j) if flat else (i,j-(2*n-1-k))
        if flat and (y==w-1 or k==n-1 and x==w-1) or not flat and (x==w-1 or k==n and y==w-1): return line
        c=cs[int(hsh(i0,j0)*len(cs)*.999)]; return mul(c,1.05) if (y==0 if flat else x==0) else c
    return f
HTILE=["............",".rrr..rrr...","rrrrrrrrrr..","rwrrrrrrrr..","rrrrrrrrrr..",".rrrrrrrr...","..rrrrrr....","...rrrr.....","....rr......"]
def hearttile(a,b,c,g,k=20):
    def f(u,v):
        x,y=int(u)%k,int(v)%k
        if x==0 or y==0: return g
        X,Y=(x-y)/9.5,(k+.5-x-y)/9.5+.12; on=(X*X+Y*Y-1)**3-X*X*Y*Y*Y<0 and (int(u)//k+int(v)//k)%2==0      # 화면에서 똑바로 선 하트
        return c if on else b if (int(u)//k+int(v)//k)%2 else a
    return f
def plush(a,hi,lo,line):                         # 폭신한 카펫: 털결과 마름모 누빔
    def f(u,v):
        p,q=int(u)%24,int(v)%24; h=hsh(int(u),int(v)*3); return line if p==0 or q==0 else hi if p==1 or q==1 or h>.9 else lo if h<.1 else a
    return f
E2=lambda X,Y,x,y,a,b: ((X-x)/a)**2+((Y-y)/b)**2
def beastrug(kind):
    fur,rim,ear,muz=dict(bear=('#d8a26c','#b87c4c','#f4cfa4','#fff0da'),cat=('#5a5468','#3f3a4c','#f2a8b0','#fff9f0'))[kind]
    def f(X,Y):
        if E2(X,Y,0,-3,40,18)<1:
            ax=abs(X)
            if kind=='bear':
                if E2(ax,Y,15,0,3.4,2.4)<1: return '#4a3038'
                if E2(X,Y,0,-6,4.6,2.2)<1: return '#4a3038'
                if E2(X,Y,0,-9,13,6.4)<1: return '#8a5a44' if ax<1 and -11<Y<-7 or 1<=ax<5 and abs(Y+11.4-(ax-1)*.3)<.6 else muz
            else:
                if E2(ax,Y,16,-1,4.4,3.4)<1: return '#4a3038' if ax>14.5 and ax<17.5 else '#ffd457'
                if E2(X,Y,0,-6,2.6,1.4)<1: return '#f090a0'
                if E2(ax,Y,6,-10,8.5,5.6)<1: return muz
                if ax>25 and (abs(Y+5-(ax-25)*.12)<.6 or abs(Y+9+(ax-25)*.12)<.6): return '#c8c0d8'
            if E2(ax,Y,25,-7,5,2.4)<1: return '#f4a4a4' if kind=='bear' else '#f29cb0'
            return rim if E2(X,Y,0,-3,40,18)>.88 else fur
        x=abs(X)
        if kind=='bear': return None if E2(x,Y,27,12,12,8)>=1 else ear if E2(x,Y,27,12,7,4.4)<1 else rim if E2(x,Y,27,12,12,8)>.72 else fur
        if 12<x<36 and 6<Y<22-abs(x-29)*(1.7 if x>29 else .85): return ear if 18<x<33 and Y<18-abs(x-28)*(1.8 if x>28 else .9) else fur
        return None
    return f
def eggrug(X,Y):
    r=((X/42)**2+(Y/20)**2)**.5; t=math.atan2(Y*2,X); e=1+.09*math.sin(3*t+.6)+.05*math.sin(5*t+2)
    if r>=e: return None
    y=E2(X,Y,3,1,18,9); return '#fff3b0' if E2(X,Y,-3,5,5,1.8)<1 else '#ffc83c' if y<.8 else '#f0a830' if y<1 else '#f0e2cc' if r>e-.07 else '#fffdf6'
def berryrug(X,Y):
    lf=abs(X)<20 and Y>13-abs((X+100)%10-5)*1.1 and Y<21-abs(X)*.22
    if lf or abs(X)<2.5 and 18<Y<24: return '#7cc06c' if (int(X)+40)%5 else '#5c9e54'
    k=17-abs(X)**2.2/420; 
    if not(-22+abs(X)**1.75/14.5<Y<k and abs(X)<34): return None
    q=int(Y+42)//7; x,y=(X+80+q%2*8)%16,(Y+42)%7; return '#ffe28a' if abs(x-8)<1.2 and 2<y<4.6 and abs(X)<27 else '#f0626c' if -19+abs(X)**1.75/14.5<Y<k-1.6 and abs(X)<31 else '#d2444f'
def cloudrug(X,Y):
    bs=((-22,-3,18,10),(-7,5,17,12),(12,3,17,12),(27,-4,15,9),(2,-7,34,9)); d=min(E2(X,Y,*b) for b in bs)
    if d>=1: return None
    if (E2(abs(X-1),Y,9,-2,2,1.8)<1): return '#5a6a8c'
    if E2(abs(X-1),Y,16,-6,4,1.8)<1: return '#ffb8c4'
    if abs(X-1)<4 and abs(Y+5.5-abs(abs(X-1)-2)*.6)<.7: return '#5a6a8c'
    return '#c8e4f6' if d>.84 else '#ffffff'
def daisyrug(X,Y):
    r=((X/43)**2+(Y/21.5)**2)**.5; t=math.atan2(Y*2,X); e=.74+.26*abs(math.cos(4*t))**.6
    if r<.3: return '#ffd457' if r<.25 and (int(X)*3+int(Y)*5)%7 else '#f0b030'
    return None if r>=e else '#f2dcc8' if r>e-.06 or abs(math.sin(4*t))>.97 and r>.36 else '#fffaf0'
RABBIT=["..ww...ww..","..wpw.wpw..","..wpw.wpw..","..wpw.wpw..",".wwwwwwwww.",".wwwwwwwww.",".wkwwwwwkw.","wrwwwpwwwrw",".wwwwwwwww.","..bbbbbbb..",".wbbwwwbbw.","..bwwwwwb..","..wwwwwww..",".wwww.wwww."]
PENG=["...nnnnn...","..nnnnnnn..",".nnnnnnnnn.",".nwwnnnwwn.",".nwkwwwkwn.",".nrwoyowrn.",".nwwwowwwn.",".bbbbbbbbb.","nnwwwwwbbnn","nnwwwwwbwnn",".nwwwwwwwn.",".nnwwwwwnn.","..ooo.ooo.."]
OCTO=["....ppppp....","..ppppppppp..",".ppqpppppppp.",".pqppppppppp.",".ppppppppppp.",".ppkpppppkpp.",".prpppkpppRp.",".pppppppppp..","..ppppppppp..",".pp.pp.pp.pp.","pp..pp.pp..pp","p..pp...pp..p"]
SNOW=["...ddddd...","..dawaaad..",".daaawaaad.","daawaggawad","daaagggggad","dwaaggwggad","daaaaguaawd",".dwwwwwwwd.","..ddddddd..",".rrrrrrrrr.",".ryrryrryr.","rrrrrrrrrrr"]
LUCK=[".w.......w...",".ww.....ww.ww",".wpwwwwwpw.ww",".wwwwwwwww.ww",".wkwwwwwkw.ww",".wwkwpwkww.ww",".rwwwwwwwrww.",".rrrryrrrrww.",".wwwyyywwww..",".wwYyyyYwww..",".wwYykyYwww..",".wwwYYYwwww..","wwwwwwwwwww.."]
GHOST=["....wwwww....","..wwwwwwwww..",".wwwwwwwwwww.",".wwwwwwwwwww.",".wwkwwwwwkww.",".wwkwwwwwkww.",".wrrwkwkwrrw.","wwwwwwkwwwwww","wwwwwwwwwwwww",".wwwwwwwwwww.",".wwwwwwwwwww.",".vwwvwwwvwwv.","..vv..v..vv.."]
# (자리, 열쇠, 이름, 값, 그림들, 그림자)
ITEMS=[
 ('wall','cream','크림 벽지',0,walls(dots('#f3dfb4','#e4c48c',14),dots('#fbeac6','#ecd0a0',14),('#efe0c4','#fff4dc','#cfa87c'),'#cda878')),
 ('wall','pink','분홍 줄무늬',60,walls(stripes('#f9ccd6','#f6bfcc'),stripes('#ffdfe5','#fcd2db'),('#fbe6ea','#fffafa','#eaa4b4'),'#e8b0be')),
 ('wall','mint','민트 물방울',60,walls(dots('#c4e6d4','#e8f8ee',10),dots('#d6f0e0','#f4fdf6',10),('#e2f2e8','#fbfffa','#9ccbb0'),'#a6d2ba')),
 ('wall','brick','빨간 벽돌',90,walls(bricks('#c4705c','#dca48c'),bricks('#d88470','#ecbca4'),('#e8d4c0','#fff0dc','#a4584a'),'#a85c4c')),
 ('wall','sky','구름 하늘',100,walls(clouds('#a4d4ee','#e4f4fc'),clouds('#b8e0f6','#ffffff'),('#e6f2fa','#ffffff','#8cbcd8'),'#8cc0de')),
 ('wall','star','별밤',120,walls(stars('#454a86'),stars('#565c9e'),('#8c7cc4','#b0a0e4','#6a5aa4'),'#6c70b0')),
 ('wall','marble','하얀 대리석 벽',130,walls(marble('#e6e2e4','#dcd8dc','#b4aeb8','#d0cad2','#d8b878',34),marble('#f8f5f4','#efebec','#c4bec8','#e0dbe0','#e6c88a',34),('#d8b06c','#f0cc88','#b08a4c'),'#c8a868')),
 ('wall','ging','레몬 체크',70,walls(gingham('#fbf0cc','#f6e09a','#eecb6c'),gingham('#fff8e0','#fdeab0','#f7d983'),('#f4ead4','#fffaf0','#d8b45c'),'#dcbc68')),
 ('wall','berry','딸기밭 벽지',90,walls(motif('#f6e2d8',[SBERRY,SFLOW],{'r':'#e0646c','g':'#6fa860','w':'#fffaf4','y':'#f4c04c'},16,14),motif('#fff0e8',[SBERRY,SFLOW],{'r':'#f0727a','g':'#7cb86c','w':'#ffffff','y':'#ffcf5c'},16,14),('#f4e4da','#ffffff','#e0a4a0'),'#e4b8ac')),
 ('wall','paw','발바닥 벽지',90,walls(motif('#cfc0ea',[PAWS],{'p':'#e6dcf8'},18,13),motif('#dccff4',[PAWS],{'p':'#f4eefe'},18,13),('#e8e0f6','#fffaff','#a894d0'),'#b4a0d8')),
 ('wall','garden','꽃밭 산장',120,walls(wains(motif('#b8cfa4',[TULW,DAIW],{'r':'#e88890','g':'#6c9460','w':'#fdf8ec','y':'#f0bc48'},14,14),'#c08e60','#d4a474','#946640'),wains(motif('#cadeb6',[TULW,DAIW],{'r':'#f49aa0','g':'#7ca86e','w':'#ffffff','y':'#ffcc58'},14,14),'#d8a674','#ecc090','#aa7a4e'),('#a87850','#c08e60','#7c5434'),'#98b084')),
 ('wall','candy','솜사탕 무지개',110,walls(bands(['#f2bccb','#f4d0b4','#f2e6b4','#bce0c4','#b4d2ec','#cfc0e8']),bands(['#ffccd8','#ffdec4','#fdf3c4','#ccefd4','#c4e2fa','#dfd0f6']),('#f6ecf0','#ffffff','#d4b4cc'),'#d8bcd0')),
 ('floor','wood','나무 마루',0,ground(planks('#e0ab70','#ecbc82','#c48a56'))),
 ('floor','white','하얀 마루',60,ground(planks('#efe4d6','#fbf4ea','#d2c2b0'))),
 ('floor','dark','진한 마루',60,ground(planks('#93664c','#a67658','#74492f'))),
 ('floor','berry','딸기우유 타일',80,ground(check('#fff6f0','#fbd0d4'))),
 ('floor','mint','민트 타일',80,ground(check('#f8fff8','#b8e4cc'))),
 ('floor','grass','풀밭',120,ground(grass)),
 ('floor','marble','하얀 대리석',130,ground(marble('#f6f3f2','#ebe7e9','#b8b2be','#dcd6dc','#cfc8ce',26,'#ffffff'))),
 ('floor','rose','분홍 대리석',130,ground(marble('#fbdcdc','#f6cccf','#fffafa','#fbeae8','#e4a8ac',26,'#fff0ee'))),
 ('floor','onyx','검은 대리석',150,ground(marble('#4a4658','#54506a','#e4bc6c','#7a7088','#2f2b3c',26,'#5e5a70'))),
 ('floor','herring','헤링본 마루',90,ground(herring(['#dba66c','#e4b47c','#d09a60','#eabf8a'],'#b07c4a'))),
 ('floor','heart','하트 타일',100,ground(hearttile('#fff8f0','#fde4e2','#f4909c','#f0ccc8'))),
 ('floor','plush','폭신한 카펫',110,ground(plush('#f4d6b8','#fbe6d0','#e8c4a2','#dcb490'))),
 ('win','white','언덕 창문',0,window('L',20,20,'#fff6e4','#ecd8bc')),
 ('win','pink','분홍 커튼',50,window('L',20,20,'#ffb4c6','#f08fa8')),
 ('win','sea','바다 창문',80,window('L',20,20,'#a8dcec','#7cbcd8','sea')),
 ('win','sunset','노을 창문',80,window('L',20,20,'#ffd08a','#eeac62','sunset')),
 ('win','snow','눈 오는 창문',80,window('L',20,20,'#e8746c','#c4504e','snow')),
 ('win','night','달밤 창문',90,window('L',20,20,'#9c88dc','#7c68bc','night')),
 ('pic','cat','고양이 그림',40,frame('L',64,35,16,16,TUX,{'k':'#454050','y':'#ffd457','w':'#fff9ec'})),
 ('pic','bear','곰돌이 그림',50,frame('L',63,34,18,18,BEARF,{'u':'#d9a066','k':OL,'c':'#fbe4c0','n':'#6b4226'},'#d8f0f4','#f5c04e')),
 ('pic','neon','네온 고양이',90,frame('L',62,34,20,20,NEON,{'m':'#ff8cd0','o':'#7fe8f0'},'#332c5c','#5c4c9c')),
 ('pic','flower','꽃다발 그림',30,scene(62,33,18,17,bouquet,'#fffaf4')),
 ('pic','cream','크림이 사진',60,photo('acc_fur_cream.png','#bfe0c8','#f5c04e')),
 ('pic','mack','고등어 사진',60,photo('acc_fur_mack.png','#bcd8f0','#fffaf4')),
 ('pic','ochre','황토 고등어 사진',60,photo('acc_fur_ochre.png','#fbd8c0','#d8604e')),
 ('pic','calico','삼색이 사진',60,photo('acc_fur_calico.png','#c8dcf4','#8cc07c')),
 ('pic','sea','돛단배 그림',50,scene(62,34,18,16,sea,'#fffaf4')),
 ('pic','fish','생선 그림',40,scene(61,34,20,16,fish,'#7fb0d8')),
 ('pic','mount','노을 산 그림',70,scene(61,34,20,16,mount,'#8a5430')),
 ('pic','cal','벽걸이 달력',30,scene(63,33,17,15,calendar,'#ffffff')),
 ('deco','heart','하트 액자',40,frame('R',58,40,17,15,HEART,{'r':'#f07898'},'#fff4f4','#ffffff')),
 ('deco','garland','색색 깃발',50,garland('R',42,56,['#ffd86a','#ff8fae','#8fd0f0'])),
 ('deco','shelf','벽 선반',70,shelf('R',50,43,'#e8b878',[(4,9,'#e8785a'),(3,11,'#7fb0d8'),(5,8,'#ffd86a'),(4,10,'#8cc07c')])),
 ('deco','clock','동그란 시계',40,paint(56,40,17,17,clock)),
 ('deco','bone','생선뼈 장식',30,rows(53,43,BONE,XP)),
 ('deco','moon','달과 별',50,lambda l:l.art(MOONA,64,2,50,{**XP,'Y':'#f0b030','s':'#ffe27a','p':'#f4a090'})),
 ('deco','guitar','벽걸이 기타',90,rows(60,35,GUITAR,XP)),
 ('deco','cork','메모 게시판',60,paint(52,40,28,18,cork)),
 ('deco','mirror','금테 거울',70,paint(57,38,15,20,mirror)),
 ('deco','beads','구슬 발',60,paint(51,38,29,22,beads)),
 ('deco','hang','행잉 화분',60,lambda l:l.art(HANG,66,2,40,XP)),
 ('deco','lights','별 전구',80,lights),
 ('deco','rainbow','무지개 장식',90,paint(51,41,28,17,rainbow)),
 ('deco','wreath','빨간 리본 리스',80,paint(56,40,18,18,wreath)),
 ('deco','cuckoo','뻐꾸기 시계',120,lambda l:l.art(CUCKOO,66,2,37,XP)),
 ('deco','neon','커피 네온',999,neon(CUPN,{'p':'#ff9cc0','y':'#ffe07a','w':'#ffb070','c':'#7fe0e8'})),
 ('deco','noren','온천 포렴',999,rows(51,39,NOREN,{'T':'#8a5430','b':'#5c88c8','B':'#44689c','w':'#fffaf0'})),
 ('deco','pixel','게임 네온',999,neon(INVAD,{'g':'#8cf0a8','r':'#ff7f9c'})),
 ('rug','green','풀색 러그',40,rug(40,44,46,44,'#7fa86c','#f6ecd0','#a9c592')),
 ('rug','pink','분홍 러그',50,rug(40,44,46,44,'#ef8fa8','#fff6f6','#fbc4d0',polka('#fff0f3'))),
 ('rug','sky','하늘 러그',50,rug(40,44,46,44,'#6fa8d0','#f4fbff','#b4dcf0',polka('#ffffff'))),
 ('rug','star','별밤 러그',60,rug(40,44,46,44,'#3a3270','#b8a8ec','#6458ac',lambda u,v:'#ffe9a0' if int(u)%12<2 and (int(v)+int(u)//12%2*6)%12<2 else None)),
 ('rug','heart','하트 러그',70,shaped(heartrug)),
 ('rug','paw','발바닥 러그',90,shaped(pawrug)),
 ('rug','bear','곰돌이 러그',90,shaped(beastrug('bear'))),
 ('rug','cat','고양이 러그',90,shaped(beastrug('cat'))),
 ('rug','egg','달걀 러그',80,shaped(eggrug)),
 ('rug','berry','딸기 러그',80,shaped(berryrug)),
 ('rug','cloud','구름 러그',80,shaped(cloudrug)),
 ('rug','daisy','데이지 러그',70,shaped(daisyrug)),
 ('bed','wood','나무 침대',0,bed(8,1,'#c98650','#fff0d2','#b5cf94','#7da868','#7fae62'),(8,8,38,50)),
 ('bed','berry','공주 침대',160,bed(8,1,'#fff4f4','#fff8f8','#fcc4d0','#f28fa8','#f07898'),(8,8,38,50)),
 ('bed','sky','하늘 침대',160,bed(8,1,'#e8d8c0','#f4fbff','#a8d4f0','#6fb0dc','#ffe08a'),(8,8,38,50)),
 ('bed','star','우주 침대',200,bed(8,1,'#6c60ac','#4a5298','#4a5298','#5a64b0','#ffd86a'),(8,8,38,50)),
 ('bed','quilt','포근한 이부자리',60,bed(8,1,'#e8d8c0','#fff','#fff','#fff','#f29cb2',dotted('#a8c8ec','#ffffff'),None,True),(8,8,38,50)),
 ('bed','straw','딸기 침대',140,bed(8,1,'#e8707c','','','','#8cc07c',berries),(8,8,38,50)),
 ('bed','cat','고양이 침대',180,bed(8,1,'#5a5468','','','','#ffd457',fishes('#8c84a4','#e4dcf0'),catears('#5a5468','#eba49c')),(8,8,38,50)),
 ('bed','bear','곰돌이 침대',180,bed(8,1,'#c98f5c','','','','#e0665c',plaid('#f6e0bc','#ecc890','#dcac70'),bearears('#c98f5c','#f2d0a0')),(8,8,38,50)),
 ('bed','cloud','구름 침대',190,bed(8,1,'#e8f2fa','','','','#ffe08a',dotted('#9cd0f0','#ffffff',8),cloudy('#ffffff')),(8,8,38,50)),
 ('bed','heart','하트 침대',220,bed(8,1,'#f07898','','','','#ffffff',dotted('#ffd4de','#f07898',8),heartop('#f07898')),(8,8,38,50)),
 ('bed','sea','조개 침대',200,bed(8,1,'#5c9cc8','','','','#ffd8cc',lambda u,v:'#ffffff' if (int(v)+int(u)//5%2)%8==0 else '#74bcdc' if (int(v)+int(u)//5%2)%8==1 else '#8cd0e8',shellhead),(8,8,38,50)),
 ('bed','rainbow','무지개 침대',240,bed(8,1,'#fff0e4','','','','#ffb8c8',lambda u,v:['#f8b0b8','#fcd0a8','#fdeeb0','#bfe4b8','#b4d4f4','#d4c0f0'][int(v)//5%6],bowhead),(8,8,38,50)),
 ('side','fridge','민트 냉장고',110,fridge(56,1,'#a4dcc4'),(56,5,24,16)),
 ('side','book','책장',120,shelfcase(48,1,'#e0a870',34),(48,4,38,12)),
 ('side','tv','레트로 티비',130,tv(52,2,'#f08058'),(52,5,30,14)),
 ('side','tower','캣타워',150,tower(56,3,'#f48fa8','#9cd0a8'),(56,6,28,20)),
 ('side','wash','드럼 세탁기',120,washer(56,1),(56,5,24,16)),
 ('side','robe','나무 옷장',140,wardrobe(50,1,'#d9a066'),(50,4,34,13)),
 ('side','vend','음료 자판기',150,vend(56,1),(56,5,24,16)),
 ('side','aqua','큰 수족관',190,aqua(50,1),(50,4,36,15)),
 ('side','fire','벽난로',200,fireplace(50,1),(50,4,36,12)),
 ('desk','wood','책상과 의자',90,[desk(1,50,WOOD),laptop(4,60,lambda u,v:'#ffffff' if 5<v<8 and 3<u<9 else '#bfe8e4'),chair(24,62,'#6f9a5c')],(4,56,20,30)),
 ('desk','sofa','분홍 소파',140,[sofa(1,51,'#f48fa8','#fff0f0'),spr(CUSH,14,68,14)],(4,54,22,36)),
 ('desk','mint','민트 소파',140,[sofa(1,51,'#7cc4a4','#fff6dc'),spr(CUSH,14,68,14)],(4,54,22,36)),
 ('desk','game','게임 책상',180,[desk(1,50,'#5c5688'),laptop(3,58,MOON),chair(24,62,'#e0606a')],(4,56,20,30)),
 ('desk','tea','티타임 테이블',120,tea(1,50),(6,54,20,36)),
 ('desk','kota','귤 코타츠',150,kotatsu(1,51),(4,54,30,38)),
 ('desk','piano','피아노',230,piano(1,50),(4,55,26,34)),
 ('desk','vanity','공주 화장대',160,vanity(1,50),(4,56,20,30)),
 ('desk','bear','곰돌이 소파',210,[sofa(1,51,'#f7a4b8','#fff4f4','#ffe0e6'),spr(CUSH,14,68,14)],(4,54,22,36)),
 ('toy','yarn','노란 털실',20,spr(YARN,80,30),(76,28,7,6)),
 ('toy','plant','초록 화분',30,spr(PLANT,82,30),(77,28,9,6)),
 ('toy','lamp','스탠드 조명',40,spr(LAMP,82,30),(77,28,9,6)),
 ('toy','gift','선물 상자',50,spr(GIFT,80,30),(76,28,8,6)),
 ('toy','duck','노란 오리',30,sprx(DUCK,80,30),(76,28,8,6)),
 ('toy','cactus','꽃 선인장',40,sprx(CACT,82,30),(77,28,9,6)),
 ('toy','books','책 더미',40,sprx(BOOKS,81,31),(76,28,9,7)),
 ('toy','heart','하트 쿠션',50,sprx(CUSHH,80,31),(76,29,8,6)),
 ('toy','bowl','금붕어 어항',80,sprx(BOWL,81,31),(76,28,9,7)),
 ('toy','robot','장난감 로봇',60,sprx(ROBOT,81,31),(76,28,9,7)),
 ('toy','mush','버섯 조명',60,sprx(MUSH,81,31),(76,28,9,7)),
 ('toy','bear','곰 인형',70,spr(BEAR,80,32),(76,30,9,6)),
 ('toy','rabbit','토끼 인형',60,lambda l:l.art(RABBIT,81,31,0,{**XT,'w':'#fffaf4','p':'#f8b0bc','k':'#4b3440','r':'#ffc4c8','b':'#8cb8e4'}),(76,28,9,7)),
 ('toy','peng','펭귄 인형',60,lambda l:l.art(PENG,81,31,0,{**XT,'n':'#4c5a84','w':'#fffcf6','k':'#33283c','r':'#ffb4bc','o':'#f49c44','y':'#ffc85c','b':'#e8646c'}),(76,28,9,7)),
 ('toy','octo','문어 인형',70,lambda l:l.art(OCTO,81,31,0,{**XT,'p':'#f28a94','q':'#ffc4c4','k':'#4b3040','r':'#e4646e','R':'#e4646e'}),(76,28,9,7)),
 ('toy','snow','스노우볼',90,lambda l:l.art(SNOW,81,31,0,{**XT,'d':'#e4f2fa','a':'#a4d4f0','w':'#ffffff','g':'#5ca870','u':'#8a5a3c','r':'#c85860','y':'#ffd464'}),(76,28,9,7)),
 ('toy','luck','복고양이',110,lambda l:l.art(LUCK,81,31,0,{**XT,'w':'#fffaf0','p':'#f8a8b0','k':'#4b3440','r':'#e4545c','y':'#ffd04c','Y':'#e0a030'}),(76,28,9,7)),
 ('toy','ghost','꼬마 유령 조명',80,lambda l:l.art(GHOST,81,31,0,{**XT,'w':'#fffdf4','v':'#d8d4f0','k':'#4a4060','r':'#ffb8c4'}),(76,28,9,7)),
 ('toy','star','반짝 별 조명',999,sprx(STARL,81,31),(76,28,9,7)),
 ('toy','gacha','캡슐 뽑기',999,lambda l:l.art(GACHA,81,31,0,{**XT,'q':'#a83c4c'}),(76,28,9,7)),
 ('toy','cake','3단 케이크',999,sprx(CAKE3,81,31),(76,28,9,7)),
 ('toy','tulip','튤립 양동이',999,lambda l:l.art(TULIPB,81,31,0,{**XT,'r':'#f4707c','R':'#c84458','w':'#fff6f0','y':'#ffd95c','U':'#e0a030','p':'#f8a8c8','P':'#dc6c98','g':'#5c9a54','W':'#eef4f6','x':'#b4c4d0','X':'#8498a8'}),(76,28,9,7)),
 ('toy','minwash','꼬마 세탁기',999,lambda l:l.art(MINIW,81,31,0,{**XT,'t':'#4cb4a8','T':'#34887f','w':'#fbfdff','W':'#c4d0d8','y':'#ffc85c','k':'#4b4660','x':'#9cdcf0','r':'#f494b0'}),(76,28,9,7)),
 ('toy','globe','지구본',90,lambda l:l.art(GLOBE,81,31,0,{**XT,'a':'#6cbce4','g':'#8cc868','n':'#c98a50','o':'#a86c3c'}),(76,28,9,7)),
 ('toy','pencup','색연필 컵',999,lambda l:l.art(CUPP,81,31,0,{**XT,'y':'#f0b840','r':'#e8605c','b':'#5cb0d8','g':'#8cc868','o':'#b498e4','P':'#f8a8bc','p':'#cc7890','w':'#fffaf0'}),(76,28,9,7)),
 ('toy','puppy','강아지 인형',999,lambda l:l.art(PUPPY,81,31,0,{**XT,'t':'#b87848','u':'#f0c890','w':'#fffaf0','k':'#4b3440','r':'#e8605c','y':'#ffd050'}),(76,28,9,7)),
 ('toy','trophy','황금 밀대 트로피',999,lambda l:l.art(TROPHY,81,31,0,{**XT,'y':'#ffd84c','Y':'#d89a30','w':'#fffbe0','z':'#e8b840','n':'#8a5a44','N':'#6a4232'}),(76,28,9,7)),
]
# 판을 닦을수록 조금씩 들어오는 물건(20의 배수는 장소 완주 선물과 겹치니 피한다)
# 별 40개 선물: 값은 쓰지 않는다
STAR={'toy_star':0,'toy_gacha':1,'deco_neon':2,'toy_cake':3,'deco_noren':4,'deco_pixel':5,'toy_tulip':6,'toy_minwash':7,'toy_pencup':8,'toy_puppy':9,'toy_trophy':99}
NEED={'rug_heart':17,'deco_guitar':26,'side_vend':30,'desk_kota':38,'toy_mush':41,'bed_sea':50,'side_aqua':61,'desk_piano':74,'rug_paw':86,'bed_rainbow':98,'bed_straw':8,'side_wash':14,'bed_cat':19,'desk_tea':23,'side_robe':29,'bed_bear':35,'desk_vanity':39,'bed_cloud':46,'desk_bear':57,'side_fire':69,'bed_heart':81,'pic_sea':5,'toy_cactus':7,'deco_cork':11,'pic_fish':13,'toy_heart':16,'deco_mirror':21,'deco_beads':24,'toy_bowl':27,'pic_mount':33,'deco_hang':36,'deco_lights':44,'deco_rainbow':53,'deco_wreath':64,'deco_cuckoo':75,'rug_pink':3,'toy_gift':6,'wall_mint':9,'deco_shelf':12,'win_sea':15,'floor_berry':18,'bed_berry':22,'side_tv':25,'pic_bear':28,'wall_brick':31,'win_sunset':34,'floor_mint':37,'desk_mint':42,'side_tower':45,'toy_bear':48,'wall_sky':51,'win_snow':55,'bed_sky':58,'rug_sky':63,'floor_grass':67,'desk_game':72,'win_night':77,'rug_star':83,'pic_neon':88,'wall_star':94,'bed_star':103,'rug_egg':43,'toy_peng':47,'wall_ging':52,'rug_cloud':59,'toy_octo':66,'wall_paw':73,'floor_heart':79,'toy_snow':85,'wall_candy':92,'rug_bear':97,'floor_rose':106,'toy_ghost':113,'wall_garden':126,'floor_onyx':134,'toy_luck':147}
def build():
    done=[]; W2=512
    for at,k,name,price,fn,*sh in ITEMS:
        im=Image.new('RGBA',(W,H))
        if sh: l=L(); shadow(*sh[0])(l); im=l.im
        for f in (fn if isinstance(fn,list) else [fn]): l=L(); f(l); im.alpha_composite(l.done(at not in ('wall','floor')))
        b=im.getbbox(); done.append((at,k,name,price,b,im.crop(b)))
    pos={}; x=y=h=0
    for i in sorted(range(len(done)),key=lambda i:-done[i][5].height):       # 키 큰 것부터 줄 세워 한 장에
        q=done[i][5]
        if x+q.width>W2: x=0; y+=h; h=0
        pos[i]=(x,y); x+=q.width; h=max(h,q.height)
    o=Image.new('RGBA',(W2,y+h))
    for i,p in pos.items(): o.paste(done[i][5],p)
    o.save(OUT+'/assets/room.png',optimize=True)
    rows=[f"  {{ k: 'r_{at}_{k}', at: '{at}', name: '{name}', price: {price},{f' need: {NEED[at+chr(95)+k]},' if at+chr(95)+k in NEED else ''}{f' star: {STAR[at+chr(95)+k]},' if at+chr(95)+k in STAR else ''} r: [{pos[i][0]}, {pos[i][1]}, {im.width}, {im.height}, {b[0]}, {b[1]}] }}," for i,(at,k,name,price,b,im) in enumerate(done)]
    open(OUT+'/room.js','w').write("// 내 방 꾸미기 물건 — tools/gen_pixel_room.py 가 만든다(직접 고치지 않는다). need: 이만큼 판을 닦아야 살 수 있다. r: room.png 안의 자리 x, y, 너비, 높이와 방에 놓이는 x, y\nexport const RW = 180, RH = 146;\nexport const ROOM = [\n"+"\n".join(rows)+"\n];\n")
if __name__=='__main__': build()
