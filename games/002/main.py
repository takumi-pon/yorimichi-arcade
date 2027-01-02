# title: SECOND WIND
# author: A-shan
# desc: Your first flight leaves wind. Your second must ride it.
# version: 0.1
import pyxel as p
from pathlib import Path
from functools import lru_cache
import sys

W,H=224,312
INK,SKY,CLOUD,SUN,TEAL,ROCK,WHITE,GOLD=range(8)
PALETTE=[0x383F4A,0xEE0D7E,0xA1A5C1,0xD1EE78,0xA1A5C1,0x383F4A,0xA1A5C1,0xD1EE78]
# columns, starting altitude, summit altitude, stamina, blocked cells
STAGES=[
 (7,1,5,2,set()),
 (9,2,6,2,{(2,3),(3,2),(4,5),(5,3),(6,4),(7,5)}),
 (8,1,6,2,{(2,2),(4,4),(5,2),(6,5)}),
]
ACTIONS=(1,0,-1)
def move(stage, x,y,e,a,wind):
 n,start,goal,energy,blocks=stage
 if x>=n-1:return None
 boost=a==1 and x>0 and wind is not None and wind[x]==y
 yy=y+(2 if boost else a)
 ee=e-(1 if a==1 and not boost else 0)
 if not 0<=yy<=6 or ee<0 or (x+1,yy) in blocks:return None
 if boost and (x+1,y+1) in blocks:return None
 return x+1,yy,ee
def first_routes(stage):
 n,s,g,e,_=stage
 def rec(x,y,e,path):
  if x==n-1:
   yield path;return
  for a in ACTIONS:
   m=move(stage,x,y,e,a,None)
   if m:yield from rec(*m,path+(m[1],))
 yield from rec(0,s,e,(s,))
def solution(stage,wind):
 n,s,g,e,_=stage
 @lru_cache(None)
 def rec(x,y,e):
  if x==n-1:return () if y==g else None
  for a in ACTIONS:
   m=move(stage,x,y,e,a,wind)
   if m:
    ans=rec(*m)
    if ans is not None:return (a,)+ans
  return None
 return rec(0,s,e)
def verify():
 for i,stage in enumerate(STAGES):
  routes=list(first_routes(stage)); good=[(r,solution(stage,r)) for r in routes if solution(stage,r) is not None]
  assert len(good)>1 and solution(stage,None) is None
  print(i+1,"first routes",len(routes),"winning",len(good),"example",good[0])
class Game:
 def __init__(self):
  p.init(W,H,title="SECOND WIND",fps=30,display_scale=2)
  p.colors[:]=PALETTE*2
  p.mouse(True)
  self.font=p.Font(str(Path(__file__).with_name("jp.bdf")))
  self.jp=True;self.level=0;self.screen="help";self.wind=None
  self.reset(1);self.screen="help";p.run(self.update,self.draw)
 def say(self,x,y,s,c=WHITE):
  p.text(x,y,s,c,self.font)
 def label(self,j,e):
  return j if self.jp else e
 def center(self,y,s,c=WHITE):
  self.say((W-self.font.text_width(s))//2,y,s,c)
 def reset(self,phase):
  self.phase=phase;self.x=0;self.y=STAGES[self.level][1];self.e=STAGES[self.level][3]
  self.path=[self.y];self.screen="game";self.error=0;self.boosts=0
  if phase==1:self.wind=None
 def press(self,x,y,w,h):
  return p.btnp(p.MOUSE_BUTTON_LEFT) and x<=p.mouse_x<x+w and y<=p.mouse_y<y+h
 def act(self,a):
  st=STAGES[self.level];x,y,e=self.x,self.y,self.e
  m=move(st,x,y,e,a,self.wind if self.phase==2 else None)
  if m is None:self.error=25;return
  if a==1 and self.phase==2 and x>0 and self.wind[x]==y:self.boosts+=1
  self.x,self.y,self.e=m;self.path.append(self.y)
  if self.x==st[0]-1:
   if self.phase==1:self.wind=tuple(self.path);self.screen="ready"
   elif self.y==st[2]:self.screen="win"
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
  if self.press(8,252,65,30) or p.btnp(p.KEY_UP) or p.btnp(p.KEY_W):self.act(1)
  elif self.press(79,252,65,30) or p.btnp(p.KEY_RIGHT) or p.btnp(p.KEY_D):self.act(0)
  elif self.press(150,252,65,30) or p.btnp(p.KEY_DOWN) or p.btnp(p.KEY_S):self.act(-1)
 def button(self,x,y,w,h,s,c=TEAL):
  p.rect(x,y,w,h,c);p.rectb(x,y,w,h,INK)
  self.say(x+(w-self.font.text_width(s))//2,y+(h-10)//2,s,INK)
 def hawk(self,x,y,color=SUN):
  p.tri(x-10,y-3,x-2,y+5,x+1,y-1,color)
  p.tri(x+1,y-1,x+10,y-5,x+3,y+4,color)
  p.rect(x-2,y-2,6,4,WHITE);p.rect(x+3,y-2,2,2,GOLD)
  p.pset(x+2,y-2,INK);p.rect(x-4,y+1,3,2,color)
 def backdrop(self):
  p.cls(SKY);p.rect(0,41,W,196,SKY)
  p.circ(181,66,20,SUN)
  p.tri(0,237,75,139,142,237,TEAL);p.tri(82,237,174,112,224,237,TEAL)
  p.tri(158,138,174,112,188,140,GOLD)
  p.tri(0,237,27,198,78,237,ROCK)
  p.rect(0,230,W,7,TEAL)
  self.say(8,9,"SECOND WIND",INK)
  self.button(176,7,40,20,"EN" if self.jp else "JP")
  self.say(8,26,self.label("二度目の風","THE SECOND FLIGHT"),INK)
 def coords(self,x,y):
  return 20+round(x*184/(STAGES[self.level][0]-1)),217-21*y
 def draw_board(self):
  n,s,g,e,blocks=STAGES[self.level]
  for x in range(n):
   for y in range(7):
    xx,yy=self.coords(x,y)
    p.pset(xx,yy,CLOUD)
  xx,yy=self.coords(n-1,g);p.rectb(xx-6,yy-6,13,13,GOLD);p.line(xx,yy-12,xx,yy-3,WHITE);p.tri(xx,yy-12,xx+8,yy-10,xx,yy-8,SUN)
  for x,y in blocks:
   xx,yy=self.coords(x,y);p.rect(xx-7,yy-7,15,15,ROCK);p.line(xx-6,yy+5,xx+5,yy-7,WHITE)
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
  xx,yy=self.coords(self.x,self.y);self.hawk(xx,yy)
  self.say(8,46,self.label("第","STAGE ")+str(self.level+1)+"/3",INK)
  self.say(8,60,self.label("一度目 風を残す","1ST  LEAVE WIND") if self.phase==1 else self.label("二度目 風に乗る","2ND  RIDE WIND"),INK)
  self.say(8,73,self.label("羽力 ","FLAPS ")+str(self.e),INK)
  if self.phase==2 and self.x>0 and self.wind[self.x]==self.y:self.say(114,73,self.label("上昇気流 +2","UPDRAFT +2"),INK)
  if self.error:self.center(238,self.label("そこへは進めない","THAT MOVE IS BLOCKED"),INK)
  else:self.center(238,self.label("残る風を使い頂上へ","REACH THE SUMMIT ON FLIGHT 2"),INK)
 def draw(self):
  self.backdrop()
  if self.screen=="help":
   self.hawk(112,95);p.rect(10,112,204,126,INK)
   lines=[self.label("一度目の飛行で風を残そう。","FIRST, LEAVE A WIND TRAIL."),
          self.label("二度目に同じ位置へ来ると","ON THE SECOND FLIGHT,"),
          self.label("上昇気流で二段上がれる。","FLAP ON YOUR TRAIL FOR +2."),
          self.label("羽力は二回。滑空は無料。","TWO FLAPS. GLIDE IS FREE."),
          self.label("岩を避けて頂上に着こう！","AVOID ROCKS. REACH THE FLAG.")]
   for i,line in enumerate(lines):self.center(122+i*19,line)
   self.button(24,254,176,34,self.label("飛び立つ","TAKE FLIGHT"));return
  self.draw_board()
  if self.screen=="game":
   boost=self.phase==2 and self.x>0 and self.wind[self.x]==self.y
   self.button(8,252,65,30,self.label("上昇 +2" if boost else "上昇 +1","RISE +2" if boost else "RISE +1"),TEAL)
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
    self.center(108,self.label("頂上に到達！","SUMMIT REACHED!"),GOLD)
    self.center(132,self.label("風を使った回数 ","UPDRAFTS USED ")+str(self.boosts))
    label=self.label("次の山" if self.level<2 else "もう一度","NEXT SUMMIT" if self.level<2 else "PLAY AGAIN")
   else:
    self.center(108,self.label("頂上には届かなかった。","NOT QUITE THE SUMMIT."),SUN)
    self.center(132,self.label("風の使い方を変えよう。","TRY YOUR WIND ANOTHER WAY."))
    label=self.label("二度目を再挑戦","RETRY FLIGHT 2")
   self.button(24,254,176,34,label)
   self.button(12,290,95,18,self.label("風を作り直す","NEW WIND"))
if __name__=="__main__":
 if "--verify" in sys.argv:verify()
 else:Game()

