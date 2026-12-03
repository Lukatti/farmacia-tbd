"""Hace portátil el DOCX exportado por LibreOffice desde HTML."""
from pathlib import Path
from urllib.parse import unquote, urlparse
import sys
import re
import xml.etree.ElementTree as ET
import zipfile

path = Path(sys.argv[1])
with zipfile.ZipFile(path) as source:
    files = {name: source.read(name) for name in source.namelist()}
rels_path = 'word/_rels/document.xml.rels'
rels = ET.fromstring(files[rels_path])
rels_text = files[rels_path].decode()
types_text = files['[Content_Types].xml'].decode()
types = ET.fromstring(files['[Content_Types].xml'])
types_ns = 'http://schemas.openxmlformats.org/package/2006/content-types'
extensions = {node.attrib.get('Extension') for node in types}
document = files['word/document.xml'].decode()
count = 0
for rel in rels:
    if not rel.attrib['Type'].endswith('/image') or rel.attrib.get('TargetMode') != 'External':
        continue
    image = Path(unquote(urlparse(rel.attrib['Target']).path))
    assert image.is_file(), image
    count += 1
    name = f'media/image{count}{image.suffix}'
    files['word/' + name] = image.read_bytes()
    rel.set('Target', name)
    del rel.attrib['TargetMode']
    pattern = r'<Relationship\b[^>]*\bId="' + re.escape(rel.attrib['Id']) + r'"[^>]*/>'
    original = re.search(pattern, rels_text).group(0)
    updated = re.sub(r'Target="[^"]*"', f'Target="{name}"', original)
    updated = updated.replace(' TargetMode="External"', '')
    rels_text = rels_text.replace(original, updated)
    document = document.replace(f'r:link="{rel.attrib["Id"]}"', f'r:embed="{rel.attrib["Id"]}"')
    extension = image.suffix[1:]
    if extension not in extensions:
        ET.SubElement(types, f'{{{types_ns}}}Default', Extension=extension,
                      ContentType={'png': 'image/png', 'svg': 'image/svg+xml'}[extension])
        extensions.add(extension)
        content_type = {'png': 'image/png', 'svg': 'image/svg+xml'}[extension]
        types_text = types_text.replace('</Types>', f'<Default Extension="{extension}" ContentType="{content_type}"/></Types>')
files[rels_path] = rels_text.encode()
files['[Content_Types].xml'] = types_text.encode()
files['word/document.xml'] = document.encode()
with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as target:
    for name, data in files.items():
        target.writestr(name, data)
print(f'{count} imágenes incrustadas en {path}')
