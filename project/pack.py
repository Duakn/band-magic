from pathlib import Path
import struct,io,hashlib
from PIL import Image
P=Path(__file__).parent
base=(P.parent/'winter_retro.face').read_bytes()
u=lambda b,o:struct.unpack_from('<I',b,o)[0]
pack=lambda v:struct.pack('<I',v)
files={}
for a in (P/'art').glob('*.png'):files['lua/'+a.name]=a.read_bytes()
assets=sorted(x[4:] for x in files if x not in ('lua/icon.png','lua/logo.png'))
files['lua/main.lua']=(P/'main.lua').read_text().replace('__ASSETS__','{ '+', '.join('"'+x+'"' for x in assets)+' }').encode()
for n in ['bandmagic.elf']:files['lua/'+n]=(P/'build'/n).read_bytes()
files['lua/license_m0tral.txt']=(P.parent/'platform/LICENSE').read_bytes()
rows=sorted(files.items());endtable=0x110+len(rows)*16
head=bytearray(base[:0x110]);ident=b'167299846';title=b'Band Magic Installer'
head[0x28:0x68]=ident+bytes(64-len(ident));head[0x68:0xa8]=title+bytes(64-len(title))
for off,val in [(0xd8,len(rows)),(0xe4,endtable),(0xec,endtable),(0xf4,endtable),(0xfc,endtable),(0x108,endtable)]:struct.pack_into('<I',head,off,val)
table=bytearray();data=bytearray();offset=endtable+16
mi=[i for i,(n,_) in enumerate(rows) if n=='lua/main.lua'][0]
for i,(n,b) in enumerate(rows):
 name=n.encode();rec=pack((len(name)<<24)|len(b))+bytes(16)+name+b
 table+=struct.pack('<4I',0x05000000+i,0,offset+len(data),len(rec));data+=rec;data+=bytes((-len(data))%4)
end=offset+len(data)
for o in (0x20,0xac):struct.pack_into('<I',head,o,end)
preview=Image.open(P/'Band-Magic-preview.png').convert('RGBA')
tail=struct.pack('<IHHI',0,336,480,336*480*4)+preview.tobytes('raw','BGRA')
out=P/'Band-Magic-v1-MiBand10Pro-3.201.026.face'
out.write_bytes(head+table+struct.pack('<4I',0x05000000+mi,0,0,0)+data+tail)
b=out.read_bytes();assert len(b)-645132==u(b,0x20)==u(b,0xac);parsed={}
for j in range(0x110,u(b,0x108),16):
 o=u(b,j+8);size=u(b,j+12);h=u(b,o);L=h>>24;n=h&0xffffff
 assert size==20+L+n and b[o+4:o+20]==bytes(16) and o%4==0
 name=b[o+20:o+20+L].decode();parsed[name]=b[o+20+L:o+size]
assert parsed==files
for k,v in parsed.items():
 if k.endswith('.png'):Image.open(io.BytesIO(v)).verify()
assert u(b,endtable)==0x05000000+mi
assert all(files['lua/'+x][:4]==b'\x7fELF' for x in ['bandmagic.elf'])
print(out.name,len(b),'bytes',len(parsed),'resources',hashlib.sha256(b).hexdigest())
