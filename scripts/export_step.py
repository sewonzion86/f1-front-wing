import sys, numpy as np, gmsh
cfg=int(sys.argv[1]); out=sys.argv[2]
S=0.5; EP=0.006; MM=1000.0
def naca(m,p,t,n=40):
    b=np.linspace(0,np.pi,n); x=0.5*(1-np.cos(b))
    yt=5*t*(0.2969*np.sqrt(x)-0.1260*x-0.3516*x**2+0.2843*x**3-0.1036*x**4)
    yc=np.where(x<p,m/p**2*(2*p*x-x**2),m/(1-p)**2*((1-2*p)+2*p*x-x**2))
    dy=np.where(x<p,2*m/p**2*(p-x),2*m/(1-p)**2*(p-x)); th=np.arctan(dy)
    xu=x-yt*np.sin(th); yu=yc+yt*np.cos(th); xl=x+yt*np.sin(th); yl=yc-yt*np.cos(th)
    return np.c_[xu,yu],np.c_[xl,yl]
def place(chord,m,p,t,ang_deg,le):
    u,l=naca(m,p,t); a=np.radians(ang_deg); R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
    f=lambda P: (np.c_[P[:,0]*chord,-P[:,1]*chord]@R.T)+np.array(le)
    return f(u),f(l)
els=[]
u,l=place(0.25,0.06,0.4,0.12,0.0,(0.0,0.09)); els.append((u,l))
if cfg>=2:
    te=0.5*(u[-1]+l[-1]); u,l=place(0.12,0.04,0.4,0.10,14.0,(te[0]-0.03,te[1]+0.014)); els.append((u,l))
if cfg>=3:
    te=0.5*(u[-1]+l[-1]); u,l=place(0.09,0.04,0.4,0.10,28.0,(te[0]-0.022,te[1]+0.012)); els.append((u,l))
from itertools import combinations
def poly(e): return np.vstack([e[0],e[1][::-1]])
def mind(a,b): return np.min(np.linalg.norm(a[:,None]-b[None],axis=2))
for i,j in combinations(range(len(els)),2): print("gap",i,j,round(mind(poly(els[i]),poly(els[j])),4))
gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0); occ=gmsh.model.occ
vols=[]
for (u,l) in els:
    pu=[occ.addPoint(MM*x,MM*y,0) for x,y in u]; pl=[occ.addPoint(MM*x,MM*y,0) for x,y in l]
    pl[0]=pu[0]; pl[-1]=pu[-1]
    c1=occ.addSpline(pu); c2=occ.addSpline(pl); w=occ.addCurveLoop([c1,-c2])
    s=occ.addPlaneSurface([w]); ex=occ.extrude([(2,s)],0,0,MM*(S+EP/2)); vols.append([e for e in ex if e[0]==3][0])
ep=occ.addBox(MM*-0.03,MM*0.025,MM*S,MM*0.42,MM*0.17,MM*EP); 
wing,_=occ.fuse(vols[:1]+[(3,ep)],vols[1:]) if len(vols)>1 else occ.fuse(vols,[(3,ep)])
occ.synchronize()
gmsh.write(out)
tot=sum(occ.getMass(3,t) for d,t in gmsh.model.getEntities(3))
bb=gmsh.model.getBoundingBox(-1,-1)
print(out+":",len(gmsh.model.getEntities(3)),"solid, volume %.6e mm3,"%tot,"x %.1f to %.1f, y %.1f to %.1f, z %.1f to %.1f mm"%(bb[0],bb[3],bb[1],bb[4],bb[2],bb[5]))
gmsh.finalize()
