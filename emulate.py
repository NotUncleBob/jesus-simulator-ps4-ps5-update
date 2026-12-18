"""Ejecuta las rutas x86-64 del selector. Simula solo las llamadas al motor externo."""
import sys,struct,json
from pathlib import Path
wd=Path(__file__).resolve().parent
sys.path.insert(0,str(wd/'devtools'))
from unicorn import *
from unicorn.x86_const import *
from language_module import *
data=module()
from catalog import read_languages
catalog=read_languages()
def le(n):return struct.pack('<Q',n)
key='JesusSimulator.CUSA55994.TextLocale'
sentinel=0x1010
class Test:
 def __init__(self,prefs):
  self.prefs=prefs
  self.saved=0;self.dirty=0
  self.bar=0x700c000; self.canvas=0x700b000; self.refs=0x700d000
  self.inLevel=False; self.reads=0; self.uvWrites=0
  self.uc=u=Uc(UC_ARCH_X86,UC_MODE_64)
  u.mem_map(0,0x5000000)
  u.mem_write(base,bytes(data[origin+base:origin+base+len(code)]))
  for off,(nm,h,b) in sites.items():
   u.mem_write(off,bytes(data[origin+off:origin+off+len(bytes.fromhex(h))]))
  u.mem_map(0x7000000,0x1000000)
  self.here=0x7010000
  self.stack=0x7ff0000
  self.settings=0x7002000
  self.nav=0x7003000
  self.obj=0x7004000
  self.vtable=0x7005000
  u.mem_write(self.vtable+0x5d8,le(0x46c1ba0))
  u.mem_write(0x46c1ba0,bytes(data[origin+0x46c1ba0:origin+0x46c1ba0+8]))
  u.mem_write(self.settings+0x58,le(self.obj))
  u.mem_write(0x7006000+24,le(2)+le(self.obj)+le(self.obj+100))
  u.mem_write(self.canvas+0x28,le(self.refs))
  u.mem_write(self.refs+0x18,le(self.bar))
  u.mem_write(self.bar+0xe0,struct.pack('<4f',0,0,1,1))
  for nm in ['NavigationCanvas','IsLive','SetCompassUV','NewString','ReadPref','WritePref','SavePrefs','RuntimeType','FindObjects','Dirty','OrigWidth','OrigHeight']:
   u.mem_write(sym[nm],b'\xc3')
   u.hook_add(UC_HOOK_CODE,self.unity,nm,begin=sym[nm],end=sym[nm])
  for nm in ['Resume','Vibration','CameraLeft','CameraRight','NoDialog','DialogContinue','TestLeft']:
   u.hook_add(UC_HOOK_CODE,self.stop,nm,begin=sym[nm],end=sym[nm])
 def stop(self,u,pc,n,name):
  self.last=name;u.emu_stop()
 def alloc(self,n):
  assert 0<=n<3200
  z=self.here;self.here+=(2*n+48)&~15
  assert self.here<self.stack-0x10000
  self.uc.mem_write(z+16,struct.pack('<I',n))
  return z
 def string(self,s):
  z=self.alloc(len(s));self.uc.mem_write(z+20,s.encode('utf-16le'));return z
 def read(self,z):
  if not z:return None
  n=int.from_bytes(self.uc.mem_read(z+16,4),'little')
  assert n<3200
  return self.uc.mem_read(z+20,n*2).decode('utf-16le')
 def unity(self,u,pc,n,name):
  a,b=u.reg_read(UC_X86_REG_RDI),u.reg_read(UC_X86_REG_RSI)
  assert u.reg_read(UC_X86_REG_RSP)%16==8,(name,u.reg_read(UC_X86_REG_RSP))
  ret=0
  if name=='NewString':ret=self.alloc(a)
  if name in ('ReadPref','WritePref'):assert self.read(a)==key
  if name=='ReadPref':ret=self.string(self.prefs.get(key,''));self.reads+=1
  if name=='NavigationCanvas':ret=self.canvas if self.inLevel else 0
  if name=='IsLive':ret=int(a in (self.canvas,self.bar) and self.inLevel)
  if name=='SetCompassUV':
   assert self.inLevel and a==self.bar and b==0
   u.mem_write(a+0xe0,le(u.reg_read(UC_X86_REG_XMM0)&0xffffffffffffffff)+le(u.reg_read(UC_X86_REG_XMM1)&0xffffffffffffffff))
   self.uvWrites+=1
  if name=='WritePref':self.prefs[key]=self.read(b);ret=1
  if name=='SavePrefs':self.saved+=1
  if name=='RuntimeType':assert a==self.obj;ret=0x700a000
  if name=='FindObjects':assert a==0x700a000 and not b;ret=0x7006000
  if name=='Dirty':assert a in (self.obj,self.obj+100);self.dirty+=1
  if name in ('OrigWidth','OrigHeight'):ret=b
  u.reg_write(UC_X86_REG_RAX,ret)
 def call(self,pc,stop,args,stack):
  u=self.uc;self.last=None
  for k,v in args.items():u.reg_write(globals()['UC_X86_REG_'+k],v)
  u.reg_write(UC_X86_REG_RSP,stack)
  u.emu_start(pc,stop,count=1200000)
  if self.last is None:assert u.reg_read(UC_X86_REG_RIP)==stop,(hex(pc),hex(u.reg_read(UC_X86_REG_RIP)))
  assert u.reg_read(UC_X86_REG_RSP)==stack
  return u.reg_read(UC_X86_REG_RAX)
 def show(self,x,pc=0x46c2b5f):
  s=self.string(x)
  self.uc.mem_write(self.obj+0xe0,le(s))
  ret=self.call(pc,pc+5,dict(R13=self.vtable,RDI=self.obj,RSI=s),self.stack)
  assert self.read(s)==x
  return self.read(ret)
 def dialog(self,x,sender):
  self.call(0x1b68660,sentinel,dict(R15=self.string(x),R14=self.string(sender)),self.stack)
  assert self.last=='DialogContinue'
  return self.read(self.uc.reg_read(UC_X86_REG_R15)),self.read(self.uc.reg_read(UC_X86_REG_R14))
 def row(self,index,button):
  self.uc.mem_write(self.nav+0x58,le(index))
  self.call(0x1b7f62f,sentinel,dict(RAX=self.nav,RBX=self.settings,RBP=self.stack+32),self.stack)
  if index==0:assert self.last=='Vibration';return
  assert self.last=='TestLeft'
  pc=0x1b7f918 if button=='Left' else 0x1b7fa71
  if index==1:
   # La instrucción AVX original queda idéntica en ambas rutas de cámara.
   a=sym['move'+button]
   j=bytes(self.uc.mem_read(a,28)).index(bytes.fromhex('c5fa104024'))
   self.call(pc,a+j,dict(RAX=self.obj),self.stack)
   assert self.last is None
   return
  self.call(pc,sentinel,dict(RAX=self.obj),self.stack)
  assert self.last=='Resume'

def uv(t):
 return struct.unpack('<4f',t.uc.mem_read(t.bar+0xe0,16))
def pan(t,degree,y):
 v=struct.pack('<4f',degree/360.-.5,0,1,1)
 regs=dict(RDI=t.bar,RSI=0,XMM0=int.from_bytes(v[:8],'little'),XMM1=int.from_bytes(v[8:],'little'))
 t.call(0x1b95e6c,0x1b95e71,regs,t.stack)
 assert uv(t)==(struct.unpack_from('<f',v)[0],y,1.,.25),(degree,uv(t))
def expect(x,lang):
 if lang=='en' and x['en']=='John 1:1-2':return 'John 2:1-2'
 return x[lang]
langs=['en','es-419','pt-BR','fr','de','pl','it']
ys=[.25,0,.5,0,.75,.25,0]
print('Module bytes',len(code),'free',0x1ab1128-base-len(code))
assert Test({}).show('NEW GAME')=='JUEGO NUEVO'
assert Test({key:'invalid'}).show('English')=='Español latino'
for i,lang in enumerate(langs):
 t=Test({key:lang,'other':'keep'})
 t.row(0,'Left');t.row(1,'Left');t.row(1,'Right')
 assert not t.saved and t.prefs=={key:lang,'other':'keep'}
 for row in catalog:
  x=row['en'];want=expect(row,lang)
  assert t.show(x)==want,(row['id'],lang,x,want,t.show(x))
  line,name=t.dialog(x,'Mary')
  assert line==want and name==catalog[69][lang],(x,line,name)
  if t.show(line)!=want:raise AssertionError((lang,row['id'],line,t.show(line)))
 for site in (0x46c393e,0x46c3ae8):
  for row in (catalog[7],catalog[327],catalog[603],catalog[604]):
   assert t.show(row['en'],site)==expect(row,lang)
 for s in ('','123','17/20','Unknown string','<color=green>test</color>','Языки','测试'):
  assert t.show(s)==s
 assert t.show('Talk to Jesus (1/3)')==catalog[492][lang]+' (1/3)'
 for action,delta in [('Right',1),('Left',-1)]:
  t=Test({key:lang,'other':'keep'});t.inLevel=True
  for degree in range(361):pan(t,degree,ys[i])
  assert t.reads==1 and t.uvWrites==361
  old=uv(t)
  t.row(2,action);n=(i+delta)%7
  assert t.dirty==2 and t.saved==1 and t.prefs=={key:langs[n],'other':'keep'}
  assert uv(t)==(old[0],ys[n],old[2],.25)
  assert t.show('English')==catalog[604][langs[n]]
  reads=t.reads
  for degree in range(361):pan(t,degree,ys[n])
  assert t.reads==reads
  resumed=Test(t.prefs.copy());resumed.inLevel=True
  pan(resumed,195,ys[n]);assert resumed.reads==1
  assert resumed.show('OPTIONS')==catalog[7][langs[n]]
 print(lang,'607 lookup, dialog, redisplay, measurement, navigation and persistence OK',flush=True)
print('Seven languages, 14 transitions, 10108 angles, 14 simulated reloads OK')
