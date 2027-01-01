"""Static provenance + real ROM success-effect execution (motor mocked)."""
import sys,struct
from pathlib import Path
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB,UC_HOOK_CODE
from unicorn.arm_const import *
rom=Path(sys.argv[1]).read_bytes();base=0x2c0c0000
def word(a):return struct.unpack_from('<I',rom,a-base)[0]
# Lua scroll_to dispatcher takes a table with x, y, anim and calls native y-scroll.
assert word(0x2ca7ae70)==0x2c993f04 and word(0x2ca7ae74)==0x0c7eafa1
assert rom[0x2c993f04-base:0x2c993f04-base+10]==b'scroll_to\x00'
assert rom[0x2c904084-base:0x2c904084-base+2]==b'y\x00'
# Stock LVGL filesystem callback names & syscall veneer targets.
for addr,name in [(0x2c9c0c8c,b'fs_open'),(0x2c9c0ca0,b'fs_read'),(0x2c9c0ca8,b'fs_write'),(0x2c9c0c94,b'fs_close')]:
 assert rom[addr-base:addr-base+len(name)+1]==name+b'\x00'
for addr,target in [(0x2c158234,0x0c19f399),(0x2c157d4c,0x0c19fb39),(0x2c1580cc,0x0c1a0f05),(0x2c1582fc,0x0c188d0d)]:assert word(addr+4)==target
# Actual stock success constant and actual priority function. Simulate quiet
# normal state, suppress logs and motor IPC. Verify effect id, mode, no loop.
assert rom[0x2c8f4188-base:0x2c8f4188-base+len(b'[%s] %s: VIBRATION_TYPE_SUCCESS')]==b'[%s] %s: VIBRATION_TYPE_SUCCESS'
u=Uc(UC_ARCH_ARM,UC_MODE_THUMB);u.mem_map(base,(len(rom)+4095)&~4095);u.mem_write(base,rom)
u.mem_map(0x20000000,0x200000);u.mem_map(0x21000000,0x1000)
u.reg_write(UC_ARM_REG_SP,0x201ff000);u.reg_write(UC_ARM_REG_LR,0x21000001);u.reg_write(UC_ARM_REG_R0,20)
calls=[]
def hook(uc,pc,size,user):
 if pc==0x21000000:uc.emu_stop();return
 if pc in (0x2c1beab8,0x2c7e1ea0,0x2c36fdc0,0x2c485af4):
  if pc==0x2c36fdc0:calls.append(tuple(uc.reg_read(r) for r in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2)))
  uc.reg_write(UC_ARM_REG_R0,0);uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
u.hook_add(UC_HOOK_CODE,hook);u.emu_start(0x2c452009,0x21000002,count=100000)
assert calls==[(20,1,0)],calls
print('PASS exact ROM success vibration priority path (motor mocked), Lua scroll binding, stock filesystem veneers')
