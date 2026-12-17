#!/usr/bin/env python3
"""Night Shift Operator - retro-futuristic mission patch.
Stdlib only. Draws at 2x, box-downsamples to 1024x1024, writes PNG to /output/entry.png
(or ./output/entry.png fallback / argv[1])."""
import math, os, struct, sys, zlib

S = 2
W = H = 1024 * S
fb = bytearray(W * H * 3)

NAVY=(7,20,38); NAVY2=(11,34,58); TEAL=(13,148,151); TEAL_D=(8,94,110)
CREAM=(255,240,205); PAPER=(255,248,225); ORANGE=(255,122,26); ORANGE_D=(214,72,16)
YELLOW=(255,196,54); RED=(232,64,48); INK=(6,18,32); SKY=(94,210,205)

def C(c): return bytes(c)
def span(y,x0,x1,c):
    y=int(round(y)); x0=int(round(x0)); x1=int(round(x1))
    if y<0 or y>=H: return
    x0=max(0,x0); x1=min(W-1,x1)
    if x1<x0: return
    i=(y*W+x0)*3; n=x1-x0+1
    fb[i:i+n*3]=C(c)*n
def rect(x,y,w,h,c):
    for yy in range(int(y),int(y+h)): span(yy,x,x+w-1,c)
def circle(cx,cy,r,c):
    for yy in range(int(cy-r),int(cy+r)+1):
        dy=yy-cy; dx=math.sqrt(max(0,r*r-dy*dy)); span(yy,cx-dx,cx+dx,c)
def ring(cx,cy,r0,r1,c):
    for yy in range(int(cy-r1),int(cy+r1)+1):
        dy=yy-cy
        if abs(dy)>r1: continue
        dx1=math.sqrt(max(0,r1*r1-dy*dy))
        if abs(dy)<r0:
            dx0=math.sqrt(max(0,r0*r0-dy*dy))
            span(yy,cx-dx1,cx-dx0,c); span(yy,cx+dx0,cx+dx1,c)
        else: span(yy,cx-dx1,cx+dx1,c)
def poly(pts,c):
    ys=[p[1] for p in pts]; y0,y1=int(min(ys)),int(max(ys))
    n=len(pts)
    for yy in range(y0,y1+1):
        xs=[]
        for i in range(n):
            x1,y1_=pts[i]; x2,y2=pts[(i+1)%n]
            if (y1_<=yy<y2) or (y2<=yy<y1_):
                xs.append(x1+(yy-y1_)*(x2-x1)/(y2-y1_))
        xs.sort()
        for i in range(0,len(xs)-1,2): span(yy,xs[i],xs[i+1],c)
def line(x1,y1,x2,y2,w,c):
    dx,dy=x2-x1,y2-y1; L=math.hypot(dx,dy) or 1; nx,ny=-dy/L*w/2,dx/L*w/2
    poly([(x1+nx,y1+ny),(x2+nx,y2+ny),(x2-nx,y2-ny),(x1-nx,y1-ny)],c)
    circle(x1,y1,w/2,c); circle(x2,y2,w/2,c)
def rrect(x,y,w,h,r,c):
    rect(x+r,y,w-2*r,h,c); rect(x,y+r,w,h-2*r,c)
    for cx,cy in [(x+r,y+r),(x+w-r,y+r),(x+r,y+h-r),(x+w-r,y+h-r)]: circle(cx,cy,r,c)
def arc_pts(cx,cy,rx,ry,a0,a1,n=40,rot=0):
    pts=[]
    for i in range(n+1):
        a=a0+(a1-a0)*i/n; x,y=rx*math.cos(a),ry*math.sin(a)
        pts.append((cx+x*math.cos(rot)-y*math.sin(rot), cy+x*math.sin(rot)+y*math.cos(rot)))
    return pts
def thick_path(pts,w,c):
    for a,b in zip(pts,pts[1:]): line(a[0],a[1],b[0],b[1],w,c)

# ---------- stroke font (unit box, y down) ----------
def arc_g(cx,cy,rx,ry,a0,a1,n=10):
    return [(cx+rx*math.cos(a0+(a1-a0)*i/n), cy+ry*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
G={}
G['A']=[[(0,1),(.5,0),(1,1)],[(.2,.68),(.8,.68)]]
G['B']=[[(.05,0),(.05,1)],[(.05,0),(.58,0),(.85,.16),(.85,.34),(.58,.5),(.05,.5)],[(.05,.5),(.62,.5),(.9,.66),(.9,.84),(.62,1),(.05,1)]]
G['C']=[arc_g(.55,.5,.48,.5,math.radians(-55),math.radians(235),14)]
G['D']=[[(.05,0),(.05,1)],[(.05,0),(.5,0),(.92,.28),(.92,.72),(.5,1),(.05,1)]]
G['E']=[[(.9,0),(.05,0),(.05,1),(.9,1)],[(.05,.5),(.72,.5)]]
G['F']=[[(.9,0),(.05,0),(.05,1)],[(.05,.48),(.7,.48)]]
G['G']=[arc_g(.55,.5,.48,.5,math.radians(-50),math.radians(300),16),[(.58,.58),(1,.58),(1,.86)]]
G['H']=[[(.05,0),(.05,1)],[(.95,0),(.95,1)],[(.05,.5),(.95,.5)]]
G['I']=[[(.5,0),(.5,1)],[(.15,0),(.85,0)],[(.15,1),(.85,1)]]
G['J']=[[(.85,0),(.85,.78),(.62,1),(.28,1),(.05,.82)]]
G['K']=[[(.05,0),(.05,1)],[(.9,0),(.08,.52)],[(.3,.38),(.92,1)]]
G['L']=[[(.05,0),(.05,1),(.9,1)]]
G['M']=[[(0,1),(0,0),(.5,.55),(1,0),(1,1)]]
G['N']=[[(.02,1),(.02,0),(.98,1),(.98,0)]]
G['O']=[arc_g(.5,.5,.48,.5,0,2*math.pi,20)]
G['P']=[[(.05,1),(.05,0),(.62,0),(.92,.2),(.92,.42),(.62,.58),(.05,.58)]]
G['Q']=[arc_g(.5,.48,.48,.48,0,2*math.pi,20),[(.62,.72),(1,1)]]
G['R']=[[(.05,1),(.05,0),(.62,0),(.92,.2),(.92,.42),(.62,.58),(.05,.58)],[(.5,.58),(.95,1)]]
G['S']=[[(.88,.16),(.62,0),(.3,0),(.08,.2),(.14,.42),(.5,.52),(.86,.6),(.92,.82),(.66,1),(.3,1),(.08,.86)]]
G['T']=[[(0,0),(1,0)],[(.5,0),(.5,1)]]
G['U']=[[(.05,0),(.05,.72),(.3,1),(.7,1),(.95,.72),(.95,0)]]
G['V']=[[(0,0),(.5,1),(1,0)]]
G['W']=[[(0,0),(.22,1),(.5,.32),(.78,1),(1,0)]]
G['X']=[[(0,0),(1,1)],[(1,0),(0,1)]]
G['Y']=[[(0,0),(.5,.48),(1,0)],[(.5,.48),(.5,1)]]
G['Z']=[[(.05,0),(.95,0),(.05,1),(.95,1)]]
G['0']=[arc_g(.5,.5,.42,.5,0,2*math.pi,20)]
G['1']=[[(.25,.22),(.55,0),(.55,1)],[(.25,1),(.85,1)]]
G['2']=[[(.12,.22),(.35,0),(.68,0),(.9,.22),(.88,.45),(.08,1),(.92,1)]]
G['3']=[[(.12,.14),(.45,0),(.75,.08),(.88,.3),(.62,.5),(.35,.5)],[(.62,.5),(.9,.66),(.86,.88),(.55,1),(.15,.9)]]
G['4']=[[(.68,1),(.68,0),(.05,.68),(.95,.68)]]
G['5']=[[(.88,0),(.12,0),(.1,.42),(.55,.38),(.88,.55),(.88,.82),(.6,1),(.14,.92)]]
G['6']=[[(.85,.14),(.5,0),(.16,.3),(.08,.72),(.32,1),(.68,1),(.92,.78),(.88,.55),(.55,.42),(.12,.58)]]
G['7']=[[(.05,0),(.95,0),(.42,1)]]
G['8']=[arc_g(.5,.26,.36,.26,0,2*math.pi,16),arc_g(.5,.74,.42,.26,0,2*math.pi,16)]
G['9']=[[(.15,.86),(.5,1),(.84,.7),(.92,.28),(.68,0),(.32,0),(.08,.22),(.12,.45),(.45,.58),(.88,.42)]]
G['.']=[[(.5,.92),(.52,.92)]]
G[':']=[[(.5,.28),(.52,.28)],[(.5,.78),(.52,.78)]]
G['-']=[[(.1,.52),(.9,.52)]]
G['/']=[[(.85,0),(.15,1)]]
G['*']=[[(.5,0),(.5,1)],[(.08,.25),(.92,.75)],[(.92,.25),(.08,.75)]]

def text_w(txt,h,sp=0.22):
    return sum((0.45 if ch==' ' else 0.78)*h for ch in txt)+sp*h*(len(txt)-1) if txt else 0
def draw_text(txt,cx,cy,h,c,thick=None,sp=0.22,rot=0):
    thick=thick or h*0.20
    total=text_w(txt,h,sp); x=cx-total/2
    for ch in txt:
        gw=(0.45 if ch==' ' else 0.78)*h
        if ch in G:
            for stroke in G[ch]:
                pts=[]
                for (gx,gy) in stroke:
                    px=x+gx*gw/0.78*0.78  # gw already scaled
                    px=x+gx*(h*0.78); py=cy-h/2+gy*h
                    if rot:
                        dx,dy=px-cx,py-cy
                        px,py=cx+dx*math.cos(rot)-dy*math.sin(rot),cy+dx*math.sin(rot)+dy*math.cos(rot)
                    pts.append((px,py))
                thick_path(pts,thick,c)
        x+=gw+sp*h
def arc_text(txt,cx,cy,r,h,c,a_center,flip=False,thick=None,spread=None):
    # letters along arc, upright tangent
    thick=thick or h*0.20
    step=spread or (h*1.02)/r
    start=a_center-step*(len(txt)-1)/2*( -1 if flip else 1)
    for i,ch in enumerate(txt):
        a=start+step*i*(-1 if flip else 1)
        lx,ly=cx+r*math.cos(a),cy+r*math.sin(a)
        rot=a+math.pi/2 if not flip else a-math.pi/2
        if ch==' ': continue
        if ch in G:
            for stroke in G[ch]:
                pts=[]
                for gx,gy in stroke:
                    px=(gx-0.5)*h*0.78; py=(gy-0.5)*h
                    pts.append((lx+px*math.cos(rot)-py*math.sin(rot), ly+px*math.sin(rot)+py*math.cos(rot)))
                thick_path(pts,thick,c)

def star4(cx,cy,r,c):
    poly([(cx,cy-r),(cx+r*0.22,cy-r*0.22),(cx+r,cy),(cx+r*0.22,cy+r*0.22),(cx,cy+r),(cx-r*0.22,cy+r*0.22),(cx-r,cy),(cx-r*0.22,cy-r*0.22)],c)
def crescent(cx,cy,r,c,rot=0):
    # proper crescent: outer circle minus offset inner circle, opening right
    pts=[]
    a0=math.radians(-58)
    for i in range(33):  # outer arc the long way through 180deg
        a=a0-(2*math.pi-2*abs(a0))*i/32
        pts.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    icx=cx+0.5*r; ir=0.85*r
    for i in range(1,32):  # inner arc back through 180deg
        a=math.radians(88)+(math.radians(272)-math.radians(88))*i/32
        pts.append((icx+ir*math.cos(a),cy+ir*math.sin(a)))
    poly(pts,c)

def draw():
    u=S  # unit scale: design in 1024 coords, multiply
    def X(v): return v*u
    # background
    rect(0,0,W,H,NAVY)
    # faint stars outside
    import random; random.seed(7)
    for _ in range(90):
        x,y=random.uniform(0,1024),random.uniform(0,1024)
        if math.hypot(x-512,y-512)>492:
            circle(X(x),X(y),X(random.uniform(1.5,3.5)),(90,140,160))
    cx=cy=512
    # patch body
    circle(X(cx),X(cy),X(486),CREAM)
    circle(X(cx),X(cy),X(472),ORANGE)
    circle(X(cx),X(cy),X(438),NAVY2)
    # stitched dashes on orange ring
    for i in range(72):
        a=2*math.pi*i/72
        if i%2==0:
            x1,y1=cx+454*math.cos(a),cy+454*math.sin(a)
            a2=a+0.045; x2,y2=cx+454*math.cos(a2),cy+454*math.sin(a2)
            line(X(x1),X(y1),X(x2),X(y2),X(7),CREAM)
    ring(X(cx),X(cy),X(424),X(434),TEAL)
    # inner field: navy with teal horizon glow bands (clipped manually by circle spans)
    # retro sun: striped disc behind robot
    sun_cx,sun_cy,sun_r=512,448,272
    bands=[(YELLOW,0),(255,170,40),(ORANGE,0),(255,92,36),(RED,0)]
    cols=[(255,214,64),(255,186,44),(255,150,32),ORANGE,(255,96,38),(240,76,48)]
    y=sun_cy-sun_r
    bi=0
    while y<sun_cy+sun_r:
        bh=34 if y<sun_cy else 30
        gap=3 if y<sun_cy else (6 if y<sun_cy+80 else 10)
        c=cols[min(bi,len(cols)-1)]
        for yy in range(int(y),int(min(y+bh-gap,sun_cy+sun_r))):
            dy=yy-sun_cy; dx=math.sqrt(max(0,sun_r**2-dy*dy))
            # clip to inner patch
            dy2=yy-cy; dx2=math.sqrt(max(0,424**2-dy2*dy2)) if abs(dy2)<424 else 0
            span(X(yy),X(max(sun_cx-dx,cx-dx2)),X(min(sun_cx+dx,cx+dx2)),c)
            span(X(yy)+1,X(max(sun_cx-dx,cx-dx2)),X(min(sun_cx+dx,cx+dx2)),c)
        y+=bh; bi+=1
    # stars in inner field
    stars=[(210,250,16),(300,180,11),(720,190,15),(815,300,12),(250,420,10),(790,470,10),(660,140,9),(360,140,9)]
    for x,y,r in stars: star4(X(x),X(y),X(r),CREAM)
    for x,y in [(180,340),(850,410),(620,210),(420,190),(760,560),(255,560)]:
        circle(X(x),X(y),X(5),CREAM)
    # orbit ring (behind robot, tilted ellipse)
    pts=arc_pts(X(512),X(470),X(372),X(118),math.pi*1.02,math.pi*1.98,60,rot=math.radians(-14))
    thick_path(pts,X(11),CREAM)
    pts2=arc_pts(X(512),X(470),X(372),X(118),math.pi*1.02,math.pi*1.98,60,rot=math.radians(-14))
    # satellite on orbit (upper right)
    sx,sy=838,352
    circle(X(sx),X(sy),X(20),TEAL); circle(X(sx),X(sy),X(20),TEAL)
    ring(X(sx),X(sy),X(14),X(20),CREAM); circle(X(sx),X(sy),X(6),YELLOW)

    # ---- ROBOT ----
    # arms (behind body): left down holding wrench-ish, right raised wave
    line(X(392),X(560),X(318),X(650),X(58),TEAL_D)
    line(X(318),X(650),X(292),X(706),X(52),TEAL_D)
    circle(X(290),X(712),X(34),CREAM)  # hand
    line(X(632),X(560),X(716),X(492),X(58),TEAL_D)
    line(X(716),X(492),X(742),X(398),X(52),TEAL_D)
    circle(X(746),X(382),X(36),CREAM)
    # fingers on raised hand
    for dx,dy in [(-24,-34),(0,-42),(24,-34)]:
        line(X(746),X(382),X(746+dx),X(382+dy),X(15),CREAM)
    # wrench in left hand
    # coffee mug (night-shift fuel) in left hand
    rrect(X(222),X(646),X(76),X(64),X(12),CREAM)
    rect(X(222),X(646),X(76),X(16),ORANGE)
    ring(X(306),X(678),X(14),X(24),CREAM)
    star4(X(260),X(684),X(13),ORANGE)
    thick_path(arc_pts(X(244),X(622),X(10),X(18),math.radians(90),math.radians(270),14),X(6),SKY)
    thick_path(arc_pts(X(276),X(622),X(10),X(18),math.radians(90),math.radians(270),14),X(6),SKY)
    # body: trapezoid suit
    poly([(X(398),X(520)),(X(626),X(520)),(X(664),X(762)),(X(360),X(762))],TEAL)
    poly([(X(398),X(520)),(X(626),X(520)),(X(640),X(600)),(X(384),X(600))],TEAL_D)
    # body outline accents
    line(X(398),X(520),X(360),X(762),X(10),INK)
    line(X(626),X(520),X(664),X(762),X(10),INK)
    # chest panel
    rrect(X(438),X(596),X(148),X(104),X(20),NAVY)
    ring(X(512),X(632),X(22),X(30),ORANGE)
    circle(X(512),X(632),X(12),YELLOW)
    # heartbeat / signal line
    thick_path([(X(452),X(678)),(X(482),X(678)),(X(494),X(662)),(X(508),X(690)),(X(520),X(678)),(X(572),X(678))],X(7),SKY)
    # chest buttons
    for bx,bc in [(462,RED),(512,YELLOW),(562,TEAL)]:
        pass
    # collar
    poly([(X(452),X(520)),(X(572),X(520)),(X(548),X(562)),(X(476),X(562))],ORANGE)
    star4(X(428),X(566),X(15),YELLOW); star4(X(596),X(566),X(15),YELLOW)
    # neck
    rect(X(482),X(492),X(60),X(36),INK)
    # ear discs / headphones
    circle(X(368),X(398),X(42),ORANGE); ring(X(368),X(398),X(24),X(34),CREAM); circle(X(368),X(398),X(11),NAVY)
    circle(X(656),X(398),X(42),ORANGE); ring(X(656),X(398),X(24),X(34),CREAM); circle(X(656),X(398),X(11),NAVY)
    # head dome
    rrect(X(372),X(250),X(280),X(268),X(102),INK)
    rrect(X(380),X(258),X(264),X(252),X(96),CREAM)
    # head top stripe
    # visor
    rrect(X(408),X(322),X(208),X(118),X(54),NAVY)
    # eyes: happy glowing arcs + pupils
    circle(X(472),X(382),X(17),SKY); circle(X(552),X(382),X(17),SKY)
    circle(X(477),X(376),X(6),PAPER); circle(X(557),X(376),X(6),PAPER)
    # smile
    thick_path(arc_pts(X(512),X(402),X(34),X(24),math.radians(25),math.radians(155),20),X(9),SKY)
    # cheeks
    circle(X(432),X(414),X(11),ORANGE); circle(X(592),X(414),X(11),ORANGE)
    # forehead lamp / star badge
    star4(X(512),X(292),X(20),ORANGE)
    # mouth grille below visor
    for i in range(3):
        line(X(478),X(468+i*14),X(546),X(468+i*14),X(7),TEAL_D)
    # antenna + crescent moon
    line(X(512),X(262),X(512),X(196),X(13),CREAM)
    circle(X(512),X(262),X(15),ORANGE)
    crescent(X(548),X(166),X(42),YELLOW)
    star4(X(632),X(138),X(14),CREAM)

    # orbit front segment (over body lower)
    pts=arc_pts(X(512),X(470),X(372),X(118),math.radians(8),math.radians(172),60,rot=math.radians(-14))
    thick_path(pts,X(11),CREAM)
    # small planet on front orbit left
    circle(X(196),X(552),X(17),ORANGE); ring(X(196),X(552),X(11),X(17),YELLOW)

    # ---- arc texts ----
    arc_text("AUTONOMOUS",X(512),X(512),X(390),X(42),CREAM,-math.pi/2-0.58,thick=X(9),spread=0.115)
    arc_text("AI",X(512),X(512),X(390),X(42),YELLOW,-math.pi/2+0.92,thick=X(9),spread=0.115)
    # side stars separating
    star4(X(128),X(512),X(17),YELLOW); star4(X(896),X(512),X(17),YELLOW)

    # ---- BANNER ----
    # ribbon tails
    poly([(X(132),X(734)),(X(228),X(734)),(X(228),X(838)),(X(132),X(838)),(X(170),X(786))],ORANGE_D)
    poly([(X(892),X(734)),(X(796),X(734)),(X(796),X(838)),(X(892),X(838)),(X(854),X(786))],ORANGE_D)
    # main banner
    rrect(X(188),X(706),X(648),X(152),X(22),INK)
    rrect(X(196),X(714),X(632),X(136),X(18),ORANGE)
    # banner inner border line
    # (draw thin cream frame via 4 lines)
    line(X(222),X(732),X(802),X(732),X(5),CREAM)
    draw_text("NIGHT SHIFT",X(512),X(758),X(62),NAVY,thick=X(14),sp=0.14)
    draw_text("OPERATOR",X(512),X(822),X(38),CREAM,thick=X(10),sp=0.48)
    # bottom arc small
    arc_text("EST. 03:00",X(512),X(512),X(396),X(34),YELLOW,math.pi/2,flip=True,thick=X(8),spread=0.095)
def downsample():
    out=bytearray(1024*1024*3)
    for y in range(1024):
        r0=(2*y)*W*3; r1=(2*y+1)*W*3; o=y*1024*3
        for x in range(1024):
            i0=r0+x*6; i1=r1+x*6; j=o+x*3
            out[j]=(fb[i0]+fb[i0+3]+fb[i1]+fb[i1+3])//4
            out[j+1]=(fb[i0+1]+fb[i0+4]+fb[i1+1]+fb[i1+4])//4
            out[j+2]=(fb[i0+2]+fb[i0+5]+fb[i1+2]+fb[i1+5])//4
    return out

def write_png(path,pix):
    raw=b''.join(b'\x00'+bytes(pix[y*1024*3:(y+1)*1024*3]) for y in range(1024))
    def chunk(t,d):
        c=struct.pack('>I',len(d))+t+d
        return c+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    png=b'\x89PNG\r\n\x1a\n'
    png+=chunk(b'IHDR',struct.pack('>IIBBBBB',1024,1024,8,2,0,0,0))
    png+=chunk(b'IDAT',zlib.compress(raw,9))
    png+=chunk(b'IEND',b'')
    os.makedirs(os.path.dirname(os.path.abspath(path)),exist_ok=True)
    with open(path,'wb') as f: f.write(png)
    return len(png)

def main():
    draw()
    pix=downsample()
    out=sys.argv[1] if len(sys.argv)>1 else '/output/entry.png'
    try:
        n=write_png(out,pix)
    except OSError:
        out=os.path.join(os.getcwd(),'output','entry.png')
        n=write_png(out,pix)
    print(f"wrote {out} {n} bytes 1024x1024")

if __name__=='__main__':
    main()
