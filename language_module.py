import struct,sys,hashlib,json
from pathlib import Path
work=Path(__file__).resolve().parent
def elf(path):
 b=path.read_bytes()
 assert b[:6]==b'\x7fELF\x02\x01'
 off,=struct.unpack_from('<Q',b,40);step,n,ni=struct.unpack_from('<HHH',b,58)
 sh=[struct.unpack_from('<IIQQQQIIQQ',b,off+j*step) for j in range(n)]
 def sect(i):
  h=sh[i]
  return b[h[4]:h[4]+h[5]]
 def s(i,k):return sect(i)[k:].split(b'\0',1)[0].decode()
 names={s(ni,x[0]):i for i,x in enumerate(sh)}
 z=names['.symtab']
 sym={s(sh[z][6],k):v for k,tt,oo,j,v,num in struct.iter_unpack('<IBBHQQ',sect(z)) if k}
 t=names['.localization']
 assert all(not(x[2]&2) or i==t or not x[5] for i,x in enumerate(sh))
 assert all(j>0 for k,j in sym.items() if not k.endswith('.c'))
 return sh[t][3],sect(t),sym
base,code,sym=elf(work/'locale.elf')
sites={
 0x1b95e6c:('panCompass','e80fb1b102',0xe8),
 0x46c2b5f:('drawText','41ff95d8050000',0xe8),
 0x46c393e:('measureW','e8fdf2d8ff',0xe8),
 0x46c3ae8:('measureH','e863f4d8ff',0xe8),
 0x1b68660:('writeDialog','4d85ff0f8481010000',0xe9),
 0x1b7f62f:('readRow','837858000f84c1000000',0xe9),
 0x1b7f918:('moveLeft','c5fa104024',0xe9),
 0x1b7fa71:('moveRight','c5fa104024',0xe9),
}
origin=0x24050
def module():
 b=bytearray((work/'selector/Media/Modules/Il2CppUserAssemblies.prx').read_bytes())
 assert hashlib.sha256(b).hexdigest()=='7030e0d275f1647a937fcd37ee1a6c3b0b98ee41dbea2c95da733fb28990a48a'
 assert base==0x1a88700
 b[origin+base:origin+0x1ab1128]=bytes(0x1ab1128-base)
 for pos,(_,hexdata,op) in sites.items():b[origin+pos:origin+pos+len(hexdata)//2]=bytes.fromhex(hexdata)
 assert hashlib.sha256(b).hexdigest()=='b9400bc64f87b7d17fb07f6059da3bd3139c8bc17fa6e0cd500a88af98ce9521'
 assert 0x18089f4+12+8*struct.unpack_from('<I',b,origin+0x18089f4+8)[0]<base
 assert base+len(code)<=0x1ab1128
 assert not any(b[origin+base:origin+base+len(code)])
 b[origin+base:origin+base+len(code)]=code
 for pos,(name,hexdata,op) in sites.items():
  orig=bytes.fromhex(hexdata)
  assert b[origin+pos:origin+pos+len(orig)]==orig
  out=struct.pack('<Bi',op,sym[name]-pos-5)+b'\x90'*(len(orig)-5)
  b[origin+pos:origin+pos+len(orig)]=out
 return b
if __name__=='__main__':
 mod=module()
 out=work/'translated/Modules/Il2CppUserAssemblies.prx'
 out.parent.mkdir(exist_ok=True,parents=True)
 with out.open('xb')as f:f.write(mod)
 print(len(code),hashlib.sha256(mod).hexdigest())
