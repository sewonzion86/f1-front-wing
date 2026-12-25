"""Set the patch types of the imported mesh and write the 0/ fields:  python scripts/boundary_conditions.py <case>"""
import sys,re
d=sys.argv[1]
bp=f"{d}/constant/polyMesh/boundary"; s=open(bp).read()
types={"wing":"wall","ground":"wall","inlet":"patch","outlet":"patch","top":"symmetryPlane","side":"symmetryPlane","symm":"symmetryPlane"}
for n,t in types.items():
    s=re.sub(r"(\b%s\s*\{[^}]*?type\s+)\w+;"%n,r"\1%s;"%t,s,count=1,flags=re.S)
    if t=="symmetryPlane": s=re.sub(r"(\b%s\s*\{[^}]*?)physicalType\s+\w+;"%n,r"\1",s,count=1,flags=re.S)
open(bp,"w").write(s)
U=50.0; k=1.5*(0.01*U)**2; om=k/(10*1.5e-5)
def f(name,cls,dim,internal,bf):
    h=f"FoamFile{{version 2.0;format ascii;class {cls};object {name};}}\ndimensions {dim};\ninternalField uniform {internal};\nboundaryField\n{{\n"
    return h+bf+"}\n"
sym="    top{type symmetryPlane;}\n    side{type symmetryPlane;}\n    symm{type symmetryPlane;}\n"
open(f"{d}/0/U","w").write(f("U","volVectorField","[0 1 -1 0 0 0 0]","(50 0 0)",
 "    inlet{type fixedValue;value uniform (50 0 0);}\n    outlet{type zeroGradient;}\n    ground{type fixedValue;value uniform (50 0 0);}\n    wing{type noSlip;}\n"+sym))
open(f"{d}/0/p","w").write(f("p","volScalarField","[0 2 -2 0 0 0 0]","0",
 "    inlet{type zeroGradient;}\n    outlet{type fixedValue;value uniform 0;}\n    ground{type zeroGradient;}\n    wing{type zeroGradient;}\n"+sym))
open(f"{d}/0/k","w").write(f("k","volScalarField","[0 2 -2 0 0 0 0]",k,
 f"    inlet{{type fixedValue;value uniform {k};}}\n    outlet{{type zeroGradient;}}\n    ground{{type kqRWallFunction;value uniform {k};}}\n    wing{{type kqRWallFunction;value uniform {k};}}\n"+sym))
open(f"{d}/0/omega","w").write(f("omega","volScalarField","[0 0 -1 0 0 0 0]",om,
 f"    inlet{{type fixedValue;value uniform {om};}}\n    outlet{{type zeroGradient;}}\n    ground{{type omegaWallFunction;value uniform {om};}}\n    wing{{type omegaWallFunction;value uniform {om};}}\n"+sym))
open(f"{d}/0/nut","w").write(f("nut","volScalarField","[0 2 -1 0 0 0 0]","0",
 "    inlet{type calculated;value uniform 0;}\n    outlet{type calculated;value uniform 0;}\n    ground{type nutkWallFunction;value uniform 0;}\n    wing{type nutkWallFunction;value uniform 0;}\n"+sym))
