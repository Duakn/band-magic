-- Band Magic native installer, Global 3.201.026 only. No firmware modification.
local lv=require("lvgl")
local dir=SCRIPT_PATH or ""
local W,H=lv.HOR_RES(),lv.VER_RES()
local tag="com.dot.bandmagic"
local mod="dotmagic1"
local art="/data/"..tag.."_art/"
local function run(cmd)local r=os.execute(cmd);return r==0 or r==true end
local function read(p)local f=io.open(p,"r");if not f then return "" end;local x=f:read("*a")or "";f:close();return x end
local function copy(a,b)
 local f=io.open(a,"rb");if not f then return false end
 local g=io.open(b,"wb");if not g then f:close();return false end
 local d=f:read("*a");f:close();local ok=g:write(d);g:close();return ok~=nil
end
run("getprop ro.build.version > /tmp/dotmagic1_fw")
local fw=(read("/tmp/dotmagic1_fw"):match("^%s*([%d._]+)")or ""):gsub("_",".")
local supported=W==336 and H==480 and fw=="3.201.026"
local root=lv.Object(nil,{w=W,h=H,bg_color=0x17263a,bg_opa=lv.OPA(100),border_width=0,pad_all=0})
root:clear_flag(lv.FLAG.SCROLLABLE);root:clear_flag(lv.FLAG.CLICKABLE);root:add_flag(lv.FLAG.EVENT_BUBBLE)
local function top(y)return {type=lv.ALIGN.TOP_MID,x_ofs=0,y_ofs=y} end
local function font(s)local ok,f=pcall(lv.Font,"MiSans-Demibold",s,"normal");return ok and f or nil end
root:Image{src=dir.."logo.png",align=top(42)}
lv.Label(root,{text="Band Magic",text_color=0xFFFFFF,text_font=font(34),align=top(190)})
lv.Label(root,{text="Illusions and card magic",text_color=0xFFD23B,text_font=font(20),align=top(238)})
local status=lv.Label(root,{text=supported and "Works fully offline\nGlobal 3.201.026" or "Unsupported firmware\n"..fw,text_color=0xC8DBCF,text_font=font(18),w=300,text_align=lv.TEXT_ALIGN and lv.TEXT_ALIGN.CENTER or 2,align=top(283)})
local function say(t,c)status:set{text=t,text_color=c or 0xC8DBCF} end
local assets=__ASSETS__
local busy=false
local function loaded()run("lsmod > /tmp/dotmagic1_modules");return read("/tmp/dotmagic1_modules"):find(mod,1,true)~=nil end
local function install()
 if busy or not supported then return end
 if not dir:match("^/[%w%._%-%/]+/$") then say("Invalid path",0xFF9D92);return end
 busy=true;say("Installing...",0x8FF0A4)
 if loaded()then say("Already loaded.\nCheck app list.",0x8FF0A4);return end
 run("mkdir "..art)
 for _,f in ipairs(assets)do if not copy(dir..f,art..f)then busy=false;say("Copy error: "..f,0xFF9D92);return end end
 if not copy(dir.."icon.png","/data/"..tag..".png") or not copy(dir.."bandmagic.elf","/data/"..tag..".elf") then busy=false;say("Copy error",0xFF9D92);return end
 if not run("insmod /data/"..tag..".elf "..mod.." > /tmp/dotmagic1_load") then busy=false;say("Load failed.\nRestart band and retry.",0xFF9D92);return end
 local t
 t=lv.Timer{period=1500,cb=function()
   t:pause();run("dmesg > /tmp/dotmagic1_log");local log=read("/tmp/dotmagic1_log")
   if log:find("["..tag.."] install failed",1,true) or log:find("["..tag.."] ID occupied",1,true) then say("Registration failed.\nRestart band.",0xFF9D92)
   elseif log:find("["..tag.."] registered 0",1,true) then say("Installed!\nManage apps > Band Magic",0x8FF0A4)
   else say("Module loaded.\nCheck Manage apps.",0x8FF0A4)end
 end}
end
if supported then
 local btn=lv.Object(root,{w=240,h=64,radius=28,bg_color=0x5E9460,bg_opa=lv.OPA(100),border_width=0,pad_all=0,align=top(374)})
 btn:clear_flag(lv.FLAG.SCROLLABLE);btn:add_flag(lv.FLAG.CLICKABLE);btn:add_flag(lv.FLAG.EVENT_BUBBLE)
 lv.Label(btn,{text="INSTALL",text_color=0xFFFFFF,text_font=font(24),align=lv.ALIGN.CENTER})
 btn:onClicked(function()local ok=pcall(install);if not ok then busy=false;say("Installation error",0xFF9D92)end end)
end
