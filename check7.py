from pathlib import Path
import struct,hashlib,json
wd=Path(__file__).resolve().parent
from atlas7 import verify,digest
def sfo(data):
 assert data[:4]==b'\0PSF'
 keys,vals,n=struct.unpack_from('<III',data,8)
 d={}
 for i in range(n):
  k,kind,sz,cap,p=struct.unpack_from('<HHIII',data,20+i*16)
  key=data[keys+k:].split(b'\0')[0].decode()
  d[key]=data[vals+p:vals+p+sz].rstrip(b'\0') if kind==516 else data[vals+p:vals+p+sz]
 return d
def entry(d,code):
 n,=struct.unpack_from('>I',d,0x10)
 off,=struct.unpack_from('>I',d,0x18)
 for i in range(n):
  t,a,b=struct.unpack_from('>I12xII',d,off+32*i)
  if t==code:
   assert a+b<=len(d)
   return d[a:a+b]
 raise ValueError(hex(code))
def run():
 old=wd/'selector'
 new=wd/'confirm'
 a=sfo((old/'sce_sys/param.sfo').read_bytes());b=sfo((new/'sce_sys/param.sfo').read_bytes())
 print({k:(a.get(k),b.get(k))for k in set(a)|set(b)if a.get(k)!=b.get(k)})
 assert {k for k in set(a)|set(b)if a.get(k)!=b.get(k)}<={'PUBTOOLINFO'}
 assert b['APP_VER']==b'01.01' and b['TITLE_ID']==b'CUSA55994' and b['CATEGORY']==b'gp'
 assert b['CONTENT_ID']==b'UB1015-CUSA55994_00-0794935711060937'
 with (wd/'patch.pkg').open('rb')as f:h=f.read(262144)
 en=(old/'EN.bin').read_bytes()
 assert hashlib.sha256(h[:0xfe0]).digest()==h[0xfe0:0x1000]
 g=entry(h,128);e=entry(en,128)
 assert e[32:64]==g[320:352]!=bytes(32) and e[64:96]==g[384:416]!=bytes(32)
 assert entry(en,0x1001)==entry(h,0x1008)==(new/'sce_sys/app/playgo-chunk.dat').read_bytes()
 assert entry(h,0x1000)==(new/'sce_sys/param.sfo').read_bytes()
 assert (new/'sce_sys/changeinfo/changeinfo.xml').read_bytes()==(wd/'changeinfo.xml').read_bytes()
 def assets(folder):return {p.relative_to(folder).as_posix():digest(p)for p in folder.rglob('*') if p.is_file()}
 prev=assets(old/'Media');current=assets(new/'Media')
 assert current.keys()==prev.keys()and len(current)==10
 assert {k for k in current if current[k]!=prev[k]} <= {'Modules/Il2CppUserAssemblies.prx'}
 assert all(current[k]==v for k,v in assets(wd/'translated').items())
 assert current['Modules/Il2CppUserAssemblies.prx']=='7030e0d275f1647a937fcd37ee1a6c3b0b98ee41dbea2c95da733fb28990a48a'
 verify(new/'Media/sharedassets3.assets')
 print('01.01',b['CONTENT_ID'],'base and PlayGo OK, verified scenes, compass and localization. SHA-256',digest(wd/'patch.pkg'))
if __name__=='__main__':run()
