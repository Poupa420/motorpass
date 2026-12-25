import FreeCAD as App, json, os
d=App.openDocument(os.environ["SRC"]); o=os.environ["OUT"]; r=[]
for i,x in enumerate(d.Objects):
    if hasattr(x,"Shape") and x.Shape.Solids and x.TypeId!="App::Part":
        f=f"{o}/p{i:03d}.stl"; x.Shape.exportStl(f) if False else None
        import MeshPart; MeshPart.meshFromShape(Shape=x.Shape,LinearDeflection=0.3,AngularDeflection=0.25).write(f)
        b=x.Shape.BoundBox; r.append(dict(f=f,label=x.Label,name=x.Name,bb=[b.XMin,b.YMin,b.ZMin,b.XMax,b.YMax,b.ZMax]))
json.dump(r,open(o+"/parts.json","w"),indent=0); print(len(r))
