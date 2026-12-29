import struct,numpy as np
import os
R=os.environ['OOT_O2R'].rstrip('/')+'/'  # oot.o2r, unzipped
class Rd:
    def __init__(s,p):s.b=open(R+p.replace('__OTR__',''),'rb').read();s.o=64
    def g(s,f):
        v=struct.unpack_from('<'+f,s.b,s.o)[0];s.o+=struct.calcsize(f);return v
    def st(s):
        n=s.g('i');v=s.b[s.o:s.o+n].decode();s.o+=n;return v
def skel(p):
    r=Rd(p);r.g('b');r.g('b');n=r.g('I');r.g('I');r.g('b');c=r.g('I');L=[]
    for _ in range(c):
        q=Rd(r.st());q.g('b');q.g('b');q.st();q.g('H');m=q.g('I');assert m==0,m
        q.st();[q.g('f') for _ in range(3)];[q.g('H') for _ in range(3)]
        q.st();q.st();d=q.st();q.st();j=[q.g('h') for _ in range(3)];ch,sb=q.g('B'),q.g('B')
        L.append((j,ch,sb,d.split('/')[-1]))
    return L
def anim(p):
    r=Rd(p);assert r.g('I')==0;fc=r.g('h');n=r.g('I');v=[r.g('h') for _ in range(n)];n=r.g('I');ix=[[r.g('H') for _ in range(3)] for _ in range(n)];mx=r.g('h')
    def fr(f):return [[v[i+f] if i>=mx else v[i] for i in t] for t in ix]
    return fc,fr
def rot(x,y,z):
    a=np.pi/32768;cx,sx,cy,sy,cz,sz=np.cos(x*a),np.sin(x*a),np.cos(y*a),np.sin(y*a),np.cos(z*a),np.sin(z*a)
    X=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]);Y=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]);Z=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
    return Z@Y@X
def pose(L,fr,rootpos=True):
    M=[None]*len(L);par=[-1]*len(L)
    def go(i,P,p):
        while i!=255:
            j,c,s,_=L[i];T=np.eye(4);T[:3,3]=fr[0] if i==0 and rootpos else j;T[:3,:3]=rot(*fr[i+1]);M[i]=P@T;par[i]=p
            if c!=255:go(c,M[i],i)
            i=s
    go(0,np.eye(4),-1);return M,par
