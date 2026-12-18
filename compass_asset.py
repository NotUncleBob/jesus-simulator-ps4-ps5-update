"""Genera sharedassets3.assets sobre la base inglesa y comprueba todos los objetos."""
import struct, mmap, hashlib, json
from pathlib import Path
if not __debug__:raise SystemExit('No -O')
wd=Path(__file__).resolve().parent
fn='sharedassets3.assets'

def parse(d):
 assert struct.unpack_from('>I',d,8)[0]==22 and d[16]==0
 size,base=struct.unpack_from('>QQ',d,24)
 assert len(d)==size and d[48:60]==b'6000.1.15f1\x00' and d[64]==0
 count,=struct.unpack_from('<I',d,65)
 pos=69
 types=[]
 for i in range(count):
  typ,=struct.unpack_from('<i',d,pos)
  types.append(typ)
  pos+=23+(16 if typ==114 else 0)
 n,=struct.unpack_from('<I',d,pos)
 pos=(pos+7)&~3
 assert n<500000 and pos+24*n<base,(n,pos)
 rows=[]
 for i in range(n):
  pid,off,sz,t=struct.unpack_from('<qQIi',d,pos)
  rows.append((base+off,sz,pid,pos,types[t]))
  pos+=24
 return base,sorted(rows)

def digest(f):
 with f.open('rb')as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
