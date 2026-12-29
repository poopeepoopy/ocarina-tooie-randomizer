import pickle,sys
from beast import *
import beast
main();V,C,Bn,U,F,T=merged()
BONES={}
def bone(b):
    return BONES.setdefault(tuple(int(x) for x in b),len(BONES))
verts={};VL=[];TR=[[],[],[],[]]
def add(key,p,b,col,s,t):
    if key not in verts:
        verts[key]=len(VL);VL.append((*[int(round(x*1000)) for x in p],int(s)&0xffff,int(t)&0xffff,*[int(min(255,max(0,round(c*255)))) for c in col],bone(b)))
    return verts[key]
# the pictures are laid on halfway between crouching and standing, so neither stretches them much
VT=(V+bent(V,Bn,'object_ganon_anime3/gGanonRoarAnim',95))/2
GN=np.zeros_like(V);cr=np.cross(VT[F[:,1]]-VT[F[:,0]],VT[F[:,2]]-VT[F[:,0]])
S=768.0 # of the picture for each unit; it is 64 wide, in 32nds
for t,x,n in zip(F,T,cr):
    if x in(1,2) :
        a=int(np.abs(n).argmax());ij=[(2,1),(0,2),(0,1)][a]
        P=VT[t][:,ij]*S*(1 if x==1 else 1.3);P=P-np.round(P[0]/2048)*2048
        ids=[]
        for k in range(3):
            q=P[k];ids.append(add((t[k],a,round(q[0]),round(q[1])),V[t[k]],Bn[t[k]],C[t[k]]*1.45,round(q[0]),round(q[1])))
    else:ids=[add((k,-1),V[k],Bn[k],C[k],0,0) for k in t]
    TR[x if x!=3 else 0].append(ids)
# pictures: grey, 64x64, they repeat
r=np.random.default_rng(11);Y,X=np.mgrid[0:64,0:64]
def rep(n,fm,p):
    y,x=Y/64*2*np.pi,X/64*2*np.pi;o=0
    for _ in range(n):
        a,b=r.integers(-fm,fm+1,2)
        if a==0 and b==0:continue
        o=o+np.sin(a*x+b*y+r.uniform(0,6.28))/np.hypot(a,b)**p
    return (o-o.min())/(o.max()-o.min())
def cells(n):                                                  # how far to the nearest spot, and the next
    q=r.uniform(0,64,(n,2));d=np.sort(np.stack([np.hypot((X-x+32)%64-32,(Y-y+32)%64-32) for x,y in q]),0);return d[0],d[1]
d0,d1=cells(46);crease=np.clip((d1-d0)/2.2,0,1);b0,_=cells(3)   # leathery, with a few bumps
skin=(.60+.40*rep(60,5,.9))*(.94+.06*crease)*(1+.04*np.clip(1-d0/5,0,1));bump=np.clip(1-b0/3.4,0,1);skin=skin*(1+.20*bump)*(1-.10*np.exp(-((b0-4.2)/1.2)**2));skin/=np.percentile(skin,99.5);skin=np.clip(skin,0,1)
weave=.5+.5*np.where((X//2+Y//2)%2,np.sin(X*np.pi+.8),np.sin(Y*np.pi+.8));fold=rep(30,3,1.0);thread=rep(60,20,.2)
cloth=(.62+.08*weave+.30*fold+.03*np.sin(X/64*2*np.pi*6+4*fold))*(.8+.35*thread);cloth/=np.percentile(cloth,99.5);cloth=np.clip(cloth,0,1)
# her magic: one tongue of flame that licks upward and comes round again
FR=8
def flamepic(k):
    y,x=np.mgrid[0:64,0:32];u=(x-15.5)/16;h=1-(y+.5)/64;o=np.zeros((64,32))
    rr=np.random.default_rng(4);w=0
    for i in range(26):
        fx=rr.uniform(-2.4,2.4);fy=int(rr.integers(1,5));ph=rr.uniform(0,6.28);amp=1/np.hypot(fx,fy)
        o+=amp*np.sin(2*np.pi*(fx*u*.5+fy*h-fy*k/FR)+ph);w+=amp*amp
    o/=np.sqrt(w/2);sway=.30*np.sin(2*np.pi*(h*1.1-k/FR))*h
    wide=np.sin(np.pi*np.clip(h,0,1)**.55)**.8*.62+.02;body=1-np.abs(u-sway)/wide
    v=np.clip(body*1.25+.42*o*(.35+h)-h*.45,0,1);v=v*v*(3-2*v);v*=np.clip((1-np.abs(u))/.14,0,1)*np.clip(h/.06,0,1)*np.clip((1-h)/.06,0,1)
    return v*(.42+.58*np.clip(body*1.1+.30*o-.10-h*.35,0,1))
FL=[flamepic(k) for k in range(FR)]
from PIL import Image
Image.fromarray((np.concatenate([skin,cloth]+FL,1)*255).astype(np.uint8)).resize((1536,256)).save('tex.png')
def rows(L,n):return '\n'.join('    '+' '.join(L[i:i+n]) for i in range(0,len(L),n))
s16=lambda q:q-65536 if q>32767 else q
o=open(sys.argv[1],'w')
o.write('// Made by tools/grunty_beast/export.py: the big Gruntilda, modelled for this project.\n// Nothing in it is from either game. Do not edit by hand.\n')
o.write('// Where, in the pose she was modelled in; on the picture; colour; and which of the bones below.\nconst BeastVertex kBeastVertices[] = {\n'+rows(['{ %d, %d, %d, %d, %d, %d, %d, %d, %d },'%(v[0],v[1],v[2],s16(v[3]),s16(v[4]),*v[5:]) for v in VL],4)+'\n};\n')
for nm,t in(('Plain',TR[0]),('Skin',TR[1]),('Cloth',TR[2])):o.write('const uint16_t kBeast%s[][3] = {\n'%nm+rows(['{ %d, %d, %d },'%tuple(q) for q in t],10)+'\n};\n')
o.write('// A limb of Ganon\'s, another, how much of it in sixteenths, a third, and how much of that.\nconst BeastBone kBeastBones[] = {\n'+rows(['{ %d, %d, %d, %d, %d },'%b for b in BONES],8)+'\n};\n')
for nm,t in(('Skin',skin),('Cloth',cloth)):o.write('alignas(8) const uint8_t kBeast%sPicture[64 * 64] = {\n'%nm+rows(['%d,'%q for q in (t*255).astype(int).ravel()],32)+'\n};\n')
o.write('alignas(8) const uint8_t kFlamePictures[%d][32 * 64] = {\n'%FR+'\n'.join('  {\n'+rows(['%d,'%q for q in (t*255).astype(int).ravel()],32)+'\n  },' for t in FL)+'\n};\n')
print(len(VL),[len(t) for t in TR],len(BONES),max(abs(c) for v in VL for c in v[:3]))
