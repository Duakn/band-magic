/* Band Magic, native offline illusion games for Mi Band 10 Pro Global 3.201.026.
 * No networking, firmware updates or user data access. Card art is original. */
#include <stdint.h>
#include <stddef.h>
#include "platform/miwear_system.h"
#include "art_paths.h"
#define TAG "com.dot.bandmagic"
#define APP_ID 0xD7u
#define HIDDEN 1u
#define CLICKABLE 2u
#define SCROLLABLE 16u
#define CLICK 7u
#define BG 0x0c1320
#define PANEL 0x202b3c
#define GOLD 0x9d6c26
#define BLUE 0x2f4b70
enum {MENU, CARDS, COUNT, NUMBERS, REVEAL, RESULT, NPAGE};
enum {CARD_NEW=1, NUM_NEW, BACK, COL1, COL2, COL3, NUM_YES, NUM_NO, NUM_START, REVEAL_NOW, AGAIN};
static lv_obj_t *root,*pages[NPAGE],*small[21],*card_round,*card_prompt,*number_boxes[16],*num_round,*reveal_title,*reveal_sub,*result_card,*result_num,*result_title,*result_sub;
static lv_timer_t *regtimer;
static const void *font_small,*font_body,*font_title,*font_big;
static unsigned page_index,round_index,mode,bit_index,number_value,seed=0x83a82131u;
static uint8_t deck[21];
#define MI_FONT ((const void*(*)(unsigned,unsigned,unsigned))(0x2c443134|1))
#define STYLE_FONT ((const void*(*)(const void*))(0x2c44a650|1))
#define SET_FONT ((void(*)(lv_obj_t*,const void*,uint32_t))(0x2c558610|1))
static void vibrate_success(void){((void(*)(unsigned))(0x2c452008|1))(20);}
static void flag(lv_obj_t*o,unsigned hide){if(!o)return;if(hide)lv_obj_add_flag(o,HIDDEN);else lv_obj_clear_flag(o,HIDDEN);}
static void setup_fonts(void){
 if(!font_small)font_small=MI_FONT(2,20,0);
 if(!font_body)font_body=MI_FONT(2,24,0);
 if(!font_title)font_title=MI_FONT(0,26,0);
 if(!font_big)font_big=MI_FONT(0,42,0);
 if(!font_small)font_small=STYLE_FONT((const void*)0x200d68c0u);
 if(!font_body)font_body=STYLE_FONT((const void*)0x200d67f4u);
 if(!font_title)font_title=STYLE_FONT((const void*)0x200d6a34u);
 if(!font_big)font_big=font_title;
}
static lv_obj_t*box(lv_obj_t*p,int x,int y,int w,int h,unsigned color){
 lv_obj_t*o=lv_obj_create(p,0);if(!o)return 0;lv_obj_clear_flag(o,SCROLLABLE|CLICKABLE);
 lv_obj_set_style_pad_left(o,0,0);lv_obj_set_style_pad_right(o,0,0);lv_obj_set_style_pad_top(o,0,0);lv_obj_set_style_pad_bottom(o,0,0);
 lv_obj_set_style_bg_color(o,0xff000000u|color,0);lv_obj_set_style_bg_opa(o,255,0);lv_obj_set_size(o,w,h);lv_obj_align(o,LV_ALIGN_TOP_LEFT,x,y);return o;
}
static lv_obj_t*label(lv_obj_t*p,const char*s,int x,int y,int w,int h,const void*f,unsigned centered){
 lv_obj_t*o=lv_label_create(p);if(!o)return 0;lv_obj_clear_flag(o,CLICKABLE|SCROLLABLE);
 if(f)SET_FONT(o,f,0);lv_obj_set_style_text_align(o,centered?2:1,0);lv_obj_set_size(o,w,h);lv_obj_align(o,LV_ALIGN_TOP_LEFT,x,y);lv_label_set_text(o,s);return o;
}
static void text(lv_obj_t*o,const char*s){if(o)lv_label_set_text(o,s);}
static void source(lv_obj_t*o,const char*s){if(o)lv_image_set_src(o,s);}
static lv_obj_t*image(lv_obj_t*p,const char*s,int x,int y,int w,int h){
 lv_obj_t*o=lv_image_create(p,0);if(!o)return 0;lv_obj_clear_flag(o,CLICKABLE|SCROLLABLE);lv_obj_set_size(o,w,h);lv_obj_align(o,LV_ALIGN_TOP_LEFT,x,y);source(o,s);return o;
}
static void on(lv_event_t*e);
static lv_obj_t*button(lv_obj_t*p,const char*s,int x,int y,int w,int h,unsigned color,unsigned id){
 lv_obj_t*o=box(p,x,y,w,h,color);if(!o)return 0;lv_obj_add_flag(o,CLICKABLE);lv_obj_add_event_cb(o,on,CLICK,(void*)(uintptr_t)id);
 label(o,s,0,(h-32)/2,w,32,font_body,1);return o;
}
static void show(unsigned v){page_index=v;for(unsigned i=0;i<NPAGE;i++)flag(pages[i],i!=v);}
static uint32_t rnd(void){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed;}
static void shuffle(void){
 uint8_t all[52];for(unsigned i=0;i<52;i++)all[i]=i;
 for(unsigned i=0;i<21;i++){unsigned j=i+rnd()%(52-i);uint8_t t=all[j];all[j]=all[i];all[i]=t;deck[i]=all[i];}
}
static const char*const card_steps[]={"1 / 3","2 / 3","3 / 3"};
static const char*const num_steps[]={"1 / 5","2 / 5","3 / 5","4 / 5","5 / 5"};
static const char*const nums[]={"0","1","2","3","4","5","6","7","8","9","10","11","12","13","14","15","16","17","18","19","20","21","22","23","24","25","26","27","28","29","30","31"};
static void draw_cards(void){
 text(card_round,card_steps[round_index]);
 text(card_prompt,round_index?"В каком столбце\nэта же карта?":"Загадай карту.\nВыбери столбец.");
 for(unsigned i=0;i<21;i++)source(small[i],small_paths[deck[i]]);
 show(CARDS);
}
static void begin_cards(void){mode=0;round_index=0;shuffle();draw_cards();}
 /* Deal in rows and collect the chosen column as the middle seven.
    After 3 answers the selected card must be at index 10. */
static void collect_col(unsigned col){
 uint8_t tmp[21];unsigned k=0,other=0;
 while(other==col)other++;
 for(unsigned r=0;r<7;r++)tmp[k++]=deck[r*3+other];
 for(unsigned r=0;r<7;r++)tmp[k++]=deck[r*3+col];
 unsigned last=3-col-other;
 for(unsigned r=0;r<7;r++)tmp[k++]=deck[r*3+last];
 for(unsigned i=0;i<21;i++)deck[i]=tmp[i];
}
static void draw_numbers(void){
 text(num_round,num_steps[bit_index]);unsigned j=0;
 for(unsigned i=1;i<=31;i++)if(i&(1u<<bit_index))text(number_boxes[j++],nums[i]);
 show(NUMBERS);
}
static void begin_numbers(void){mode=1;bit_index=0;number_value=0;show(COUNT);}
static void prepare_reveal(void){
 text(reveal_title,mode?"Число найдено":"Карта найдена");
 text(reveal_sub,"Готов узнать ответ?");
 show(REVEAL);
}
static void result(void){
 text(result_title,mode?"Твоё число":"Твоя карта");
 flag(result_num,!mode);flag(result_card,mode);
 if(mode){text(result_num,number_value?nums[number_value]:"?");text(result_sub,number_value?"Угадал?":"Нет числа в ответах");}
 else {source(result_card,large_paths[deck[10]]);text(result_sub,"Это она?");}
 show(RESULT);if(!mode||number_value)vibrate_success();
}
static void on(lv_event_t*e){
 unsigned id=(unsigned)(uintptr_t)lv_event_get_user_data(e);seed=rnd()^(id*0x85ebca6bu);
 if(!seed)seed=0x83a82131u;
 switch(id){
 case CARD_NEW:if(page_index==MENU)begin_cards();break;
 case NUM_NEW:if(page_index==MENU)begin_numbers();break;
 case BACK:show(MENU);break;
 case COL1:case COL2:case COL3:if(page_index==CARDS){collect_col(id-COL1);if(++round_index==3)prepare_reveal();else draw_cards();}break;
 case NUM_START:if(page_index==COUNT)draw_numbers();break;
 case NUM_YES:case NUM_NO:if(page_index==NUMBERS){if(id==NUM_YES)number_value|=1u<<bit_index;if(++bit_index==5)prepare_reveal();else draw_numbers();}break;
 case REVEAL_NOW:if(page_index==REVEAL)result();break;
 case AGAIN:if(page_index==RESULT){if(mode)begin_numbers();else begin_cards();}break;
 default:break;
 }
}
static void setup(void){
 setup_fonts();for(unsigned i=0;i<NPAGE;i++)pages[i]=box(root,0,0,336,480,BG);
 lv_obj_t*p=pages[MENU];
 image(p,ART "hero.png",8,12,320,206);label(p,"СЕКРЕТЫ ИЛЛЮЗИЙ",10,225,316,34,font_small,1);
 button(p,"21 карта",10,277,316,76,GOLD,CARD_NEW);
 button(p,"Чтение мыслей",10,367,316,76,BLUE,NUM_NEW);
 label(p,"Без телефона и интернета",8,448,320,28,font_small,1);
 p=pages[CARDS];button(p,"<",8,6,48,44,PANEL,BACK);label(p,"21 карта",65,9,150,36,font_title,0);card_round=label(p,"1 / 3",240,10,90,36,font_body,1);
 card_prompt=label(p,"",8,53,320,48,font_small,1);
 for(unsigned i=0;i<21;i++)small[i]=image(p,small_paths[i],10+(i%3)*108,102+(i/3)*43,100,39);
 for(unsigned c=0;c<3;c++)button(p,nums[c+1],10+c*108,411,100,56,c==1?GOLD:BLUE,COL1+c);
 p=pages[COUNT];button(p,"<",8,6,48,44,PANEL,BACK);label(p,"Чтение мыслей",60,11,260,36,font_title,0);
 image(p,ART "eye.png",99,61,138,114);
 label(p,"Загадай число\nот 1 до 31.",8,201,320,94,font_big,1);
 label(p,"В пяти наборах отмечай, есть ли твоё число. Не говори его мне!",12,308,312,91,font_small,1);
 button(p,"Начать",10,410,316,57,GOLD,NUM_START);
 p=pages[NUMBERS];button(p,"<",8,6,48,44,PANEL,BACK);label(p,"Твоё число?",60,10,185,40,font_title,0);num_round=label(p,"1 / 5",243,11,88,38,font_body,1);
 label(p,"Есть в этом списке?",8,64,320,36,font_body,1);
 for(unsigned i=0;i<16;i++){lv_obj_t*k=box(p,10+(i%4)*81,113+(i/4)*71,73,64,PANEL);number_boxes[i]=label(k,"",0,15,73,50,font_title,1);}
 button(p,"Нет",10,414,150,57,BLUE,NUM_NO);button(p,"Да",176,414,150,57,GOLD,NUM_YES);
 p=pages[REVEAL];button(p,"<",8,6,48,44,PANEL,BACK);reveal_title=label(p,"Карта найдена",8,59,320,42,font_title,1);
 image(p,ART "back.png",104,119,128,213);
 reveal_sub=label(p,"",8,349,320,40,font_body,1);button(p,"Раскрыть",10,410,316,61,GOLD,REVEAL_NOW);
 p=pages[RESULT];result_title=label(p,"",8,15,320,42,font_title,1);
 result_card=image(p,large_paths[0],78,64,180,258);
 result_num=label(p,"",10,146,316,110,font_big,1);
 result_sub=label(p,"",8,334,320,45,font_body,1);
 button(p,"Ещё раз",10,388,316,48,GOLD,AGAIN);button(p,"Меню",10,440,316,36,PANEL,BACK);
 show(MENU);
}
static int page_create(void*p,lv_obj_t*parent,void*d){(void)p;(void)d;root=box(parent,0,0,336,480,BG);if(root)setup();return 0;}
static int lifecycle(void*p,lv_obj_t*r,void*d){(void)p;(void)r;(void)d;return 0;}
static int page_destroy(void*p,lv_obj_t*r,void*d){(void)p;(void)r;(void)d;root=0;return 0;}
static char*app_name(void){return "Band Magic";}
static char icon[]="/data/com.dot.bandmagic.png";
static miwear_app_t app={.name=TAG,.icon=icon,.app_id=APP_ID};
static miwear_page_t page={.page_name="main",.page_id=0,.app_id=APP_ID,.layer=1};
static void register_app(lv_timer_t*t){(void)t;if(regtimer){lv_timer_delete(regtimer);regtimer=0;}if(app_lookup(APP_ID)){syslog(LOG_WARN,"[" TAG "] ID occupied\n");return;}
 app.app_get_name=app_name;page.on_signal=lifecycle;page.on_create=page_create;page.on_resume=lifecycle;page.on_destroy=page_destroy;page.on_pause=lifecycle;
 miwear_page_t*ps[]={&page};int rc=g_packagemanager_api->install(&app,ps,1);if(rc){syslog(LOG_WARN,"[" TAG "] install failed: %d\n",rc);return;}
 int launch=app_launcher_add(APP_ID);syslog(LOG_WARN,"[" TAG "] registered %d; launcher %d\n",rc,launch);}
__attribute__((constructor)) int module_initialize(void){regtimer=lv_timer_create(register_app,500,0);return regtimer?0:-1;}
__attribute__((destructor,used)) static void module_uninitialize(void){if(regtimer){lv_timer_delete(regtimer);regtimer=0;}}
