"""Fija tablas al ancho imprimible y reserva espacio real para los gráficos."""
from pathlib import Path
import sys
import zipfile
import xml.etree.ElementTree as ET
p=Path(sys.argv[1]); ns='http://schemas.openxmlformats.org/wordprocessingml/2006/main'; W='{'+ns+'}'
with zipfile.ZipFile(p) as z: files={n:z.read(n) for n in z.namelist()}
# Preserve namespace prefixes used in markup-compatibility attributes.
from io import BytesIO
for prefix,uri in ET.iterparse(BytesIO(files['word/document.xml']),events=['start-ns']):
    if prefix!='xml': ET.register_namespace(prefix,uri)
root=ET.fromstring(files['word/document.xml']); body=root.find(W+'body')
sect=root.find('.//'+W+'sectPr'); size=sect.find(W+'pgSz'); margins=sect.find(W+'pgMar')
width=int(size.get(W+'w'))-int(margins.get(W+'left'))-int(margins.get(W+'right'))
def element(parent,tag,**attrs):
    node=ET.SubElement(parent,W+tag)
    for k,v in attrs.items():node.set(W+k,str(v))
    return node
for para in list(body):
    if para.tag==W+'p' and ''.join(para.itertext()).startswith('INSERTAR AQUÍ EL MODELO'):
        table=ET.Element(W+'tbl'); props=element(table,'tblPr')
        borders=element(props,'tblBorders')
        for side in ['top','left','bottom','right']:element(borders,side,val='dashed',sz=8,color='8497A0')
        row=element(table,'tr'); rp=element(row,'trPr');element(rp,'trHeight',val=4200,hRule='atLeast')
        cell=element(row,'tc'); cell.append(para)
        index=list(body).index(para);body.remove(para);body.insert(index,table)
for table in root.iter(W+'tbl'):
    rows=table.findall(W+'tr'); n=max(len(r.findall(W+'tc')) for r in rows)
    props=table.find(W+'tblPr')
    if props is None:props=ET.Element(W+'tblPr');table.insert(0,props)
    for tag in ['tblW','tblLayout','tblInd']:
        for node in props.findall(W+tag):props.remove(node)
    element(props,'tblW',w=width,type='dxa');element(props,'tblLayout',type='fixed');element(props,'tblInd',w=0,type='dxa')
    grid=table.find(W+'tblGrid')
    if grid is not None:table.remove(grid)
    grid=ET.Element(W+'tblGrid');table.insert(1,grid)
    widths=[width//n]*n;widths[-1]+=width-sum(widths)
    for v in widths:element(grid,'gridCol',w=v)
    for row in rows:
        for i,cell in enumerate(row.findall(W+'tc')):
            cp=cell.find(W+'tcPr')
            if cp is None:cp=ET.Element(W+'tcPr');cell.insert(0,cp)
            for node in cp.findall(W+'tcW'):cp.remove(node)
            element(cp,'tcW',w=widths[min(i,n-1)],type='dxa')
files['word/document.xml']=ET.tostring(root,encoding='utf-8',xml_declaration=True)
with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED) as z:
    for n,data in files.items():z.writestr(n,data)
print('Tablas ajustadas al ancho de página y dos espacios gráficos reservados.')
