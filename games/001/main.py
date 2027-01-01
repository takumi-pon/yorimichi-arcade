# title: ONE POSITION
# author: A-shan
# desc: One bark, one position. Day 001 of Yorimichi Arcade.
# version: 1.0
import pyxel as p
from collections import deque
BOARDS = [[".##..",".....","#.##.",".####","#.#.."],[".....","##.##","#..#.","..#.#","...#."],["....##",".#..##","##.#..","...##.",".#####","...#.."],[".....#",".##..#","#...#.","..####",".#.#.#","..#..."],["...#.##","...##..","##..###","...#...",".###.#.",".....##","###.##."]]
W,H=224,300
BLUE,YELLOW,PURPLE,GOLD=0,1,2,3
PALETTE=[0x6EA9E7,0xFEFA71,0x756172,0xC59305]
def neighbors(pos,n):
    x,y=pos%n,pos//n
    return [ny*n+nx for nx,ny in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)) if 0<=nx<n and 0<=ny<n]
def reachable(walls,start,n):
    seen={start}; q=deque([start])
    while q:
        for nxt in neighbors(q.popleft(),n):
            if nxt not in walls and nxt not in seen:
                seen.add(nxt);q.append(nxt)
    return seen
def flipped(walls,at,n):
    return walls.symmetric_difference(set(neighbors(at,n))-{0,n*n-1})
def load_board(rows):
    n=len(rows)
    return n,{i for i,c in enumerate(''.join(rows)) if c=='#'}
def verify():
    for rows in BOARDS:
        n,w=load_board(rows);g=n*n-1
        before=reachable(w,0,n)
        assert g not in before
        assert len([at for at in before if g in reachable(flipped(w,at,n),at,n)])==1
def center(text,y,col=PURPLE):
    p.text((W-len(text)*4)//2,y,text,col)
def button(x,y,w,h,text,fill=YELLOW,ink=PURPLE):
    p.rect(x+2,y+2,w,h,PURPLE)
    p.rect(x,y,w,h,fill)
    p.rectb(x,y,w,h,ink)
    p.text(x+(w-len(text)*4)//2,y+(h-6)//2,text,ink)
def dog(x,y,scale=1,face=1):
    # hand drawn pixel terrier: head, ear, tail, paws
    sprite=[
    "......PP....",
    ".....PGGP...",
    ".....PGGPP..",
    "..P..PGGGGP.",
    ".P.PPGGPGGPP",
    ".PGGGGGGGGP.",
    "..PGYGGGGGP.",
    "..PGGGGGGP..",
    "...PPGPGPP..",
    "...P.P.P.P..",
    "...P.P.P.P.."]
    cols={"P":PURPLE,"G":GOLD,"Y":YELLOW}
    for j,row in enumerate(sprite):
        for i,c in enumerate(row):
            if c in cols:
                p.rect(x+(i if face>0 else 11-i)*scale,y+j*scale,scale,scale,cols[c])
class Game:
    def __init__(self):
        verify();p.init(W,H,title="ONE POSITION | Day 001",fps=30,display_scale=2)
        p.colors[:]=PALETTE*4;p.mouse(True)
        self.stage=0;self.total=0;self.reset()
        p.run(self.update,self.draw)
    def reset(self):
        self.n,self.walls=load_board(BOARDS[self.stage]);self.pos=0;self.barked=False
        self.steps=0;self.done=False;self.dead=False;self.flash=0;self.face=1
        self.changed=set();self.cell=min(30,150//self.n);self.left=(W-self.cell*self.n)//2;self.top=67
    def advance(self):
        if not self.done:return
        if self.stage==len(BOARDS)-1:self.stage=0;self.total=0
        else:self.total+=self.steps;self.stage+=1
        self.reset()
    def move(self,dx,dy):
        if self.done or self.dead:return
        x,y=self.pos%self.n+dx,self.pos//self.n+dy
        if 0<=x<self.n and 0<=y<self.n and y*self.n+x not in self.walls:
            self.pos=y*self.n+x;self.steps+=1
            if dx:self.face=dx
            if self.pos==self.n*self.n-1:self.done=True
    def bark(self):
        if self.done or self.dead or self.barked:return
        self.barked=True;self.changed=set(neighbors(self.pos,self.n))-{0,self.n*self.n-1}
        self.walls=flipped(self.walls,self.pos,self.n);self.flash=30
        self.dead=self.n*self.n-1 not in reachable(self.walls,self.pos,self.n)
    def click(self,x,y):
        if 12<=x<55 and 267<=y<293:self.reset();return
        if 166<=x<212 and 242<=y<293:
            if self.done:self.advance()
            else:self.bark()
            return
        if 94<=x<126 and 242<=y<265:self.move(0,-1);return
        if 60<=x<92 and 267<=y<293:self.move(-1,0);return
        if 94<=x<126 and 267<=y<293:self.move(0,1);return
        if 128<=x<160 and 267<=y<293:self.move(1,0);return
        if self.left<=x<self.left+self.cell*self.n and self.top<=y<self.top+self.cell*self.n:
            tx=(x-self.left)//self.cell;ty=(y-self.top)//self.cell
            dx=tx-self.pos%self.n;dy=ty-self.pos//self.n
            if abs(dx)+abs(dy)==1:self.move(dx,dy)
    def update(self):
        if self.flash:self.flash-=1
        if p.btnp(p.KEY_R):self.reset();return
        if p.btnp(p.KEY_N) or p.btnp(p.KEY_RETURN):
            self.advance();return
        if p.btnp(p.KEY_SPACE) or p.btnp(p.KEY_B):self.bark()
        for key,dx,dy in [(p.KEY_UP,0,-1),(p.KEY_DOWN,0,1),(p.KEY_LEFT,-1,0),(p.KEY_RIGHT,1,0)]:
            if p.btnp(key,12,5):self.move(dx,dy);break
        if p.btnp(p.MOUSE_BUTTON_LEFT):self.click(p.mouse_x,p.mouse_y)
    def draw(self):
        p.cls(BLUE)
        p.rect(0,0,W,8,YELLOW)
        # editorial arcade title and graphic numeral
        p.rect(10,10,38,34,YELLOW);p.rect(21,15,12,4,GOLD);p.rect(28,15,5,22,GOLD);p.rect(20,36,20,4,GOLD)
        p.text(57,11,"YORIMICHI ARCADE / 001",PURPLE)
        p.text(57,22,"O N E   P O S I T I O N",PURPLE)
        p.line(56,32,210,32,PURPLE);p.text(57,36,"ONE BARK. ONE PLACE.",PURPLE)
        dog(193,36,1)
        p.text(12,52,"STAGE %02d/%02d"%(self.stage+1,len(BOARDS)),PURPLE)
        p.text(94,52,"MOVES %02d"%self.steps,PURPLE)
        p.rect(173,49,39,12,GOLD if not self.barked else YELLOW)
        p.text(178,52,"WAN: "+("0" if self.barked else "1"),PURPLE)
        # maze
        p.rectb(self.left-3,self.top-3,self.cell*self.n+6,self.cell*self.n+6,PURPLE)
        for at in range(self.n*self.n):
            x=self.left+(at%self.n)*self.cell;y=self.top+(at//self.n)*self.cell;c=self.cell
            if at in self.walls:
                # Indigo blocks occupy only the core of each impassable tile.
                inset=max(3,c//4)
                p.rect(x+inset,y+inset,c-2*inset,c-2*inset,PURPLE)
                p.line(x+inset+2,y+inset+2,x+c-inset-3,y+inset+2,BLUE)
                p.line(x+inset+2,y+inset+2,x+inset+2,y+c-inset-3,BLUE)
                p.pset(x+2,y+2,PURPLE);p.pset(x+c-3,y+c-3,PURPLE)
            else:
                p.rect(x+1,y+1,c-2,c-2,YELLOW)
                if at not in (0,self.n*self.n-1):p.pset(x+c//2,y+c//2,GOLD)
            if at==0:
                p.rectb(x+3,y+3,c-6,c-6,GOLD);p.text(x+4,y+4,"S",PURPLE)
            if at==self.n*self.n-1:
                p.rect(x+3,y+3,c-6,c-6,GOLD)
                p.rect(x+c//2-1,y+5,4,c-10,YELLOW);p.rect(x+c//2-5,y+5,5,3,YELLOW)
            if self.flash and at in self.changed:p.rectb(x+2,y+2,c-4,c-4,GOLD if self.flash%6<3 else BLUE)
        x=self.left+self.pos%self.n*self.cell;y=self.top+self.pos//self.n*self.cell
        scale=2 if self.cell>=28 else 1
        dog(x+(self.cell-12*scale)//2,y+(self.cell-11*scale)//2,scale,self.face)
        if not self.barked:
            for at in set(neighbors(self.pos,self.n))-{0,self.n*self.n-1}:
                xx=self.left+at%self.n*self.cell;yy=self.top+at//self.n*self.cell
                p.rect(xx+2,yy+2,3,3,GOLD);p.rect(xx+self.cell-5,yy+self.cell-5,3,3,GOLD)
        if self.done:
            center("ALL CLEAR!" if self.stage==len(BOARDS)-1 else "STAGE CLEAR!",224)
            center("TOTAL %d MOVES"%(self.total+self.steps) if self.stage==len(BOARDS)-1 else "THE ONE POSITION FOUND.",233)
        elif self.dead:
            center("NO ROUTE! TRY ANOTHER POSITION.",224);center("RESET TO BARK AGAIN.",233)
        elif self.flash:center("WAN! THE FOUR NEIGHBORS FLIP.",224)
        else:
            center("TAP A NEIGHBOR / ARROW KEYS",224)
            center("BARK ONCE TO FLIP ADJACENT TILES",233)
        # large touch interface with explicit labels, all four moves
        button(94,242,32,23,"UP ^")
        button(12,267,43,26,"RESET")
        button(60,267,32,26,"< L")
        button(94,267,32,26,"DOWN")
        button(128,267,32,26,"R >")
        if self.done:button(166,242,46,51,"REPLAY" if self.stage==len(BOARDS)-1 else "NEXT",GOLD,YELLOW)
        else:button(166,242,46,51,"WAN! (1)" if not self.barked else "WAN (0)",GOLD if not self.barked else BLUE,PURPLE)
if __name__=="__main__":Game()

