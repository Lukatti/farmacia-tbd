"""Conserva imágenes con sus leyendas y añade numeración al informe unificado."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import re
p=Path(__file__).resolve().parents[1]/'docs/fase4/informe_fase4.docx'
with ZipFile(p) as z:files={n:z.read(n) for n in z.namelist()}
d=files['word/document.xml'].decode()
def props(block,name,tag):
    if f'<w:{tag}' in block:return block
    start=re.search(fr'<w:{name}\b[^>]*>',block).group()
    return block.replace(start,start+f'<w:{tag}/>',1)
def paragraph(m):
    text=m.group()
    if '<w:drawing' in text or '<w:pict' in text:
        if '<w:pPr>' not in text:
            text=re.sub(r'(<w:p\b[^>]*>)',r'\1<w:pPr></w:pPr>',text,count=1)
        text=props(text,'pPr','keepNext')
    return text
d=re.sub(r'<w:p\b[^>]*>.*?</w:p>',paragraph,d,flags=re.S)
def table(m):
    count=0
    def row(r):
        nonlocal count
        text=r.group()
        if '<w:trPr>' not in text:text=re.sub(r'(<w:tr\b[^>]*>)',r'\1<w:trPr></w:trPr>',text,count=1)
        text=props(text,'trPr','cantSplit')
        if count==0:text=props(text,'trPr','tblHeader')
        count+=1
        return text
    block=m.group()
    if '<w:tblBorders>' not in block:
        border='<w:tblBorders>'+''.join(f'<w:{side} w:val="single" w:sz="4" w:color="8698A3"/>' for side in ('top','left','bottom','right','insideH','insideV'))+'</w:tblBorders>'
        block=block.replace('</w:tblPr>',border+'</w:tblPr>',1)
    return re.sub(r'<w:tr\b[^>]*>.*?</w:tr>',row,block,flags=re.S)
d=re.sub(r'<w:tbl\b[^>]*>.*?</w:tbl>',table,d,flags=re.S)
if 'rIdFase4UnifiedFooter' not in d:
    assert len(re.findall(r'<w:sectPr\b',d))==1
    d=re.sub(r'(<w:sectPr\b[^>]*>)',r'\1<w:footerReference w:type="default" r:id="rIdFase4UnifiedFooter"/>',d)
    if '<w:titlePg' not in d:d=d.replace('</w:sectPr>','<w:titlePg/></w:sectPr>')
    files['word/_rels/document.xml.rels']=files['word/_rels/document.xml.rels'].decode().replace('</Relationships>','<Relationship Id="rIdFase4UnifiedFooter" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer_unificado.xml"/></Relationships>').encode()
    files['[Content_Types].xml']=files['[Content_Types].xml'].decode().replace('</Types>','<Override PartName="/word/footer_unificado.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/></Types>').encode()
    files['word/footer_unificado.xml']='''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:sz w:val="20"/></w:rPr><w:t xml:space="preserve">Grupo 5 · Fase 4 | </w:t></w:r><w:fldSimple w:instr="PAGE"><w:r><w:t>1</w:t></w:r></w:fldSimple></w:p></w:ftr>'''.encode()
files['word/document.xml']=d.encode()
with ZipFile(p,'w',ZIP_DEFLATED) as z:
    for n,data in files.items():z.writestr(n,data)
print('Informe formateado con numeración continua.')
