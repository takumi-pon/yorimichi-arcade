# title: SECOND WIND
# author: A-shan
# desc: Your first flight leaves wind. Your second must ride it.
# version: 0.3
import pyxel as p
from pathlib import Path
from functools import lru_cache
import sys, random

W,H=224,312
INK,SKY,CLOUD,SUN,TEAL,ROCK,WHITE,GOLD=range(8)
PALETTE=[0x383F4A,0xEE0D7E,0xA1A5C1,0xD1EE78,0xA1A5C1,0x383F4A,0xA1A5C1,0xD1EE78]
# columns, starting altitude, goal altitude, stamina, blocked cells, ring, required flags
# Flags: 1 = own wind, 2 = natural thermal, 4 = ring (second flight).
STAGES=[
 (7,1,5,2,set(),None,0),
 (9,2,6,2,{(2,3),(3,2),(4,5),(5,3),(6,4),(7,5)},None,0),
 (8,1,6,2,{(2,2),(4,4),(5,2),(6,4)},None,0),
 (8,1,2,2,{(2,0),(3,2),(6,1)},(4,5),5),
 (9,1,6,2,{(2,2),(4,4),(6,4),(7,5)},None,3),
]
THERMALS=[
 [()], [()], [()],
 [((2,1),(3,4)),((1,2),(3,1)),((2,3),(4,3)),((1,2),(3,4))],
 [((2,1),(3,4)),((2,4),(3,1)),((1,2),(3,4)),((1,2),(2,4))],
]
ACTIONS=(1,0,-1)
def lift(x,y,a,wind,thermal):
 if a!=1 or wind is None:return 0
 if x>0 and wind[x]==y:return 1
 if (x,y) in thermal:return 2
 return 0
def move(stage,x,y,e,a,wind,thermal=()):
 n,start,goal,energy,blocks,ring,required=stage
 if x>=n-1:return None
 kind=lift(x,y,a,wind,thermal)
 yy=y+(2 if kind else a)
 ee=e-(1 if a==1 and not kind else 0)
 if not 0<=yy<=6 or ee<0 or (x+1,yy) in blocks:return None
 if kind and (x+1,y+1) in blocks:return None
 return x+1,yy,ee,kind
def first_routes(stage):
 n,s,g,e,_,_,_=stage
 def rec(x,y,e,path,actions):
  if x==n-1:
   yield path,actions;return
  for a in ACTIONS:
   m=move(stage,x,y,e,a,None)
   if m:yield from rec(*m[:3],path+(m[1],),actions+(a,))
 yield from rec(0,s,e,(s,),())
def solution(stage,wind,thermal):
 n,s,g,e,_,ring,required=stage
 @lru_cache(None)
 def rec(x,y,e,seen):
  if x==n-1:return () if y==g and seen&required==required else None
  for a in ACTIONS:
   m=move(stage,x,y,e,a,wind,thermal)
   if m:
    xx,yy,ee,kind=m
    ans=rec(xx,yy,ee,seen|kind|(4 if (xx,yy)==ring else 0))
    if ans is not None:return (a,)+ans
  return None
 return rec(0,s,e,0)
def verify():
 for i,stage in enumerate(STAGES):
  routes=list(first_routes(stage))
  for thermal in THERMALS[i]:
   good=[(a,solution(stage,w,thermal)) for w,a in routes if solution(stage,w,thermal) is not None]
   assert len(good)>1 and solution(stage,None,()) is None
   print(i+1,thermal,"first routes",len(routes),"winning",len(good),"example",good[0])
class Game:
 def __init__(self):
  p.init(W,H,title="SECOND WIND",fps=30,display_scale=2)
  p.colors[:]=PALETTE*2
  p.mouse(False)
  self.font=p.Font(str(Path(__file__).with_name("jp.bdf")))
  self.jp=True;self.level=0;self.screen="help";self.wind=None;self.thermal=()
  self.reset(1);self.screen="help";p.run(self.update,self.draw)
 def say(self,x,y,s,c=WHITE):
  p.text(x,y,s,c,self.font)
 def label(self,j,e):
  return j if self.jp else e
 def center(self,y,s,c=WHITE):
  self.say((W-self.font.text_width(s))//2,y,s,c)
 def reset(self,phase):
  self.phase=phase;self.x=0;self.y=STAGES[self.level][1];self.e=STAGES[self.level][3]
  self.path=[self.y];self.screen="game";self.error=0;self.boosts=0;self.seen=0;self.fx=0;self.fxkind=0
  if phase==1:
   self.wind=None
   choices=THERMALS[self.level]
   options=[x for x in choices if x!=self.thermal] or choices
   self.thermal=random.choice(options)
 def press(self,x,y,w,h):
  return p.btnp(p.MOUSE_BUTTON_LEFT) and x<=p.mouse_x<x+w and y<=p.mouse_y<y+h
 def act(self,a):
  st=STAGES[self.level];x,y,e=self.x,self.y,self.e
  m=move(st,x,y,e,a,self.wind if self.phase==2 else None,self.thermal)
  if m is None:self.error=25;return
  self.x,self.y,self.e,kind=m;self.path.append(self.y)
  if kind:
   self.boosts+=1;self.fx=24;self.fxkind=kind
  if self.phase==2:self.seen|=kind|(4 if (self.x,self.y)==st[5] else 0)
  if self.x==st[0]-1:
   if self.phase==1:self.wind=tuple(self.path);self.screen="ready"
   elif self.y==st[2] and self.seen&st[6]==st[6]:self.screen="win"
   else:self.screen="fail"
 def update(self):
  if self.press(176,7,40,20) or p.btnp(p.KEY_L):self.jp=not self.jp;return
  if self.screen=="help":
   if self.press(24,254,176,34) or p.btnp(p.KEY_RETURN) or p.btnp(p.KEY_SPACE):self.reset(1)
   return
  if self.screen=="ready":
   if self.press(24,254,176,34) or p.btnp(p.KEY_RETURN):self.reset(2)
   elif self.press(12,290,95,18):self.reset(1)
   return
  if self.screen in ("win","fail"):
   if self.press(24,254,176,34) or p.btnp(p.KEY_RETURN):
    if self.screen=="win":
     self.level=(self.level+1)%len(STAGES);self.reset(1)
    else:self.reset(2)
   elif self.press(12,290,95,18):self.reset(1)
   return
  if self.press(7,290,77,18) or p.btnp(p.KEY_R):self.reset(self.phase);return
  if self.press(87,290,77,18):self.reset(1);return
  if self.press(166,290,51,18):self.screen="help";return
  if self.error:self.error-=1
  if self.fx:self.fx-=1
  if self.press(8,252,65,30) or p.btnp(p.KEY_UP) or p.btnp(p.KEY_W):self.act(1)
  elif self.press(79,252,65,30) or p.btnp(p.KEY_RIGHT) or p.btnp(p.KEY_D):self.act(0)
  elif self.press(150,252,65,30) or p.btnp(p.KEY_DOWN) or p.btnp(p.KEY_S):self.act(-1)
 def button(self,x,y,w,h,s,c=TEAL):
  p.rect(x,y,w,h,c);p.line(x,y,x+w-1,y,SUN);p.line(x,y+h-1,x+w-1,y+h-1,INK);p.rectb(x,y,w,h,INK)
  self.say(x+(w-self.font.text_width(s))//2,y+(h-10)//2,s,INK)
 def hawk(self,x,y,color=SUN):
  # Hand-pixelled soaring raptor; feather tips, hooked beak, tail and eye.
  pose=(p.frame_count//12)%3
  dy=(0,-2,1)[pose]
  p.tri(x-15,y-5+dy,x-4,y-3,x-2,y+5,INK)
  p.tri(x-4,y-3,x-12,y-11+dy,x-1,y+2,INK)
  p.tri(x-1,y-2,x+8,y-12-dy,x+7,y+4,INK)
  p.tri(x+8,y-12-dy,x+15,y-8-dy,x+7,y+4,INK)
  for i in range(4):
   p.line(x-14+i*2,y-5+dy-i,x-5+i,y+1,CLOUD)
   p.line(x+9+i,y-9-dy,x+5+i//2,y+1,CLOUD)
  p.line(x-11,y-7+dy,x-3,y-2,SUN)
  p.line(x+1,y-2,x+8,y-8-dy,SUN)
  p.tri(x-5,y+1,x-10,y+7,x-1,y+4,INK)
  p.line(x-8,y+5,x-3,y+2,CLOUD)
  p.elli(x-4,y-3,13,8,INK)
  p.rect(x+2,y-3,6,4,SUN)
  p.rect(x+5,y-4,4,4,SUN)
  p.rect(x+8,y-2,4,2,SUN)
  p.pset(x+11,y,INK)
  p.pset(x+8,y-3,INK)
  p.line(x-2,y+2,x+3,y+2,CLOUD)
 def ridge(self,pts,base,col):
  for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
   p.tri(x1,y1,x2,y2,x1,base,col)
   p.tri(x1,base,x2,y2,x2,base,col)
 def backdrop(self):
  p.cls(SKY)
  # Dithered sun, striped cloud banks, layered alpine ridges.
  p.circ(176,64,19,SUN)
  p.circb(176,64,23,SUN)
  for yy in range(72,83,3):p.line(158,yy,194,yy,SKY)
  for x,y,w in [(7,102,37),(79,94,31),(135,117,35),(182,91,29)]:
   p.line(x,y,x+w,y,CLOUD)
   p.line(x+4,y+3,x+w-6,y+3,CLOUD)
   p.line(x+9,y-3,x+w-12,y-3,CLOUD)
  far=[(0,191),(17,183),(35,169),(44,177),(61,150),(76,168),(92,159),(115,184),(135,147),(149,161),(164,137),(180,161),(199,154),(224,186)]
  self.ridge(far,237,CLOUD)
  for x,y in [(61,150),(135,147),(164,137)]:
   p.tri(x-9,y+14,x,y,x+9,y+15,SUN)
   p.line(x,y+2,x+7,y+13,INK)
  mid=[(0,220),(22,193),(34,201),(48,182),(57,194),(68,187),(83,213),(113,220),(139,184),(151,198),(168,170),(184,189),(196,181),(224,210)]
  self.ridge(mid,237,CLOUD)
  for x,y in [(22,193),(48,182),(139,184),(168,170),(196,181)]:
   p.tri(x,y,x+3,y+11,x+22,237,INK)
   p.line(x-6,y+11,x-11,y+21,INK)
   for k in range(3):p.line(x+k*2,y+8+k*5,x+6+k*3,y+12+k*5,INK)
  near=[(0,225),(16,213),(27,227),(47,214),(60,231),(90,234),(103,225),(120,235),(147,217),(162,229),(173,209),(190,223),(208,214),(224,225)]
  self.ridge(near,237,INK)
  for x in range(4,224,5):
   y=231+(x*7%5)
   p.pset(x,y,CLOUD)
  # In-game chrome stays separated from the playfield.
  p.rect(0,0,W,41,INK);p.rect(0,40,W,2,SUN)
  self.say(8,8,"SECOND WIND",SUN)
  self.button(176,7,40,20,"EN" if self.jp else "JP")
  stage_names=[("風のはじまり","FIRST BREEZE"),("岩の回廊","ROCK CORRIDOR"),("峰を越えて","OVER THE RIDGE"),("上昇と下降","RISE AND DIVE"),("風を読む","READ THE WIND")]
  j,en=stage_names[self.level]
  self.say(8,25,self.label(j,en),WHITE)
  p.rect(0,237,W,H-237,INK);p.line(0,237,W-1,237,SUN)
 def coords(self,x,y):
  return 20+round(x*184/(STAGES[self.level][0]-1)),217-21*y
 def draw_board(self):
  n,s,g,e,blocks,ring,required=STAGES[self.level]
  for x in range(n):
   for y in range(7):
    xx,yy=self.coords(x,y)
    p.pset(xx,yy,INK if yy>160 else CLOUD)
  xx,yy=self.coords(n-1,g);p.rectb(xx-6,yy-6,13,13,GOLD);p.line(xx,yy-12,xx,yy-3,WHITE);p.tri(xx,yy-12,xx+8,yy-10,xx,yy-8,SUN)
  for x,y in blocks:
   xx,yy=self.coords(x,y);p.rect(xx-7,yy-7,15,15,ROCK);p.rectb(xx-7,yy-7,15,15,CLOUD);p.tri(xx-5,yy+4,xx-1,yy-5,xx+5,yy+4,CLOUD);p.line(xx-1,yy-4,xx+1,yy+3,INK)
  if ring:
   rx,ry=self.coords(*ring);p.circb(rx,ry,9,SUN);p.circb(rx,ry,6,INK)
   if self.seen&4:p.circ(rx,ry,3,SUN)
  for tx,ty in self.thermal:
   xx,yy=self.coords(tx,ty);off=(p.frame_count//5)%3
   p.rectb(xx-8,yy-8,17,17,INK);p.circb(xx,yy,8,CLOUD)
   for k in range(2):
    dy=yy+2-k*5-off
    p.line(xx-4,dy+3,xx,dy-1,SUN);p.line(xx,dy-1,xx+4,dy+3,SUN)
  if self.wind:
   for x,y in enumerate(self.wind):
    xx,yy=self.coords(x,y);p.circb(xx,yy,5,GOLD)
    if x>0:
     a,b=self.coords(x-1,self.wind[x-1])
     for t in range(0,11,2):p.pset(round(a+(xx-a)*t/10),round(b+(yy-b)*t/10),GOLD)
  for x,y in enumerate(self.path):
   xx,yy=self.coords(x,y)
   if x>0:
    a,b=self.coords(x-1,self.path[x-1]);p.line(a,b,xx,yy,INK if self.phase==2 else GOLD)
  xx,yy=self.coords(self.x,self.y)
  if self.screen=="game" and self.phase==2:
   kind=lift(self.x,self.y,1,self.wind,self.thermal)
   target=move(STAGES[self.level],self.x,self.y,self.e,1,self.wind,self.thermal)
   if kind and target:
    gx,gy=self.coords(target[0],target[1]);rad=7+(p.frame_count//5)%3
    p.circb(gx,gy,rad,SUN);p.circb(gx,gy,rad+2,INK)
    p.line(gx-4,gy+2,gx,gy-2,SUN);p.line(gx,gy-2,gx+4,gy+2,SUN)
   if self.fx:
    for k in range(5):
     t=(24-self.fx)*2+k*4
     px=xx-6-k*3;py=yy+6+t%26
     p.line(px,py,px+3,py-7,SUN if self.fxkind==1 else CLOUD)
    self.say(min(W-24,xx+8),max(88,yy-18),"+2",SUN)
  self.hawk(xx,yy)
  self.say(8,46,self.label("第","STAGE ")+str(self.level+1)+"/5",INK)
  self.say(8,60,self.label("一度目 風を残す","1ST  LEAVE WIND") if self.phase==1 else self.label("二度目 風に乗る","2ND  RIDE WIND"),INK)
  self.say(8,73,self.label("羽力 ","FLAPS ")+str(self.e),INK)
  kind=lift(self.x,self.y,1,self.wind if self.phase==2 else None,self.thermal)
  if kind:self.say(108,73,self.label("自分の風 +2","OWN WIND +2") if kind==1 else self.label("自然の風 +2","THERMAL +2"),INK)
  if self.error:self.center(240,self.label("そこへは進めない","THAT MOVE IS BLOCKED"),SUN)
  elif self.level==3:self.center(240,self.label("輪を通り下降せよ","PASS RING, THEN DIVE") if not self.seen&4 else self.label("輪 OK 旗へ下降","RING OK: DIVE TO FLAG"),WHITE)
  elif self.level==4:self.center(240,self.label("自分"+("OK" if self.seen&1 else "・・")+" 自然"+("OK" if self.seen&2 else "・・"),"OWN "+("OK" if self.seen&1 else "--")+"  NATURAL "+("OK" if self.seen&2 else "--")),WHITE)
  else:self.center(240,self.label("二度目で旗へ","REACH THE FLAG ON FLIGHT 2"),WHITE)
 def draw(self):
  self.backdrop()
  if self.screen=="help":
   self.hawk(112,95);p.rect(10,112,204,126,INK)
   lines=[self.label("一度目で風を残す。","FIRST, LEAVE A WIND TRAIL."),
          self.label("二度目は風の上で上昇 +2","FLAP ON YOUR TRAIL FOR +2."),
          self.label("羽力は二回。滑空は無料。","TWO FLAPS. GLIDE IS FREE."),
          self.label("自然の風も二度目で +2","THERMALS ALSO GIVE +2."),
          self.label("四面は輪から下降。","STAGE 4: RING, THEN DIVE."),
          self.label("五面は両方の風を使う。","STAGE 5: USE BOTH WINDS.")]
   for i,line in enumerate(lines):self.center(119+i*18,line)
   self.button(24,254,176,34,self.label("飛び立つ","TAKE FLIGHT"));return
  self.draw_board()
  if self.screen=="game":
   boost=bool(lift(self.x,self.y,1,self.wind if self.phase==2 else None,self.thermal))
   self.button(8,252,65,30,self.label("上昇 +2" if boost else "上昇 +1","RISE +2" if boost else "RISE +1"),SUN if boost else TEAL)
   self.button(79,252,65,30,self.label("滑空","GLIDE"))
   self.button(150,252,65,30,self.label("下降","DIVE"))
   self.button(7,290,77,18,self.label("やり直す","RETRY"))
   self.button(87,290,77,18,self.label("風を作り直す","NEW WIND"))
   self.button(166,290,51,18,self.label("説明","HELP"))
  else:
   p.rect(10,97,204,67,INK);p.rectb(10,97,204,67,GOLD)
   if self.screen=="ready":
    self.center(108,self.label("風が生まれた！","YOUR WIND IS READY!"),GOLD)
    self.center(132,self.label("次は自分の風に乗ろう。","NOW RIDE YOUR OWN WIND."))
    label=self.label("二度目の飛行","SECOND FLIGHT")
   elif self.screen=="win":
    self.center(108,self.label("全五面クリア！","ALL 5 CLEARED!") if self.level==4 else self.label("旗に到達！","FLAG REACHED!"),GOLD)
    self.center(132,self.label("風を使った回数 ","UPDRAFTS USED ")+str(self.boosts))
    label=self.label("次の山" if self.level<len(STAGES)-1 else "もう一度","NEXT SUMMIT" if self.level<len(STAGES)-1 else "PLAY AGAIN")
   else:
    self.center(108,self.label("条件を満たそう","CHECK THE OBJECTIVE") if self.y==STAGES[self.level][2] else self.label("旗に届かなかった","NOT QUITE THE FLAG"),SUN)
    self.center(132,self.label("風の使い方を変えよう。","TRY YOUR WIND ANOTHER WAY."))
    label=self.label("二度目を再挑戦","RETRY FLIGHT 2")
   self.button(24,254,176,34,label)
   self.button(12,290,95,18,self.label("風を作り直す","NEW WIND"))
if __name__=="__main__":
 if "--verify" in sys.argv:verify()
 else:Game()

