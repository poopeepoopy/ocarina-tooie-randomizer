"""Banjo's banjo, which Tooie has no model of. Writes src-oot/soh/soh/banjo_model.inc:
python3 banjo_model.py <that file>"""
import math
import sys


def banjo():
    """our own banjo: origin mid pot, neck along +x, front +z; returns verts(with colour) and triangles"""
    V=[];T=[]
    def v(p,c):V.append((p,c));return len(V)-1
    def quad(a,b,c,d,col):
        i=[v(p,col) for p in(a,b,c,d)];T.append((i[0],i[1],i[2]));T.append((i[0],i[2],i[3]))
    n=14;R=13;D=3.2
    ci=lambda k,r,z:(r*math.cos(2*math.pi*k/n),r*math.sin(2*math.pi*k/n),z)
    for k in range(n):
        q=k+1;sh=.75+.25*math.sin(2*math.pi*(k+.5)/n)
        c=lambda *a:tuple(int(x*sh) for x in a)
        a=[v(ci(k,R-1.6,D),(245,236,210)),v(ci(q,R-1.6,D),(245,236,210)),v((0,0,D),(255,250,232))];T.append(tuple(a))
        quad(ci(k,R,D+.5),ci(q,R,D+.5),ci(q,R-1.6,D+.5),ci(k,R-1.6,D+.5),c(236,236,245))
        quad(ci(k,R,D+.5),ci(k,R,1),ci(q,R,1),ci(q,R,D+.5),c(190,190,205))
        quad(ci(k,R-.4,1),ci(k,R-1.5,-D),ci(q,R-1.5,-D),ci(q,R-.4,1),c(150,72,24))
        a=[v(ci(q,R-1.5,-D),(110,52,18)),v(ci(k,R-1.5,-D),(110,52,18)),v((0,0,-D),(130,62,22))];T.append(tuple(a))
    def box(x0,x1,h0,h1,z0,z1,top,side):
        a,b,c,d=(x0,-h0,z1),(x1,-h1,z1),(x1,h1,z1),(x0,h0,z1);e,f,g,h=(x0,-h0*.7,z0),(x1,-h1*.7,z0),(x1,h1*.7,z0),(x0,h0*.7,z0)
        quad(a,b,c,d,top);quad(e,h,g,f,side);quad(a,e,f,b,side);quad(d,c,g,h,tuple(min(255,int(x*1.25)) for x in side));quad(b,f,g,c,side);quad(a,d,h,e,side)
    box(R-.5,46,2.6,2.0,1.2,3.6,(92,46,20),(140,70,26))
    for x in(18,23,28,33,38,43):quad((x,-2.3,3.75),(x+.7,-2.3,3.75),(x+.7,2.3,3.75),(x,2.3,3.75),(225,215,170))
    box(46,56,3.6,4.4,.6,2.8,(170,88,32),(120,58,22))
    for x in(48.5,53):
        for s in(1,-1):quad((x-1,s*4,1.7),(x+1,s*4,1.7),(x+1,s*6.6,1.7),(x-1,s*6.6,1.7),(250,246,225))
    box(-6.2,-4.8,3,3,D,D+1.8,(120,58,22),(90,44,18))
    for y in(-1.35,-.45,.45,1.35):quad((-6,y-.16,4.9),(46,y*.9-.16,4.2),(46,y*.9+.16,4.2),(-6,y+.16,4.9),(250,250,250))
    return V,T


V,T=banjo()
o='// Banjo\'s banjo, our own model: the middle of the drum at 0, the neck along x, the skin towards z.\n// Made by tools/banjo_model.py. x, y, z in tenths, then the colour.\nconstexpr struct { int16_t x, y, z; uint8_t r, g, b; } kBanjoVertices[] = {\n'
L=['{ %d, %d, %d, %d, %d, %d },'%tuple([round(c*10) for c in p]+list(q)) for p,q in V]
for i in range(0,len(L),4):o+='    '+' '.join(L[i:i+4])+'\n'
o+='};\nconstexpr uint16_t kBanjoTriangles[][3] = {\n'
L=['{ %d, %d, %d },'%t for t in T]
for i in range(0,len(L),8):o+='    '+' '.join(L[i:i+8])+'\n'
open(sys.argv[1],'w').write(o+'};\n')
