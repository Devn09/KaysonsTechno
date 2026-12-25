"""python3 -I tess.py in.step out.npz deviation angle : every solid with its bounding box"""
import sys, numpy as np
from OCP.STEPControl import STEPControl_Reader
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import *
from OCP.TopoDS import TopoDS
from OCP.TopLoc import TopLoc_Location
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRep import BRep_Tool
r=STEPControl_Reader(); r.ReadFile(sys.argv[1]); r.TransferRoots(); s=r.OneShape()
BRepMesh_IncrementalMesh(s,float(sys.argv[3]),False,float(sys.argv[4]),True)
e=TopExp_Explorer(s,TopAbs_SOLID); i=0; out={}
while e.More():
    P=[];N=[];T=[];off=0;miss=0;F=[];fi=0
    f=TopExp_Explorer(e.Current(),TopAbs_FACE)
    while f.More():
        fc=TopoDS.Face(f.Current()) if hasattr(TopoDS,"Face") else TopoDS.Face_s(f.Current()); loc=TopLoc_Location(); t=BRep_Tool.Triangulation_s(fc,loc)
        if t is None: miss+=1; f.Next(); continue
        tr=loc.Transformation(); rev=fc.Orientation()==TopAbs_REVERSED
        if not t.HasNormals(): t.ComputeNormals()
        sg=-1 if rev else 1
        for k in range(1,t.NbNodes()+1):
            p=t.Node(k).Transformed(tr); P.append((p.X(),p.Y(),p.Z())); n=t.Normal(k).Transformed(tr); N.append((n.X()*sg,n.Y()*sg,n.Z()*sg))
        for k in range(1,t.NbTriangles()+1):
            tt=t.Triangle(k); a,b,c=tt.Value(1),tt.Value(2),tt.Value(3)
            if rev: b,c=c,b
            T.append((a-1+off,b-1+off,c-1+off)); F.append(fi)
        off+=t.NbNodes(); fi+=1; f.Next()
    P,N,T=np.array(P,np.float32),np.array(N,np.float32),np.array(T,np.int32)
    print(i,P.min(0).round(1),P.max(0).round(1),"tris",len(T),"missing faces",miss,"of",fi+miss)
    out[f"{i}_P"],out[f"{i}_N"],out[f"{i}_T"],out[f"{i}_F"]=P,N,T,np.array(F,np.int32); i+=1; e.Next()
np.savez(sys.argv[2],**out)
