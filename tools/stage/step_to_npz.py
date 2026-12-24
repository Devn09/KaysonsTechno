"""Tessellates a STEP file into the .npz the model builder reads.  python3 -I step_to_npz.py in.step out.npz deviation angle
Needs: pip install cadquery-ocp"""
import sys
import numpy as np
from OCP.STEPControl import STEPControl_Reader
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import *
from OCP.TopoDS import TopoDS
from OCP.TopLoc import TopLoc_Location
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomLProp import GeomLProp_SLProps
from OCP.gp import gp_Pnt
r=STEPControl_Reader(); r.ReadFile(sys.argv[1]); r.TransferRoots(); s=r.OneShape()
BRepMesh_IncrementalMesh(s, float(sys.argv[3]), False, float(sys.argv[4]), True)
e=TopExp_Explorer(s,TopAbs_SOLID); i=0; out={}
while e.More():
    P=[];N=[];T=[]; off=0; miss=0
    f=TopExp_Explorer(e.Current(),TopAbs_FACE)
    while f.More():
        fc=TopoDS.Face(f.Current()) if hasattr(TopoDS,"Face") else TopoDS.Face_s(f.Current()); loc=TopLoc_Location(); t=BRep_Tool.Triangulation_s(fc,loc)
        if t is None: miss+=1; f.Next(); continue
        tr=loc.Transformation(); rev=fc.Orientation()==TopAbs_REVERSED
        t.ComputeNormals() if not t.HasNormals() else None
        for k in range(1,t.NbNodes()+1):
            p=t.Node(k).Transformed(tr); P.append((p.X(),p.Y(),p.Z())); n=t.Normal(k).Transformed(tr); sg=-1 if rev else 1; N.append((n.X()*sg,n.Y()*sg,n.Z()*sg))
        for k in range(1,t.NbTriangles()+1):
            tt=t.Triangle(k); a,b,c=tt.Value(1),tt.Value(2),tt.Value(3)
            if rev: b,c=c,b
            T.append((a-1+off,b-1+off,c-1+off))
        off+=t.NbNodes(); f.Next()
    P,N,T=np.array(P),np.array(N),np.array(T)
    fn=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); vol=(P[T[:,0]]*fn).sum()/6; agree=((fn*N[T].mean(1)).sum(1)>0).mean()
    print(i+1,P.min(0).round(2),P.max(0).round(2),"vol",vol.round(0),"tris",len(T),"missing",miss,"normals ok",round(agree,3))
    out[f"{i}_P"],out[f"{i}_N"],out[f"{i}_T"]=P,N,T; i+=1; e.Next()
np.savez(sys.argv[2],**out)
