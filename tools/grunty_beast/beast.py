import numpy as np, time, sys
from oot import *
from skimage import measure
import fast_simplification
rng=np.random.default_rng(7)
L=skel('objects/object_ganon2/gGanonSkel');fc,fr=anim('objects/object_ganon2/gGanonGuardIdleAnim');M,par=pose(L,fr(0))
MIR={3:9,4:10,5:11,6:12,7:13,8:14,36:39,37:40,38:41,25:28,26:29,27:30}
S4=np.diag([-1,1,1,1.]);SL=np.diag([1,1,-1,1.]);SX=np.diag([-1,1,1,1.])  # his feet and swords are the other way around
REF={i+1:M[i].copy() for i in range(len(L))}
for a,b in MIR.items():REF[b]=S4@REF[a]@(SX if a in(7,38) else SL)
J={i:REF[i][:3,3]/1000 for i in REF}
A=np.array
def nrm(v):v=A(v,float);return v/np.linalg.norm(v)
# ---- sculpting
class Clay:
    def __init__(s):s.p=[]
    def cap(s,a,b,ra,rb,bone,k=.35):s.p.append(('c',A(a,float),A(b,float),ra,rb,bone,k))
    def ell(s,c,r,bone,k=.35,R=None):s.p.append(('e',A(c,float),A(r,float),R,None,bone,k))
    def dist(s,P,q):
        if q[0]=='c':
            _,a,b,ra,rb,_,_=q;d=b-a;t=np.clip(((P-a)@d)/(d@d),0,1).astype(np.float32)
            return np.linalg.norm(P-a-t[...,None]*d.astype(np.float32),axis=-1)-(ra+(rb-ra)*t)
        _,c,r,R,_,_,_=q;X=P-c.astype(np.float32)
        if R is not None:X=X@R.astype(np.float32)
        k0=np.linalg.norm(X/r.astype(np.float32),axis=-1);k1=np.linalg.norm(X/(r*r).astype(np.float32),axis=-1)
        return k0*(k0-1)/np.maximum(k1,1e-6)
    def sdf(s,P,bones=False):
        P=P.astype(np.float32);P=np.concatenate([np.abs(P[...,:1]),P[...,1:]],-1)
        D=None;best=None;bn=None
        for q in s.p:
            d=s.dist(P,q);k=q[6]
            if D is None:D=d.copy();best=d.copy();bn=np.full(d.shape,q[5])
            else:
                h=np.maximum(k-np.abs(D-d),0)/k;D=np.minimum(D,d)-h*h*k*.25
                m=d<best;best[m]=d[m];bn[m]=q[5]
        return (D,bn) if bones else D
    def mesh(s,lo,hi,step,target,extra=None):
        ax=[np.arange(l,h+step,step,dtype=np.float32) for l,h in zip(lo,hi)]
        nx,ny,nz=map(len,ax);F=np.zeros((nx,ny,nz),np.float32)
        YZ=np.stack(np.meshgrid(ax[1],ax[2],indexing='ij'),-1)
        for i in range(0,nx,8):
            X=np.broadcast_to(ax[0][i:i+8][:,None,None,None],(len(ax[0][i:i+8]),ny,nz,1))
            P=np.concatenate([X,np.broadcast_to(YZ,(X.shape[0],)+YZ.shape)],-1);F[i:i+8]=s.sdf(P)
            if extra is not None:F[i:i+8]=extra(P,F[i:i+8])
        v,f,_,_=measure.marching_cubes(F,0,spacing=(step,)*3);v+=A(lo)
        v,f=fast_simplification.simplify(v.astype(np.float32),f.astype(np.int32),target_count=target,agg=4)
        return v.astype(float),f
def normals(v,f):
    n=np.zeros_like(v);c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for k in range(3):np.add.at(n,f[:,k],c)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def noise(P,f,seed=0):
    r=np.random.default_rng(seed);o=0
    for _ in range(6):
        d=r.normal(size=3);d/=np.linalg.norm(d);o=o+np.sin(P@d*f*r.uniform(.7,1.4)+r.uniform(0,6))
    return o/6
KEY=nrm([.45,.8,.6])
def light(n,ao=1):
    return (.42+.18*n[:,1]+.55*np.clip(n@KEY,0,1))*ao
OUT=[]
# Where two limbs meet, a vertex follows both: (limb, the other, how much of the other).
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def blend(v,bone,clay=None):
    b2=bone.copy();w=np.zeros(len(v))
    if clay is not None:
        near={}
        for q in clay.p:
            d=clay.dist(np.abs(v*A([1,0,0]))+v*A([0,1,1]),q);near[q[5]]=np.minimum(near.get(q[5],1e9),d)
        base=np.where(v[:,0]<0,[BACK.get(int(x),int(x)) for x in bone],bone)
        for a,b,reach in JOIN:
            if a not in near or b not in near:continue
            for x,y in((a,b),(b,a)):
                t=.5*(1-smooth((near[y]-near[x])/reach));m=(base==x)&(t>w);w[m]=t[m];b2[m]=y
        m=v[:,0]<0;b2[m]=[MIR.get(int(x),int(x)) for x in b2[m]]
    m=np.isin(bone,(2,35))&~np.isin(b2,(36,39))          # the belly bends over all of its height
    t=smooth((v[:,1]-7.7)/3.1);w=np.where(m,np.where(bone==2,1-t,t),w);b2=np.where(m,37-bone,b2)
    return b2,w
BACK={b:a for a,b in MIR.items()}
JOIN=((35,36,2.8),(36,37,1.6),(37,38,1.0),(4,5,1.3),(5,8,.9))
def put(v,f,col,bone,tex=0,uv=None,name='',clay=None,also=None):
    # also: the other limb, and how much of it, where that is known
    v=A(v,float);f=A(f,int);col=np.broadcast_to(A(col,float),(len(v),3)).copy();bone=np.broadcast_to(A(bone),(len(v),)).copy()
    b2,w=blend(v,bone,clay) if also is None else (np.broadcast_to(A(also[0]),(len(v),)).copy(),A(also[1],float))
    OUT.append(dict(v=v,f=f,c=col,b=bone,b2=b2,w=w,tex=tex,uv=np.zeros((len(v),2)) if uv is None else A(uv,float),name=name))
def both(fn,*a,**k):
    n=len(OUT);fn(*a,**k)
    for m in OUT[n:][:]:
        v=m['v']*A([-1,1,1]);b,b2=(A([MIR.get(int(x),int(x)) for x in m[k]]) for k in('b','b2'))
        OUT.append(dict(v=v,f=m['f'][:,::-1],c=m['c'].copy(),b=b,b2=b2,w=m['w'].copy(),tex=m['tex'],uv=m['uv'].copy(),name=m['name']))
def tube(path,rad,sides,col,bone,tex=0,flat=1.0,cap=True,up=(0,1,0),uvs=1.0,name='',ell=None):
    path=A(path,float);n=len(path);rad=np.broadcast_to(A(rad,float),(n,));V=[];UV=[];Lh=0
    for i in range(n):
        t=nrm(path[min(i+1,n-1)]-path[max(i-1,0)]);u=A(up,float);s=np.cross(t,u);s=s/max(np.linalg.norm(s),1e-6);w=np.cross(s,t)
        if i:Lh+=np.linalg.norm(path[i]-path[i-1])
        for k in range(sides):
            a=2*np.pi*k/sides;V.append(path[i]+rad[i]*(np.cos(a)*s+flat*np.sin(a)*w));UV.append((k/sides*uvs,Lh*.6))
    F=[]
    for i in range(n-1):
        for k in range(sides):
            a,b=i*sides+k,i*sides+(k+1)%sides;c,d=a+sides,b+sides;F+=[(a,b,d),(a,d,c)]
    if cap:
        for i in(0,n-1):
            c0=len(V);V.append(path[i]);UV.append((0,0))
            for k in range(sides):
                a,b=i*sides+k,i*sides+(k+1)%sides;F.append((c0,b,a) if i==0 else (c0,a,b))
    V=A(V);F=A(F);N=normals(V,F)
    cen=V.mean(0)
    col=np.broadcast_to(A(col,float),(len(V),3)) if not callable(col) else col(V)
    bone=bone(V) if callable(bone) else bone
    put(V,F,col*light(N)[:,None],bone,tex,UV,name)
def curve(p,n):
    # a smooth line through these points
    p=A(p,float);k=len(p)-1;o=[]
    for t in np.linspace(0,k,n):
        i=min(int(t),k-1);u=t-i;a,b,c,d=p[max(i-1,0)],p[i],p[i+1],p[min(i+2,k)]
        o.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return A(o)
def cone(a,b,r,sides,col,bone,tip=None,name=''):
    a,b=A(a,float),A(b,float);d=nrm(b-a);u=np.cross(d,[.3,1,.2]);u/=np.linalg.norm(u);w=np.cross(d,u)
    V=[a+r*(np.cos(2*np.pi*k/sides)*u+np.sin(2*np.pi*k/sides)*w) for k in range(sides)]+[b]
    F=[(k,(k+1)%sides,sides) for k in range(sides)];V=A(V);N=normals(V,A(F));c=np.tile(A(col,float),(len(V),1))
    if tip is not None:c[-1]=tip
    put(V,F,c*light(N)[:,None],bone,name=name)
# ---------------------------------------------------------------- the body
GREEN=A([.52,.60,.20]);DARK=A([.27,.35,.11]);PALE=A([.70,.70,.34]);WART=A([.78,.60,.36]);KNUC=A([.52,.44,.22]);FINGER=A([.50,.33,.18])
CLOTH=A([.20,.17,.22]);CLOTH2=A([.13,.11,.15]);SHIRT=A([.215,.165,.27]);HEM=A([.40,.33,.46]);PURP=A([.42,.21,.50]);HAIR=A([.10,.09,.10]);CLAW=A([.34,.27,.20]);BONEC=A([.86,.80,.58]);ROPE=A([.66,.50,.28])
B=Clay();c=B.cap;e=B.ell
e((0,10.9,1.3),(3.3,2.75,2.7),2,.6);e((0,12.3,.6),(2.5,1.5,1.9),2,.6);e((0,8.6,1.5),(2.75,2.2,2.35),2,.6);e((0,7.3,.3),(2.45,1.5,2.0),35,.5)
e((1.15,10.9,3.35),(1.45,1.05,.95),2,.15)
c((0,12.0,3.2),(0,12.0,5.4),1.5,1.35,15,.6)
sh,el,wr=J[4],J[5],J[6]
e(sh+A([.25,-.1,0]),(1.9,1.8,1.75),4,.25);c(sh,el,1.3,1.05,4,.3);e(sh*.5+el*.5+A([.25,.1,.35]),(1.2,1.5,1.2),4,.18)
e(sh*.4+el*.6+A([-.1,-.1,-.45]),(1.1,1.35,1.05),4,.18)
f1=el*.6+wr*.4;c(el,f1,1.1,1.6,5,.3);c(f1,wr,1.6,1.05,5,.4)
ax_=nrm(wr-el);ou=nrm(np.cross(ax_,[0,1,0]));up_=nrm(np.cross(ou,ax_))
e(el*.72+wr*.28+ou*.55+up_*.35,(.95,.95,1.35),5,.25);e(el*.70+wr*.30-ou*.6+up_*.1,(.85,.9,1.3),5,.25)   # muscles
for q0,q1,q2,rr in((.12,.45,.95,.11),(.3,.6,.98,.09)):                                                    # veins
    g=lambda t,k:el*(1-t)+wr*t+up_*(1.50-.45*max(0,t-.55)/.45-.25*abs(t-.5))+ou*k
    c(g(q0,-.45),g(q1,.15),rr,rr*1.2,5,.10);c(g(q1,.15),g(q2,-.25),rr*1.2,rr,5,.10)
hd=nrm(wr-el);side=nrm(np.cross(hd,[0,1,0]));pal=nrm(np.cross(side,hd))   # side: across the knuckles
if pal[1]>0:pal=-pal
pc=wr+hd*1.1;HS=1.28
Rh=A([side,pal,hd]).T;e(pc,(1.25*HS,.78*HS,1.2*HS),8,.35,Rh)
CL=[]
for k,o in enumerate((-.95,-.32,.32,.95)):
    o=o*HS;a=pc+side*o+hd*.85*HS;ln=HS*(1.0-.10*abs(o))
    m1=a+hd*ln*.80+side*o*.24+pal*.30;m2=m1+hd*.12*ln+pal*1.10*ln+side*o*.06
    c(a,m1,.46,.46,8,.10);c(m1,m2,.46,.36,8,.08);CL.append((m2,m2+nrm(pal*.55-hd*.80)*1.30,.36))
a=pc+side*(-1.0)-hd*.25 if (pc+side*(-1.0))[0]<pc[0] else pc+side*1.0-hd*.25
sg=nrm(a-pc-hd*((a-pc)@hd));m1=a+sg*.65+hd*.45+pal*.35;m2=m1+hd*.65+pal*.45
c(a,m1,.44,.38,8,.15);c(m1,m2,.38,.30,8,.1);CL.append((m2,m2+nrm(hd*.6+pal*.8)*1.2,.34))
hp,kn,an=J[36],J[37],J[38]
c(hp+A([.15,0,.1]),kn,1.75,1.25,36,.5);e(kn+A([0,.05,.25]),(1.2,1.15,1.1),37,.15)
c(kn,kn*.5+an*.5+A([.1,0,-.15]),1.1,1.2,37,.4);c(kn*.5+an*.5,an,1.15,.85,37,.4)
gy=.62;c(an,(an[0],1.0,an[2]+.1),.88,.95,38,.4);e((an[0]+.1,gy,an[2]+1.0),(1.35,.68,1.75),38,.4)
TO=[]
for o in(-.85,0,.85):
    t=A([an[0]+.12+o*1.05,.5,an[2]+2.3-.25*abs(o)]);e(t,(.52,.5,.75),38,.15);TO.append((t+A([0,.08,.5]),t+A([o*.12,-.35,1.35]),.27))
# the arms are a piece of their own: they rest near the legs, and would grow together with them
All=Clay();All.p=list(B.p);Ar=Clay();Ar.p=[q for q in B.p if q[5] in(4,5,8)];B.p=[q for q in B.p if q[5] not in(4,5,8)]
# tail: the weak point
T5=J[46]+(J[46]-J[45])*.75
tp=[J[42]*A([0,1,1])+A([0,.2,.6]),J[43],J[44],J[45],J[46],T5]
tailx=[q[0] for q in tp]
B.half=len(B.p)
wr_=np.random.default_rng(3)
def warts(P):pass
body=B
# the head has a finer grid
Hc=Clay();c=Hc.cap;e=Hc.ell
e((0,12.35,6.35),(1.55,1.45,1.65),16,.4);e((0,11.7,7.0),(1.65,.95,1.35),16,.4)      # skull, cheeks
c((.15,12.95,7.75),(1.25,13.1,7.2),.36,.30,16,.18)                                   # brows
e((1.05,11.85,7.75),(.6,.5,.55),16,.25)
c((0,12.75,7.6),(0,12.60,8.55),.30,.42,16,.25);c((0,12.60,8.55),(0,12.05,9.45),.42,.33,16,.12);c((0,12.05,9.45),(0,11.35,10.0),.33,.22,16,.12);c((0,11.35,10.0),(0,10.75,9.95),.22,.07,16,.06)
e((.36,11.95,8.75),(.30,.27,.42),16,.10);c((.55,12.0,8.25),(1.36,11.35,7.72),.15,.09,16,.2)
c((.28,12.95,8.05),(1.35,13.2,7.45),.24,.20,16,.12)                                   # frown
e((0,11.25,7.6),(1.3,.42,1.15),16,.2)
c((1.45,12.3,6.4),(2.35,12.75,6.0),.42,.30,16,.2);c((2.35,12.75,6.0),(3.35,13.15,5.5),.30,.08,16,.12)
Jw=Clay();c=Jw.cap;e=Jw.ell
e((0,9.85,7.35),(1.55,.62,1.45),21,.3);e((0,9.65,8.35),(.75,.62,.62),21,.3);c((1.35,10.1,6.6),(1.3,11.0,6.0),.5,.42,21,.3)
hollow=lambda P,F:np.maximum(F,-((np.linalg.norm((P-A([0,10.55,7.6],np.float32))/A([1.12,.62,1.25],np.float32),axis=-1)-1)*.62))
def paintskin(v,n,D,extra=0):
    q=noise(v,1.6,1)*.5+noise(v,3.7,2)*.35
    t=np.clip(.5+.55*q,0,1)[:,None];c=DARK*(1-t)+GREEN*t
    front=np.clip(n[:,2]*.7+.1,0,1)*np.clip((11.8-v[:,1])/3,0,1);c=c*(1-.45*front[:,None])+PALE*.45*front[:,None]
    ao=np.clip(.22+.78*D.sdf(v+n*.55)/.55,.22,1)*np.clip(.55+.45*D.sdf(v+n*1.1)/1.0,.6,1)*1.12*np.clip(.72+.28*D.sdf(v+n*.16)/.16,.55,1.05)   # wide and small hollows
    blot=noise(v,2.4,21)+.6*noise(v,5.1,22);c=c*(1-.22*np.clip(blot*2-.5,0,1))[:,None]+A([.60,.38,.18])*(.22*np.clip(blot*2-.5,0,1))[:,None]
    return c,ao
def dressed(v,bn):
    # above nought where her torn clothes cover her
    d=np.full(len(v),-1.);x,y,z=v.T;t=np.isin(bn,(2,35))
    d=np.where(t,np.maximum(9.35+.30*np.sin(x*2.2)+.22*np.sin(x*7+1)-y,1.6+.5*np.sin(x*2.6+1)-z),d);d=np.where(bn==15,2.7-z,d)
    a=(np.abs(v*A([1,0,0]))+v*A([0,1,1])-hp)@(kn-hp)/((kn-hp)@(kn-hp))
    return np.where(np.isin(bn,(36,39)),4*(.46+.09*np.sin(np.arctan2(y-hp[1],np.abs(x)-hp[0])*7)-a),d)
def cut(v,f,n,bn,d):
    # divides the triangles that are half dressed, so that the hem is a clear line
    V,N,D=list(v),list(n),list(d);bn=list(bn);made={};F=[];C=[]
    d=np.where(np.abs(d)<1e-3,1e-3,d)
    def at(a,b):
        k=(min(a,b),max(a,b))
        if k not in made:
            t=np.clip(d[a]/(d[a]-d[b]),.12,.88);made[k]=len(V);V.append(v[a]*(1-t)+v[b]*t);N.append(nrm(n[a]*(1-t)+n[b]*t));bn.append(bn[a] if t<.5 else bn[b])
        return made[k]
    for q in f:
        on=d[q]>0
        if on.all() or not on.any():F.append(q);C.append(bool(on[0]));continue
        k=int(np.argmax(on)) if on.sum()==1 else int(np.argmin(on));a,b,c=q[k],q[(k+1)%3],q[(k+2)%3];x,y=at(a,b),at(a,c)
        F+=[(a,x,y),(x,b,c),(x,c,y)];C+=[bool(on[k]),not on[k],not on[k]]
    e=np.zeros(len(V),bool);e[len(v):]=True
    return A(V),A(F,int),A(N),A(bn),e,A(C)
def relax(m,all_f,steps=9):
    # spreads what each limb has over the neighbours, so that hips, waist and thighs give way together; keeps the three largest
    n=len(m['v']);W=np.zeros((n,64));r=np.arange(n);W[r,m['b']]+=1-m['w'];W[r,m['b2']]+=m['w']
    e=np.concatenate([all_f[:,[0,1]],all_f[:,[1,2]],all_f[:,[2,0]]]);e=np.unique(np.sort(np.concatenate([e,e[:,::-1]]),1),axis=0);k=np.zeros(n);np.add.at(k,e[:,0],1);np.add.at(k,e[:,1],1)
    y=m['v'][:,1];free=(np.isin(m['b'],(2,35,36,39))*smooth((y-3.6)/1.2)*smooth((10.6-y)/1.0))[:,None]
    for _ in range(steps):
        S=np.zeros_like(W);np.add.at(S,e[:,0],W[e[:,1]]);np.add.at(S,e[:,1],W[e[:,0]]);W=W*(1-.6*free)+S/np.maximum(k,1)[:,None]*.6*free
    q=np.argsort(-W,1)[:,:3];w=np.take_along_axis(W,q,1);w/=w.sum(1,keepdims=True)
    m.update(b=q[:,0],b2=q[:,1],b3=q[:,2],w=w[:,1],w3=w[:,2])
def main(q=1.0):
    t0=time.time()
    for clay,tg,nw in((B,3000,16),(Ar,3400,26)):
        v,f=clay.mesh((-8.2,-.15,-2.8),(8.2,14.4,11.2),.115,int(tg*q))
        n=normals(v,f);_,bn=clay.sdf(v,True)
        col,ao=paintskin(v,n,clay);bn=np.where(v[:,0]<0,[MIR.get(int(x),int(x)) for x in bn],bn)
        v,f,n,bn,edge,cloth=cut(v,f,n,bn,dressed(v,bn));col,ao=paintskin(v,n,clay)
        hands=np.isin(bn,(8,14))[:,None]*np.clip(.5+.5*noise(v,3,5),0,1)[:,None]*.6;col=col*(1-hands)+KNUC*hands
        away=(np.abs(v*A([1,0,0]))+v*A([0,1,1])-pc)@hd/HS;tips=(np.isin(bn,(8,14))*smooth((away-.35)/1.5)*(.72+.12*np.sin(away*9)))[:,None];col=col*(1-tips)+FINGER*tips   # brown toward the tips
        col=col*np.where(np.isin(bn,(36,37,38,39,40,41)),.70+.30*smooth(v[:,1]/7.5),1)[:,None]                    # the legs fall into shade
        chest=np.isin(bn,(2,35))*np.exp(-(v[:,0]/.20)**2)*(v[:,2]>2)+.8*np.isin(bn,(2,35))*np.exp(-((v[:,1]-9.95-.10*v[:,0]**2)/.22)**2)*(v[:,2]>2);col=col*(1-.45*np.clip(chest,0,1))[:,None]
        gul=((bn==15)&(v[:,2]>5.7))[:,None];col=np.where(gul,A([.13,.14,.06]),col)   # the end of the neck, seen through her mouth
        glow=(.6*smooth(1-(np.linalg.norm((np.abs(v*A([1,0,0]))+v*A([0,1,1]))-(pc+hd*.8+pal*1.2),axis=1)/3.6)))[:,None]                # lit by her magic
        scar=np.zeros(len(v))
        for (x0,y0,z0),(x1,y1,z1) in SCARS:
            a_,d_=A([x0,y0,z0]),A([x1-x0,y1-y0,z1-z0]);t_=np.clip((v-a_)@d_/(d_@d_),0,1);scar=np.maximum(scar,1-np.linalg.norm(v-a_-t_[:,None]*d_,axis=1)/.22)
        scar=np.clip(scar,0,1)[:,None];col=col*(1-scar)+A([.62,.26,.20])*scar
        toes=(v[:,1]<1.3)[:,None]*.35;col=col*(1-toes)+KNUC*toes
        fold=(.8+.25*np.sin(np.arctan2(v[:,0],v[:,2]-.8)*13+noise(v,1.2,9)*2))[:,None]
        robe=np.where(edge[:,None],HEM,SHIRT*fold);L0=light(n,ao)[:,None];under=np.where(edge,.38,1)[:,None];wrap=np.zeros(len(v),bool);wrap[f[cloth].ravel()]=True
        L1=(1-.45*glow);col=col*L1;gl=A([.10,.62,.16])*glow*(.25+.75*np.clip(-(n@pal)*-1,0,1)[:,None])
        put(v,f[~cloth],(col*L0+gl)*under,bn,1,None,'skin',clay);put(v+n*np.where(edge,.20,.12)[:,None],f[cloth],robe*light(n,np.maximum(ao,.6))[:,None],bn,2,None,'cloth',clay)
        inner=(np.abs(v*A([1,0,0]))+v*A([0,1,1])-sh)@nrm(el-sh)      # shoulders and neck go over into the chest
        for m in OUT[-2:]:
            x=np.isin(bn,(4,10));m['w'][x]=smooth((1.1-inner[x])/2.6);m['b2'][x]=2
            x=bn==15;m['w'][x]=smooth((4.6-v[x,2])/2.4);m['b2'][x]=2
        if clay is B:
            for m in OUT[-2:]:relax(m,f)
            SHIRT_.append(OUT[-1])
        # warts
        cand=np.where(~wrap&(n[:,1]>-.3)&np.isin(bn,(4,10,5,11,36,39,37,40)))[0];rng.shuffle(cand);W=[]
        for i in cand:
            if all(np.linalg.norm(v[i]-v[j])>1.15 for j in W):W.append(i)
            if len(W)>=nw:break
        for i in W:wart(v[i],n[i],rng.uniform(.16,.34),bn[i])
    for clay,lo,hi,tg,ex,nm in((Hc,(-3.6,10.4,4.4),(3.6,14.1,11.0),1700,None,'head'),(Jw,(-2.2,8.8,5.2),(2.2,11.7,9.4),700,hollow,'jaw')):
        v,f=clay.mesh(lo,hi,.07,int(tg*q),ex);n=normals(v,f);col,ao=paintskin(v,n,clay);_,bn=clay.sdf(v,True)
        if nm=='head':
            nose=(np.clip((v[:,2]-8.5)/1.0,0,1)*np.clip((v[:,1]-10.2)/.5,0,1))[:,None];col=col*(1-.42*nose)+A([.70,.42,.24])*.42*nose
            soc=np.exp(-((np.abs(v[:,0])-.72)**2/.10+(v[:,1]-12.45)**2/.07+(v[:,2]-7.9)**2/.25))[:,None];col*=1-.65*soc
            mo=((v[:,1]<11.15)&(n[:,1]<-.4)&(v[:,2]<8.75))[:,None];col=np.where(mo,A([.36,.08,.10]),col)
        else:
            q2=((v-A([0,10.55,7.6]))/A([1.12,.62,1.25]));ins=(np.abs(np.linalg.norm(q2,axis=1)-1)<.14)&(v[:,1]>9.9);ins=ins&(n[:,1]>-.2)
            col=np.where(ins[:,None],A([.55,.11,.13]),col)
            gum=(v[:,1]>10.05)&((v[:,0]*n[:,0]<-.02)|((np.abs(v[:,0])<1.2)&(v[:,2]<7)));col=np.where(gum[:,None],A([.15,.07,.05]),col)
        put(v,f,col*light(n,ao)[:,None],bn,1,None,nm)
    for p,r in(((.35,11.9,9.55),.0),((-.36,11.75,9.75),.17),((.3,12.35,9.2),.13),((1.35,12.0,7.95),.16),((-1.5,11.75,7.75),.18),((-.2,12.35,8.75),.12)):
        P=A([p]);d=Hc.sdf(P);wart(A(p),nrm(A(p)-A([0,11.9,8.0])),r,16)
    both(sided)
    single()
    sways()
    print('tris',sum(len(m['f']) for m in OUT),'verts',sum(len(m['v']) for m in OUT),round(time.time()-t0,1),'s')
SHIRT_=[]
SCARS=[((5.9,10.4,4.7),(5.7,8.9,5.9)),((-6.2,8.0,6.3),(-4.6,7.2,8.0)),((4.9,4.6,5.9),(3.4,4.0,5.6)),((-3.6,3.6,5.3),(-4.6,2.6,5.0))]
# What swings by itself is moved by limbs of our own, after Ganon's: a cloth or a lock of hair hangs from
# a limb of his (kSways in CrossoverGrunty.cpp has the same list).
OWN={47:35,48:35,49:16,50:16,51:35,52:35,53:16,54:16}
def sways():
    for m in OUT:
        n=m['name'];v=m['v'];y=v[:,1]
        def near(at):                                             # it goes with the shirt under it
            c=SHIRT_[0];used=np.unique(c['f']);i=used[((c['v'][used][None]-at[:,None])**2).sum(2).argmin(1)]
            for k in('b','b2','b3','w','w3'):m[k]=c[k][i].copy()
        def to(limb,own,w):m['w3']=np.zeros(len(v));m['b']=np.full(len(v),limb);m['b2']=np.broadcast_to(A(own),(len(v),)).copy();m['w']=np.clip(w,0,1)
        if n=='cape':to(2,47,smooth((12.9-y)/5.5))
        elif n=='scarfend':to(2,48,(9.7-y)/2.6)
        elif n=='hair':to(16,np.where(v[:,0]>0,49,50),(13.0-y)/3.8)
        elif n in('rope','buckle'):to(35,35,np.zeros(len(v)))
        elif n=='strap':
            k=len(v)//5*5;c=v.copy();c[:k]=np.repeat(v[:k].reshape(-1,5,3).mean(1),5,0);near(c)     # each ring of it keeps its shape
        elif n=='scarf':to(2,2,np.zeros(len(v)))
        elif n=='loin':to(35,51,(7.4-y)/3.6)
        elif n=='back':to(35,52,(7.3-y)/3.2)
        elif n in('hat','band','patch','stitch'):to(53,54,(y-15.6)/1.6+np.clip(4.4-v[:,2],0,2)*.3 if n=='hat' else np.zeros(len(v)))
        elif n=='tusk':m['b2'][:]=16;m['w']=.40*smooth((y-10.6)/1.2)
def wart(p,n,r,bone):
    if r<=0:return
    u=np.cross(n,[.3,.9,.2]);u/=np.linalg.norm(u);w=np.cross(n,u);k=5
    V=[p-n*r*.3+r*1.15*(np.cos(2*np.pi*i/k)*u+np.sin(2*np.pi*i/k)*w) for i in range(k)]+[p+n*r*.75]
    F=[(i,(i+1)%k,k) for i in range(k)];l=light(A([n]))[0];put(V,F,[WART*.62*l]*k+[WART*1.15*l],bone,name='wart')
def sided():
    for a,b,r in CL:cone(a+(b-a)*.10,b,r*.80,7,CLAW*1.4,8,CLAW*2.6,'claw')
    for a,b,r in TO:cone(a,b,r,5,CLAW*1.4,38,CLAW*2.4,'claw')
    # eye, glowing
    ec=A([.74,12.42,7.62]);k=8;V=[];F=[]
    d=nrm([.22,.02,1]);u=nrm(np.cross([0,1,0],d));w=np.cross(d,u)
    for i in range(k):V.append(ec+d*.36+.47*np.cos(2*np.pi*i/k)*u+(.15*np.sin(2*np.pi*i/k)+.17*np.cos(2*np.pi*i/k))*w)
    V.append(ec+d*.52);F=[(i,(i+1)%k,k) for i in range(k)];put(V,F,[A([1.,.80,.12])]*k+[A([1.,1.,.80])],16,3,name='eye')
    # angry brow
    for i in range(9):
        t=i/8;q=A([.30+1.05*t,12.98+.24*t+.03*np.sin(i*2),8.20-.62*t]);cone(q,q+A([.34,.24+.10*np.sin(i*3),.16]),.13,3,HAIR*1.5,16,HAIR*2.4,'brow')
    # tusk, from the lower jaw
    tube([(1.0,10.15,8.25),(1.30,10.65,8.62),(1.44,11.15,8.72),(1.38,11.75,8.55)],[.30,.27,.18,.02],6,lambda V:BONEC*(np.clip(.95+(V[:,1:2]-10.2)*.28,.8,1.5)),21,name='tusk')
    for x,z,h in((.35,8.55,.55),(.68,8.42,.42)):cone((x,10.12,z),(x*1.03,10.12+h,z+.12),.16,4,BONEC*.9,21,BONEC*1.1,'tooth')
    for x,z,h in((.25,8.45,.5),(.62,8.3,.72),(1.0,7.95,.45)):cone((x,11.05,z),(x*1.02,11.05-h,z+.05),.15,4,BONEC*.9,16,BONEC*1.1,'tooth')
    # hair hanging out of the hat
    for x,z,l,s in((1.55,6.9,3.6,.0),(1.75,6.2,4.4,.3),(1.6,5.5,3.8,.15),(1.2,4.95,4.2,-.1),(1.62,7.15,2.6,.12),(1.85,6.5,3.3,.42),(1.8,5.8,4.9,.2),(1.45,5.2,3.2,.3)):
        p=[(x,13.35,z),(x+.32+s*.3,12.3,z-.1),(x+.22+s,13.35-l*.7,z+.05),(x+.05+s,13.35-l,z+.3)]
        tube(curve(p,8),np.interp(np.linspace(0,3,8),range(4),[.30,.33,.22,.02]),5,lambda V:HAIR*(1.5+.5*np.sin(V[:,0:1]*17+V[:,2:]*13)),16,2,flat=.4,cap=False,name='hair')
    # black hairs on the forearms
    fd=nrm(wr-el)
    hr=np.random.default_rng(31)
    for i in range(34):
        t=hr.uniform(.02,.80);a=el*(1-t)+wr*t;o=nrm(A([1,.45,-.55])+hr.normal(size=3)*.42);o=nrm(o-fd*(o@fd));q=a.copy()
        for _ in range(40):                                                                     # out to the skin
            if Ar.sdf(q[None])[0]>-.06:break
            q=q+o*.08
        cone(q,q+nrm(o*.50+fd*1.5+hr.normal(size=3)*.18)*hr.uniform(.55,1.0),.10,3,HAIR*1.6,5,HAIR*2.8,'hairs')
    for i in range(4):
        cone((.35+.75*i,13.45-.32*i*i*.55,.35-.1*i),(.5+1.05*i,14.4-.35*i*i*.5,-.75-.15*i),.28,3,HAIR*1.5,2,HAIR*2.6,'hairs')
    # a shaggy collar over the shoulders and back
    for i in range(46):
        x=hr.uniform(.1,3.0);z=hr.uniform(-1.6,1.7);q=A([x,12.0,z])
        for _ in range(60):
            if All.sdf(q[None])[0]>.02:break
            q=q+A([.02,.06,-.02])
        cone(q-A([0,.1,0]),q+nrm(A([.55+.2*x,.55,-1.0])+hr.normal(size=3)*.3)*hr.uniform(.8,1.5),.17,3,HAIR*1.3,2,HAIR*3.0,'hairs')
    # skirt panels that go with the thighs
    rag((1.7,7.4,2.35),(3.0,7.0,.2),(2.5,4.6,3.55),(3.7,4.5,.5),4,36,.7)
def rag(a,b,a2,b2,n,bone,depth,col=CLOTH,name='rag',bone2=None,rows=3):
    n=n+1 if n>2 else 3;rows=rows*2
    # a torn sheet from the edge a-b down to a2-b2
    a,b,a2,b2=map(lambda q:A(q,float),(a,b,a2,b2));V=[];UV=[];F=[];r=np.random.default_rng(int(abs(a.sum()*37+n)*10))
    out=nrm(np.cross(b-a,a2-a));B_=[]
    for j in range(rows+1):
        t=j/rows
        for i in range(2*n+1):
            s=i/(2*n);p=(a*(1-s)+b*s)*(1-t)+(a2*(1-s)+b2*s)*t
            p=p+out*(.17*np.sin(i*2.4)*(.35+.65*t)+.18*np.sin(t*np.pi)+.08*np.sin(t*9+i*.8))
            if j==rows:p=p+(nrm(a2-a) if s<.5 else nrm(b2-b))*(depth*(1 if i%2 else -.55)*r.uniform(.5,1.1))
            V.append(p);UV.append((s*n*.6,t*1.5));B_.append(bone if (bone2 is None or j==0) else bone2)
    w=2*n+1
    for j in range(rows):
        for i in range(2*n):q=j*w+i;F+=[(q,q+1,q+w+1),(q,q+w+1,q+w)]
    V=A(V);N=normals(V,A(F));N=np.where((N@A([0,.3,1]))[:,None]<-2,-N,N)
    sh=(.72+.38*np.abs(np.sin(np.arange(len(V))%w*1.2)))[:,None]
    put(V,F,col*1.25*sh*light(np.abs(N))[:,None],A(B_),2,UV,name)
def single():
    # tail, with a sore, glowing end: the place to hit
    P=[q+A([0,o,0]) for q,o in zip(tp,(0,-.25,-.15,.25,.75,1.15))]
    def tb(V):
        d=np.stack([np.linalg.norm(V-J[k],axis=1) for k in(42,43,44,45,46)],1);return A([42,43,44,45,46])[d.argmin(1)]
    tube(P[:5]+[P[4]*.3+P[5]*.7],[.95,.68,.50,.36,.26,.2],7,lambda V:DARK*1.35*(1+.35*noise(V,2.6,4)[:,None]),tb,1,name='tail')
    for i in range(9):
        t=i/9*3.6+.3;k=int(t);p=P[k+0]*(1-(t-k))+P[k+1]*(t-k);b=[42,43,44,45,46][min(k,4)]
        cone(p+A([0,.2,0]),p+A([.1*np.sin(i*3),1.15-.05*i,-.75]),.2,3,HAIR*1.5,b,HAIR*2.6,'hairs')
    d=nrm(P[5]-P[4]);u=nrm(np.cross(d,[0,1,0]));w=np.cross(u,d);base=P[4]+d*.55
    for i in range(16):
        a=i*2.4;sp=.25+.55*((i*7)%16)/16;o=u*np.cos(a)+w*np.sin(a)
        cone(base+o*.12+d*.1*(i%4),base+o*sp*2.0+d*(2.7-1.5*sp),.30,3,A([.95,.30,1.0]),46,A([1.7,1.5,1.7]),'tuft')
    tube([base+.42*(u*np.cos(a)+w*np.sin(a)) for a in np.linspace(0,2*np.pi,8)],.2,4,PURP*1.2,46,2,cap=False,name='tie')
    # torn robe on the back and shoulders
    for s in(1,-1):
        rag((s*.05,13.1,-1.25),(s*3.2,12.5,.7),(s*.3,7.2,-3.3),(s*4.5,8.2,-2.0),4,2,1.1,name='cape',rows=3)
        rag((s*1.3,13.35,2.3),(s*2.6,12.9,.7),(s*4.9,10.9,3.6),(s*5.1,11.0,1.3),3,2,.7,rows=2)
    rag((-1.8,7.5,2.45),(1.8,7.5,2.45),(-1.5,3.6,3.2),(1.5,3.6,3.2),4,35,1.0,name='loin')
    rag((-2.0,7.4,-1.7),(2.0,7.4,-1.7),(-2.5,4.2,-2.6),(2.5,4.2,-2.6),5,35,1.0,name='back')
    # rope belt and its buckle
    th=np.linspace(0,2*np.pi,17);ring=[]
    for a in th:                                                     # on top of the shirt all the way round
        o=A([np.sin(a),0,np.cos(a)]);q=A([0,7.95+.12*np.sin(3*a),1.05])+o*1.5
        while B.sdf(q[None])[0]<.24:q=q+o*.03
        ring.append(q)
    fz=ring[0][2]-3.72;tube(ring,.27,5,ROPE*1.15,35,2,cap=False,uvs=1,name='rope')
    tube([(.9,7.95,3.45+fz),(1.0,7.0,3.75+fz),(.85,6.1,3.85+fz),(1.0,5.2,3.95+fz)],[.17,.17,.17,.25],5,ROPE,35,2,name='rope')
    tube([(1.05,7.95,3.45+fz),(1.4,7.3,3.7+fz),(1.35,6.6,3.8+fz)],[.16,.16,.22],5,ROPE*.9,35,2,name='rope')
    # a buckle on the belt
    bk=[A([x,y,4.0+fz+(8.35-y)*.08]) for x,y in((-.55,8.35),(.45,8.35),(.45,7.45),(-.55,7.45),(-.55,8.35))]
    for a,b in zip(bk,bk[1:]):tube([a,b],.13,5,A([.50,.46,.40]),35,name='buckle')
    tube([bk[0]*.5+bk[3]*.5,bk[1]*.5+bk[2]*.5+A([0,0,.1])],.08,4,A([.62,.58,.5]),35,name='buckle')
    # a strap across her bare chest
    S=[]
    for t in np.linspace(0,1,12):
        q=A([-2.2,12.2,2.6])*(1-t)+A([1.6,8.1,3.6])*t
        for _ in range(80):
            if B.sdf(q[None])[0]>.05:break
            q=q+A([-.01,.0,.05])
        S.append(q)
    tube(S,.24,5,A([.30,.22,.14]),2,2,flat=.6,name='strap',uvs=1)
    # purple scarf: round the neck, one end down the front, two behind
    th=np.linspace(0,2*np.pi,33)
    for k,(rx,ry,yc,zf,zb,fat) in enumerate(((2.12,1.75,11.75,4.75,2.1,.52),(1.95,1.62,11.95,5.25,2.7,.40))):   # two turns of it, close to the neck
        ring=[(rx*np.sin(a),yc-ry*np.cos(a)+.06*np.sin(5*a+k),(zf+zb)/2+(zf-zb)/2*np.cos(a)) for a in th]
        tube(ring,fat*(1+.12*np.sin(np.arange(33)*2.3+k)),10,lambda V:PURP*(.95+.35*np.sin(V[:,0:1]*5+V[:,1:2]*9)),2,2,flat=.9,cap=False,uvs=2,name='scarf',up=(.2,.6,1))
    e_=A([.75,10.0,4.85]);tube([e_+A([-.42,.25,0]),e_,e_+A([.42,-.28,0])],[.30,.56,.30],8,PURP*1.05,2,2,name='scarf')   # its knot
    rag((.30,10.0,4.95),(1.20,10.0,4.85),(.35,6.7,4.75),(1.60,6.9,4.45),2,2,.7,PURP*1.15,rows=4,name='scarfend')
    # goatee
    for x,h in((-.35,.9),(0,1.35),(.35,.95),(.12,.8),(-.15,1.1)):cone((x,9.35,8.55),(x*1.2,9.35-h,8.75),.2,3,HAIR*1.5,21,HAIR*2.6,'hairs')
    mouth()
    hat()
def mouth():
    N,M_=15,6
    for out in(0,1):
        V=[];F=[];w=[];c=[]
        for j in range(M_+1):
            t=j/M_;y=11.45*(1-t)+9.95*t;bulge=.20*np.sin(np.pi*t)
            for i in range(N):
                a=np.radians(-118+236*i/(N-1))*(1-.17*np.sin(np.pi*t)**.8);e_=abs(i/(N-1)*2-1);R=(1.24+.13*t+bulge+(.05+.15*(1-e_**16))*out)
                V.append((R*np.sin(a),y,7.32+.12*t-(R*.98)*np.cos(a)));w.append(t)
                c.append(GREEN*(.62+.10*np.sin(j*2.3+i)-.18*np.sin(np.pi*t))*(.35+.65*smooth(e_*1.6-.5)) if out else A([.30,.05,.07])*(.35+.65*e_**2))
        for j in range(M_):
            for i in range(N-1):
                q=j*N+i;F+=[(q,q+1,q+N+1),(q,q+N+1,q+N)]
        V=A(V);c=A(c)*(light(V*A([1,0,1])/1.4*A([1,0,.6]))[:,None]*1.25 if out else 1)
        w=smooth(A(w));put(V,F,c,16,1,None,'mouth',also=(21,w))
    P=curve([(0,10.05,6.6),(0,10.28,7.5),(0,10.30,8.2),(0,10.22,8.75)],8)
    tube(P,[.40,.52,.58,.60,.58,.50,.36,.10],8,lambda V:A([.62,.16,.20])*(1-.35*np.exp(-(V[:,0:1]/.10)**2)),21,flat=.42,name='tongue')
def hat():
    c0=A([0,13.45,6.05]);tilt=rotx(.10);K=30;V=[];UV=[];F=[];col=[]
    prof=[(1.62,.32),(2.5,.10),(3.45,-.14),(4.25,-.10)];r=np.random.default_rng(5)
    for side in(0,1):
        base=len(V)
        for j,(R,y) in enumerate(prof):
            for k in range(K):
                a=2*np.pi*k/K;q=R*(1-.10*(j/3)*np.sin(a)**2-.24*(j/3)*max(0,-np.cos(a))**1.5)*(1+ (0.07*np.sin(2*a+.5)+(r.uniform(-.10,.07) if j==3 else 0)))
                yy=y+(.30*np.sin(2*a+1.1)+.16*np.sin(5*a))*(j/3)**1.5-(side*.12)+.40*(j/3)*max(0,-np.cos(a))
                V.append(c0+tilt@A([q*np.sin(a)*1.08,yy,q*np.cos(a)]));UV.append((k/K*6,j*.7));s=.85+.2*np.sin(k*1.9+j)
                col.append((CLOTH*1.0 if side==0 else CLOTH2*.9)*s*(1.15 if j==3 else 1))
        for j in range(3):
            for k in range(K):
                a,b=base+j*K+k,base+j*K+(k+1)%K;c,d=a+K,b+K;F+=[(a,c,d),(a,d,b)] if side==0 else [(a,d,c),(a,b,d)]
    V=A(V);put(V,F,A(col)*light(np.tile([0,.9,.3],(len(V),1)))[:,None],16,2,UV,'hat')
    path=[(0,13.4,6.05),(0,14.3,5.95),(.05,15.2,5.7),(.12,16.1,5.35),(.3,16.9,4.85),(.7,17.45,4.15),(1.35,17.5,3.35),(1.95,17.05,2.75)]
    R=[1.72,1.50,1.22,.95,.72,.52,.33,.04]
    def hb(V):return np.where(V[:,1]>16.5,23,16)
    N_=22;R=np.interp(np.linspace(0,7,N_),range(8),R);R=R*(1+np.where((np.arange(N_)>2)&(np.arange(N_)<N_-1),.075*np.sin(np.arange(N_)*2.1),0))   # creases
    tube(curve(path,N_),R,16,lambda V:CLOTH*(1.0+.22*np.sin(V[:,1:2]*7+V[:,0:1]*2+V[:,2:]*1.5)),hb,2,up=(0,0,1),cap=False,uvs=4,name='hat')
    # band and patches
    th=np.linspace(0,2*np.pi,13);tube([(1.74*np.sin(a),13.72,6.03+1.74*np.cos(a)) for a in th],.2,4,A([.33,.24,.14]),16,2,cap=False,name='band')
    for yc,a,w,h,cc in((14.6,.25,.62,.55,A([.52,.36,.20])),(15.7,-.5,.45,.42,A([.42,.33,.24])),(14.35,-1.1,.5,.45,A([.36,.28,.22])),(15.3,1.2,.45,.45,A([.50,.36,.22])),(14.5,2.6,.6,.5,A([.45,.32,.2]))):
        t=(yc-13.4)/3.5;Rr=1.72*(1-t*.53)*1.13;cz=6.05-1.2*t*t*.9-.1;d=A([np.sin(a),.30,np.cos(a)]);u=A([np.cos(a),0,-np.sin(a)]);p=A([.03,yc,cz])+A([np.sin(a),0,np.cos(a)])*Rr;vv=nrm(np.cross(d,u))
        if vv[1]<0:vv=-vv
        q=[p+u*w+vv*h,p-u*w*.95+vv*h*1.05,p-u*w*1.05-vv*h*.9,p+u*w*.9-vv*h];q=[x+nrm(d)*.03 for x in q]
        put(q,[(0,1,2),(0,2,3)],cc*A([.66,.62,.62]),16,2,[(0,0),(1,0),(1,1),(0,1)],'patch')
        for i in range(4):
            m=(q[i]+q[(i+1)%4])/2;o=nrm(m-p)*.16;s=nrm(q[(i+1)%4]-q[i])*.035
            put([m-o+s+nrm(d)*.03,m+o+s+nrm(d)*.03,m+o-s+nrm(d)*.03,m-o-s+nrm(d)*.03],[(0,1,2),(0,2,3)],[.44,.37,.27],16,0,name='stitch')
def rotx(a):return A([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]])
def bent(V,Bn,name,frame):
    # where they are in one of his animations
    M2,_=pose(L,anim('objects/'+name)[1](frame));H=np.c_[V*1000,np.ones(len(V))];o=np.zeros((len(V),3))
    Bn=Bn.copy();Bn[:,[0,1,3]]=[[OWN.get(int(x),int(x)) for x in q] for q in Bn[:,[0,1,3]]]
    for col,w in((0,1-(Bn[:,2]+Bn[:,4])/16),(1,Bn[:,2]/16),(3,Bn[:,4]/16)):
        for i in REF:
            m=Bn[:,col]==i
            if m.any():o[m]+=(H[m]@(M2[i-1]@np.linalg.inv(REF[i])).T)[:,:3]*w[m][:,None]
    return o/1000
def merged():
    V=[];C=[];Bn=[];T=[];F=[];U=[];o=0 # Bn: limb, another, how much of it in sixteenths, a third, how much of it
    for m in OUT:
        k=len(m['v']);b3,w3=m.get('b3',m['b']),m.get('w3',np.zeros(k))
        b=np.stack([m['b'],m['b2'],b3],1).astype(int);w=np.rint(np.stack([0*w3,m['w'],w3],1)*16).astype(int);w[:,0]=16-w[:,1]-w[:,2]
        for x,y in((0,1),(0,2),(1,2)):                                    # the same limb once, most first
            same=(b[:,x]==b[:,y]);w[same,x]+=w[same,y];w[same,y]=0
        q=np.argsort(-w*100+b,1,kind='stable');b=np.take_along_axis(b,q,1);w=np.take_along_axis(w,q,1);b=np.where(w==0,b[:,:1],b)
        V.append(m['v']);C.append(m['c']);Bn.append(np.stack([b[:,0],b[:,1],w[:,1],b[:,2],w[:,2]],1));U.append(m['uv']);F.append(m['f']+o);T.append(np.full(len(m['f']),m['tex']));o+=k
    return map(np.concatenate,(V,C,Bn,U,F,T))
def draw(V,C,F,W=700,H=700,yaw=0,pitch=.08,box=None):
    from PIL import Image
    cy,sy=np.cos(yaw),np.sin(yaw);P=np.stack([V[:,0]*cy-V[:,2]*sy,V[:,1],V[:,0]*sy+V[:,2]*cy],1);cp,sp=np.cos(pitch),np.sin(pitch);P=np.stack([P[:,0],P[:,1]*cp-P[:,2]*sp,P[:,1]*sp+P[:,2]*cp],1)
    lo,hi=(P.min(0),P.max(0)) if box is None else box
    s=.94*min(W/(hi[0]-lo[0]),H/(hi[1]-lo[1]));X=(P[:,0]-(lo[0]+hi[0])/2)*s+W/2;Y=H/2-(P[:,1]-(lo[1]+hi[1])/2)*s;Z=P[:,2]
    im=np.zeros((H,W,3),np.uint8);im[:]=(58,62,70);zb=np.full((H,W),-1e9,np.float32)
    for t in F:
        x,y=X[t],Y[t];ar=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0])
        if abs(ar)<1e-6:continue
        x0,x1=max(0,int(x.min())),min(W-1,int(x.max()+1));y0,y1=max(0,int(y.min())),min(H-1,int(y.max()+1))
        if x1<x0 or y1<y0:continue
        gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5);b1=((gx-x[0])*(y[2]-y[0])-(x[2]-x[0])*(gy-y[0]))/ar;b2=((x[1]-x[0])*(gy-y[0])-(gx-x[0])*(y[1]-y[0]))/ar;b0=1-b1-b2
        z=b0*Z[t[0]]+b1*Z[t[1]]+b2*Z[t[2]];ok=(b0>=0)&(b1>=0)&(b2>=0)&(z>zb[y0:y1+1,x0:x1+1])
        if not ok.any():continue
        col=(b0[ok][:,None]*C[t[0]]+b1[ok][:,None]*C[t[1]]+b2[ok][:,None]*C[t[2]])*255
        im[y0:y1+1,x0:x1+1][ok]=col.clip(0,255);zb[y0:y1+1,x0:x1+1][ok]=z[ok]
    return Image.fromarray(im)
if __name__=='__main__':
    main();V,C,Bn,U,F,T=merged()
    from PIL import Image
    import pickle;pickle.dump((V,C,Bn,U,F,T,REF,[(m['name'],len(m['f'])) for m in OUT]),open('beast.pkl','wb'))
    o=Image.new('RGB',(1950,650))
    for k,y in enumerate((.55,-.25,2.6)):o.paste(draw(V,C,F,650,650,y),(650*k,0))
    o.save('beast.png');print(V.min(0),V.max(0))
