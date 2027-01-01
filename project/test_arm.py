from pathlib import Path
import struct,time
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE
from unicorn.arm_const import *
P=Path(__file__).parent
U=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
U.reg_write(UC_ARM_REG_C1_C0_2,0xf00000)
U.reg_write(UC_ARM_REG_FPEXC,0x40000000)
B=0x21000000; STACK=0x200f0000;STOP=0x23000000;NPC=0x22000000
for base,size in [(0x20000000,0x200000),(0x3c26f000,0x41000),(B,0x100000),(NPC,0x100000),(STOP,0x1000),(0x2c000000,0xb00000)]:U.mem_map(base,size)
def w(a,v):U.mem_write(a,struct.pack('<I',v&0xffffffff))
def r(a):return struct.unpack('<I',U.mem_read(a,4))[0]
def s(a):
 b=bytearray()
 while len(b)<2000:
  x=U.mem_read(a+len(b),1)[0]
  if not x:return b.decode()
  b.append(x)
 raise RuntimeError('bad str')
with (P/'build/bandmagic.elf').open('rb') as f:
 e=ELFFile(f);symtab=e.get_section_by_name('.symtab')
 addrs={}
 for i,sec in enumerate(e.iter_sections()):
  if sec['sh_flags']&2:
   addrs[i]=B+sec['sh_addr']
   if sec['sh_type']!='SHT_NOBITS':U.mem_write(addrs[i],sec.data())
 def symaddr(sym):return addrs[sym['st_shndx']]+sym['st_value'] if isinstance(sym['st_shndx'],int) else sym['st_value']
 syms={x.name:symaddr(x) for x in symtab.iter_symbols() if x.name and isinstance(x['st_shndx'],int)}
 for sec in e.iter_sections():
  if sec['sh_type']!='SHT_REL':continue
  for rel in sec.iter_relocations():
   P0=addrs[sec['sh_info']]+rel['r_offset'];S=symaddr(symtab.get_symbol(rel['r_info_sym']));typ=rel['r_info_type']
   if typ in (2,38):w(P0,r(P0)+S)
   elif typ==10:
    h1,h2=struct.unpack('<HH',U.mem_read(P0,4));ss=(h1>>10)&1;j1=(h2>>13)&1;j2=(h2>>11)&1;i1=1^(j1^ss);i2=1^(j2^ss)
    A=(ss<<24)|(i1<<23)|(i2<<22)|((h1&0x3ff)<<12)|((h2&0x7ff)<<1)
    if ss:A-=1<<25
    off=((S&~1)+A-P0)&0x1ffffff
    ss=(off>>24)&1;i1=(off>>23)&1;i2=(off>>22)&1;j1=1^(i1^ss);j2=1^(i2^ss)
    U.mem_write(P0,struct.pack('<HH',(h1&0xf800)|(ss<<10)|((off>>12)&0x3ff),(h2&0xd000)|(j1<<13)|(j2<<11)|((off>>1)&0x7ff)))
   else:raise AssertionError(typ)
# simulated firmware LVGL and registration, not a replacement for real device.
point=[0,0];objects={};timers={};handle=NPC+0x100;registered={};data={};logs=[];files={};fds={};vibrations=[];simulate_write_failure=False
def alloc(): 
 global handle
 h=handle;handle+=0x20;return h
defs={
 0x2C557CF0:'indev',0x2C5583C0:'point',0x2C158234:'file_open',0x2C157D4C:'file_read',0x2C1580CC:'file_write',0x2C1582FC:'file_close',0x2C452008:'vibrate',0x2C558C38:'scroll_y',
 0x2C559B28:'label',0x2C558FC0:'text',0x2C5599A0:'style',0x2C558560:'obj',0x2C5587A0:'image',0x2C558EE0:'size',0x2C5593B0:'align',
 0x2C557DD0:'src',0x2C557DF0:'event',0x2C559B38:'clear',0x2C557C98:'flag',
 0x2C5594B8:'style',0x2C5594A0:'style',0x2C558750:'style',0x2C5591C8:'style',0x2C557C40:'style',0x2C559470:'style',
 0x2C558070:'userdata',0x2C558208:'timer',0x2C558330:'delete',
 0x2C443134:'font_create',0x2C558610:'font_set',0x2C44A650:'style_font',0x2C5591F8:'style',0x2C7DC42C:'count',0x2C7DC534:'group',0x2C558F00:'head',0x2C559358:'next',0x2C7F7A94:'send',0x2C7E4F10:'subscribe',0x2C7E4F3C:'unsubscribe',0x2C7AB19C:'lookup',0x2C48C3E4:'launcher',0x2C1BEAB8:'log',0x2C000100:'install'}
w(0x200B72E0,0x2C000101)
groups=[];messages={};sent=[];fonts={}
def hash(s):
 h=5381
 for b in s.encode():h=(h*33+b)&0xffffffff
 return h&0x7fffffff
def strput(addr,string):
 U.mem_write(addr,string.encode()+b'\0');return addr
def add(id,pack,title,source,body,android=True):
 i=len(groups);g=0x3c270000+i*0x1000;m=g+0x100
 lo=hash(pack)|((id&1)<<31);hi=(id>>1)|((1 if android else 0)<<31)
 U.mem_write(m,struct.pack('<IIIIIIIIIII',lo,hi,1,strput(g+0x400,source),strput(g+0x300,title),strput(g+0x500,body),0,0,0,0,strput(g+0x800,'0|'+pack+'|'+str(id))))
 groups.append(g);messages[g]=[m]
 return g,m
add(123456789,'org.telegram.messenger','Иван','Telegram','Привет!')
add(123456790,'com.whatsapp','Катя','WhatsApp','Как дела?')
w(0x20100b9c,0x2007f000)
def hook(uc,addr,size,user):
 if addr==STOP:uc.emu_stop();return
 if addr not in defs:return
 name=defs[addr];regs=[uc.reg_read(x) for x in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3)]
 a,b,c,d=regs;ret=0
 if name=='indev':ret=0x200e0000
 elif name=='point':assert a==0x200e0000;uc.mem_write(b,struct.pack('<ii',*point))
 elif name=='file_open':
  path=s(a);assert path in ('/data/com.dot.bandlink.templates0','/data/com.dot.bandlink.templates1')
  if b==1 and path not in files:ret=0xffffffff
  else:
   assert b in (1,6);fd=50+len(fds);fds[fd]=[path,0,b];files.setdefault(path,bytearray());ret=fd
 elif name=='file_read':
  path,off,mode=fds[a];assert mode==1;buf=files[path][off:off+c];U.mem_write(b,bytes(buf));fds[a][1]+=len(buf);ret=len(buf)
 elif name=='file_write':
  path,off,mode=fds[a];assert mode==6
  if simulate_write_failure:ret=0xffffffff
  else:
   buf=bytes(U.mem_read(b,c));f=files[path]
   if len(f)<off+c:f.extend(bytes(off+c-len(f)))
   f[off:off+c]=buf;fds[a][1]+=c;ret=c
 elif name=='file_close':del fds[a]
 elif name=='vibrate':assert a==20;vibrations.append(a)
 elif name=='scroll_y':assert a in objects and c in (0,1);objects[a]['scroll_y']=b
 elif name in ('obj','image','label'):
  ret=alloc();objects[ret]={'flags':0,'kind':name,'parent':a}
 elif name=='font_create':
  assert a in (0,2) and b in (20,24,26,42) and c==0;ret=0x200e0000+b*0x100;fonts[ret]=(a,b)
 elif name=='style_font':raise AssertionError('Unexpected fallback')
 elif name=='font_set':
  assert b in fonts and c==0;objects[a]['font']=b
 elif name=='size':objects[a]['size']=(b,c)
 elif name=='align':objects[a]['xy']=(c,d)
 elif name=='src':
  path=s(b);assert path.startswith('/data/com.dot.bandmagic_art/'),path
  assert (P/'art'/path.split('/')[-1]).exists(),path
  objects[a]['path']=path.split('/')[-1]
 elif name=='event':objects[a].setdefault('events',{})[c]=(b,d)
 elif name=='text':objects[a]['text']=s(b)
 elif name=='flag':objects[a]['flags']|=b
 elif name=='clear':objects[a]['flags']&=~b
 elif name=='userdata':ret=data[a]
 elif name=='timer':ret=alloc();timers[ret]=(a,b,c)
 elif name=='delete':assert a in timers;del timers[a]
 elif name=='lookup':ret=1 if registered else 0
 elif name=='install':
  assert c==1;registered['app']=a;registered['page']=r(b);assert s(r(a+8))=='com.dot.bandmagic'
 elif name=='launcher':assert a==0xd7;registered['launcher']=True
 elif name=='log':logs.append(s(b))
 elif name=='count':ret=len(groups)
 elif name=='group':ret=messages[groups[a]][0] if a<len(groups) else 0
 elif name=='head':ret=groups[0] if a==0x200B758C and groups else messages.get(a,[0])[0]
 elif name=='next':
  seq=groups if a==0x200B758C else messages[a]
  ind=seq.index(b)+1;ret=seq[ind] if ind<len(seq) else 0
 elif name=='subscribe':
  assert a==7 and b==0 and c==syms['received'] and d==0;registered['callback']=c;ret=0x2007f080
 elif name=='unsubscribe':assert a==0x2007f080;registered.pop('callback');ret=0
 elif name=='send':
  assert a==0x2007f000 and b==10
  sp=uc.reg_read(UC_ARM_REG_SP);assert r(sp)==0xffffffff;assert r(sp+4)==syms["sent_cb"];assert r(sp+8)==0
  sent.append(bytes(U.mem_read(c,d)))
  ret=0
 uc.reg_write(UC_ARM_REG_R0,ret);uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
U.hook_add(UC_HOOK_CODE,hook)
def call(fn,*args):
 U.reg_write(UC_ARM_REG_SP,STACK);U.reg_write(UC_ARM_REG_LR,STOP|1)
 for i,reg in enumerate((UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3)):U.reg_write(reg,args[i] if i<len(args) else 0)
 try:U.emu_start(fn|1,STOP+2,count=50_000_000)
 except Exception:
  pc=U.reg_read(UC_ARM_REG_PC);print("bad PC",hex(pc),U.mem_read(pc,8).hex());raise
 assert U.reg_read(UC_ARM_REG_PC)==STOP,hex(U.reg_read(UC_ARM_REG_PC))
 return U.reg_read(UC_ARM_REG_R0)
def tick():
 (h,(fn,_,_)),=timers.items();call(fn,h)

def visible(h):
 while h in objects:
  o=objects[h]
  if o.get('flags',0)&1:return False
  h=o.get('parent',0)
 return True
def emit(x,y,event=7,path=None):
 matches=[(h,o) for h,o in objects.items() if o.get('xy')==(x,y) and event in o.get('events',{}) and visible(h) and (path is None or o.get('path')==path)]
 assert len(matches)==1,(x,y,event,matches)
 _,o=matches[0];fn,v=o['events'][event];ev=alloc();data[ev]=v;call(fn,ev)
def tap(x,y,path=None):emit(x,y,7,path)

def tap_id(id):
 matches=[(h,o) for h,o in objects.items() if visible(h) and o.get('events',{}).get(7,(0,0))[1]==id]
 assert len(matches)==1,(id,matches)
 _,o=matches[0];fn,v=o['events'][7];ev=alloc();data[ev]=v;call(fn,ev)
def rendered(q):return any(q in o.get('text','') for h,o in objects.items() if visible(h))

assert call(syms['module_initialize'])==0
tick()
assert registered['launcher'] and 'callback' not in registered
pg=registered['page'];parent=alloc();objects[parent]={'flags':0}
assert call(r(pg+0x4c),pg,parent,0)==0
def deck():return list(U.mem_read(syms['deck'],21))
def paths():
 return [objects[r(syms['small']+i*4)]['path'] for i in range(21)]
def numlist():
 return [objects[r(syms['number_boxes']+i*4)]['text'] for i in range(16)]
assert rendered('21 карта') and rendered('Чтение мыслей')
v0=len(vibrations)
previous=[]
# Actual ELF entry + LVGL click sequence over every possible selected position,
# repeated with different random decks. Verify exactly the card shown.
for target in range(21):
 tap_id(1)
 original=deck()
 assert len(set(original))==21 and all(0<=k<52 for k in original)
 assert original!=previous
 previous=original[:]
 chosen=original[target]
 for i in range(3):
  d=deck()
  assert paths()==[f'card_{k:02d}.png' for k in d]
  assert rendered(f'{i+1} / 3')
  tap_id(4+d.index(chosen)%3)
 assert deck()[10]==chosen and rendered('Карта найдена')
 tap_id(10)
 assert objects[r(syms['result_card'])]['path']==f'large_{chosen:02d}.png'
 assert visible(r(syms['result_card'])) and not visible(r(syms['result_num']))
 tap_id(3)
# Verify yes/no number lists and final reveal for every possible chosen number.
for chosen in range(1,32):
 tap_id(2)
 assert rendered('Загадай число')
 tap_id(9)
 for bit in range(5):
  vals=list(map(int,numlist()))
  assert vals==[n for n in range(1,32) if n&(1<<bit)]
  assert rendered(f'{bit+1} / 5')
  tap_id(7 if chosen in vals else 8)
 tap_id(10)
 assert objects[r(syms['result_num'])]['text']==str(chosen)
 assert visible(r(syms['result_num'])) and not visible(r(syms['result_card']))
 tap_id(3)
assert len(vibrations)==v0+52
# Contradictory input (no every time) must not claim it guessed a valid number.
tap_id(2);tap_id(9)
for _ in range(5):tap_id(8)
tap_id(10);assert rendered('Нет числа в ответах') and len(vibrations)==v0+52
tap_id(11);assert rendered('Загадай число')
tap_id(3);tap_id(1);tap_id(4);tap_id(3);tap_id(1);assert rendered('1 / 3')
assert call(r(pg+0x64),pg,parent,0)==0 and not timers
call(syms['module_uninitialize'])
assert 'callback' not in registered and not timers
print('PASS actual ARM + mocked firmware/GUI: registration, all 21 selected positions, unique shuffled decks, correct result art, all 31 number values, invalid input, replay, back, vibration and lifecycle.')
