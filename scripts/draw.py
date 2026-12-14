"""Render A4 landscape diagrams from JSON using the native Visio master shapes."""
from pathlib import Path
from copy import deepcopy
from zipfile import ZipFile
from lxml import etree as E
import json,sys
base=Path(__file__).resolve().parents[1]/'assets/base.vsdx'
page='visio/pages/page1.xml'
data=json.loads(Path(sys.argv[1]).read_text(encoding='utf8'))
out=Path(sys.argv[2])
assert out.resolve()!=base and data['nodes']
with ZipFile(base) as z:
    parts={n:z.read(n) for n in z.namelist()}
root=E.fromstring(parts[page])
sh=root.find('{*}Shapes')
links=root.find('{*}Connects')
box,line=sh[0],sh[3]
ends=list(links)[:2]
sh.clear()
links.clear()
def cells(obj,**values):
    for key,v in values.items():
        obj.find("{*}Cell[@N='%s']"%key).set('V',str(v))
def add(proto):
    s=deepcopy(proto)
    i=str(len(sh)+1)
    s.set('ID',i)
    for k in ['Name','NameU']:s.set(k,s.get(k)+'.'+i)
    sh.append(s)
    return s,i
ports={}
for name,label,x,y,w,h in data['nodes']:
    assert name not in ports and 0<=x<x+w<=297 and 0<=y<y+h<=210,name
    x,y,w,h=x/25.4,(210-y-h)/25.4,w/25.4,h/25.4
    s,i=add(box)
    cells(s,PinX=x+w/2,PinY=y+h/2,Width=w,Height=h,LocPinX=w/2,LocPinY=h/2)
    for row,(a,b) in zip(s.findall('.//{*}Row'),[(0,0),(w,0),(w,h),(0,h),(0,0)]):
        cells(row,X=a,Y=b)
    s.find('{*}Text').text=label
    ports[name]=(i,[(x+w/2,y),(x+w,y+h/2),(x+w/2,y+h),(x,y+h/2)])
for src,dst in data.get('edges',[]):
    a,P=ports[src]
    b,Q=ports[dst]
    u,v=min([(2,4),(4,2),(1,3),(3,1)],key=lambda t:sum((m-n)**2 for m,n in zip(P[t[0]-1],Q[t[1]-1])))
    x,y=P[u-1]
    X,Y=Q[v-1]
    dx,dy=X-x,Y-y
    assert (dx if u==2 else -dx if u==4 else -dy if u==1 else dy)>0,(src,dst)
    s,i=add(line)
    w,h=dx or 5/25.4,dy or 5/25.4
    cells(s,BeginX=x,BeginY=y,EndX=X,EndY=Y,PinX=(x+X)/2,PinY=(y+Y)/2,Width=w,Height=h,LocPinX=w/2,LocPinY=h/2,TxtPinX=w/2,TxtPinY=h/2)
    for k,d in [('Width','X'),('Height','Y')]:
        c=s.find("{*}Cell[@N='%s']"%k)
        c.set('F',f'GUARD(End{d}-Begin{d})' if (dx if d=='X' else dy) else 'GUARD(0.19685039370079DL)')
    for j,(prefix,trig,target,p) in enumerate([('Begin','Beg',a,u),('End','End',b,v)]):
        ref='Sheet.'+target+'!'
        for d in 'XY':
            s.find("{*}Cell[@N='%s']"%(prefix+d)).set('F',f'PAR(PNT({ref}Connections.X{p},{ref}Connections.Y{p}))')
        s.find("{*}Cell[@N='%sTrigger']"%trig).set('F',f'_XFTRIGGER({ref}EventXFMod)')
        c=deepcopy(ends[j])
        c.attrib.update(dict(FromSheet=i,ToSheet=target,ToCell=f'Connections.X{p}',ToPart=str(99+p)))
        links.append(c)
    cells(s.find(".//{*}Row[@N='TextPosition']"),X=w/2,Y=h/2,XDyn=w/2,YDyn=h/2)
    for row,(r,t) in zip(s.findall("{*}Section[@N='Geometry']/{*}Row"),[(0,0),(.5,0),(.5,1),(1,1)]):
        if u%2:r,t=t,r
        cells(row,X=(w-dx)/2+r*dx,Y=(h-dy)/2+t*dy)
parts[page]=E.tostring(root,encoding='UTF-8',xml_declaration=True)
with ZipFile(out,'w',8) as z:
    for n,b in parts.items():z.writestr(n,b)
with ZipFile(out) as z:
    assert z.testzip() is None
    for n in z.namelist():E.fromstring(z.read(n))
    assert len(links)==2*len(data.get('edges',[]))
print(len(ports),'nodes',len(links)//2,'edges')
