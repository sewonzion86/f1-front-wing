"""Wing, endplate and tetrahedral mesh with gmsh.

    python scripts/make_mesh.py <elements 1|2|3> <output.msh> <smallest cell in m>

Half a wing of 0.5 m with an endplate, over the ground at y = 0. All sections are upside-down NACA four-digit profiles.
"""
import sys, numpy as np, gmsh
cfg=int(sys.argv[1]); out=sys.argv[2]; hmin=float(sys.argv[3]) if len(sys.argv)>3 else 0.006
S=0.5; EP=0.006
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
    pu=[occ.addPoint(x,y,0) for x,y in u]; pl=[occ.addPoint(x,y,0) for x,y in l]
    pl[0]=pu[0]; pl[-1]=pu[-1]
    c1=occ.addSpline(pu); c2=occ.addSpline(pl); w=occ.addCurveLoop([c1,-c2])
    s=occ.addPlaneSurface([w]); ex=occ.extrude([(2,s)],0,0,S+EP/2); vols.append([e for e in ex if e[0]==3][0])
ep=occ.addBox(-0.03,0.025,S,0.42,0.17,EP)
wing,_=occ.fuse(vols[:1]+[(3,ep)],vols[1:]) if len(vols)>1 else occ.fuse(vols,[(3,ep)])
dom=occ.addBox(-0.8,0,0,2.8,0.9,0.8)
res,_=occ.cut([(3,dom)],wing); occ.synchronize()
vol=[r[1] for r in res if r[0]==3]
fac=gmsh.model.getEntities(2); groups={"inlet":[],"outlet":[],"ground":[],"top":[],"symm":[],"side":[],"wing":[]}
for d,t in fac:
    b=gmsh.model.getBoundingBox(d,t); eps=1e-6
    if abs(b[0]+0.8)<eps and abs(b[3]+0.8)<eps: groups["inlet"].append(t)
    elif abs(b[0]-2.0)<eps and abs(b[3]-2.0)<eps: groups["outlet"].append(t)
    elif abs(b[4]-0.9)<eps and abs(b[1]-0.9)<eps: groups["top"].append(t)
    elif abs(b[5]-0.8)<eps and abs(b[2]-0.8)<eps: groups["side"].append(t)
    elif abs(b[1])<eps and abs(b[4])<eps: groups["ground"].append(t)
    elif abs(b[2])<eps and abs(b[5])<eps and b[3]-b[0]>1: groups["symm"].append(t)
    else: groups["wing"].append(t)
for n,g in groups.items(): print(n,len(g)); gmsh.model.addPhysicalGroup(2,g,name=n)
gmsh.model.addPhysicalGroup(3,vol,name="fluid")
f=gmsh.model.mesh.field
wf=f.add("Distance"); f.setNumbers(wf,"SurfacesList",groups["wing"]); f.setNumber(wf,"Sampling",40)
th=f.add("Threshold"); f.setNumber(th,"InField",wf); f.setNumber(th,"SizeMin",hmin); f.setNumber(th,"SizeMax",0.12); f.setNumber(th,"DistMin",0.01); f.setNumber(th,"DistMax",0.6)
bx=f.add("Box"); f.setNumber(bx,"VIn",hmin*3); f.setNumber(bx,"VOut",0.12); f.setNumber(bx,"XMin",-0.1); f.setNumber(bx,"XMax",0.9); f.setNumber(bx,"YMin",0); f.setNumber(bx,"YMax",0.25); f.setNumber(bx,"ZMin",0); f.setNumber(bx,"ZMax",0.7); f.setNumber(bx,"Thickness",0.2)
mn=f.add("Min"); f.setNumbers(mn,"FieldsList",[th,bx]); f.setAsBackgroundMesh(mn)
for o in ("MeshSizeExtendFromBoundary","MeshSizeFromPoints","MeshSizeFromCurvature"): gmsh.option.setNumber("Mesh."+o,0)
gmsh.option.setNumber("Mesh.Algorithm3D",10); gmsh.option.setNumber("Mesh.MshFileVersion",2.2)
gmsh.model.mesh.generate(3); n=gmsh.model.mesh.getNodes()[0].size; print("nodes",n)
gmsh.write(out); gmsh.finalize()
