# title: ONE POSITION
# author: A-shan
# desc: One bark, one position, cascading flips. Day 001 of Yorimichi Arcade.
# version: 2.0
import pyxel as p
from collections import deque
from pathlib import Path

BOARDS=[
 ([".##..",".....","#.##.",".####","#.#.."],[]),
 ([".#.#.",".##.#","...##","....#","#.##."],[3,6,15,19]),
 ([".#..#.","....#.","......","#.....","...###","###.#."],[6,8,12,16,22,32,33]),
 ([".##.##.",".##....","...#.##","..####.","...#...",".##.#..","..#.#.."],[5,14,18,28,29,33,35,36,45,47]),
 (["...#..#.","#...#.#.","....###.","#...##..","#.#..#.#","###...#.","#.####..",".##..#.."],[12,14,19,22,23,27,29,31,35,36,40,41,44,48,53])]
W,H=224,300
BLUE,YELLOW,PURPLE,GOLD=0,1,2,3
PALETTE=[0x6EA9E7,0xFEFA71,0x756172,0xC59305]
def neighbors(a,n):
    x,y=a%n,a//n
    return [ny*n+nx for nx,ny in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)) if 0<=nx<n and 0<=ny<n]
def parents(w,s,n):
    prev={s:None};q=deque([s])
    while q:
        a=q.popleft()
        for b in neighbors(a,n):
            if b not in w and b not in prev:prev[b]=a;q.append(b)
    return prev
def route(w,s,g,n):
    prev=parents(w,s,n)
    if g not in prev:return None
    out=[]
    while g!=s:out.append(g);g=prev[g]
    return out[::-1]
def waves(at,n,relays):
    # Cross-neighbors flip once; marked relay tiles emit the next wave.
    seen={at,0,n*n-1};front={at};out=[]
    while front:
        nxt={b for a in front for b in neighbors(a,n)}-seen
        if not nxt:break
        out.append(sorted(nxt));seen|=nxt;front=nxt&relays
    return out
def load_board(stage):
    rows,relay=BOARDS[stage];n=len(rows)
    return n,{i for i,c in enumerate(''.join(rows)) if c=='#'},set(relay)
def solve(stage):
    n,w,rel=load_board(stage);g=n*n-1
    before=parents(w,0,n);assert g not in before
    return [a for a in before if a!=0 and route(w^{b for wave in waves(a,n,rel) for b in wave},a,g,n) is not None]
def verify():
    for stage in range(len(BOARDS)):
        ans=solve(stage);assert len(ans)==1,(stage,ans)
        n,w,rel=load_board(stage)
        if stage:assert len(waves(ans[0],n,rel))>=stage+1

TEXT={
 'tag':('ワンと鳴く位置を選べ','ONE BARK. ONE PLACE.'),
 'stage':('ステージ','STAGE'),
 'select':('通れるマスをひとつ選ぶ','TAP ONE REACHABLE TILE'),
 'auto':('犬は自動で進むよ','THE DOG WALKS AUTOMATICALLY'),
 'relay':('◆は連鎖するマス','DIAMOND = RELAY TILE'),
 'basic':('上下左右のマスを反転','FLIP THE FOUR NEIGHBORS'),
 'again':('もう一度','TRY AGAIN'),
 'rule':('上下左右が反転、◆で連鎖','FLIP NEIGHBORS; RELAYS ECHO'),
 'once':('各マスの反転は一度だけ','EACH TILE FLIPS ONLY ONCE'),
 'walking':('ワンの位置へ移動中','WALKING TO BARK POSITION'),
 'bark':('ワン！','WAN!'),
 'chain':('連鎖','WAVE'),
 'running':('ゴールへ移動中','WALKING TO GOAL'),
 'wrong':('ゴールまでの道がない！','NO ROUTE TO GOAL!'),
 'retry':('別の位置で再挑戦しよう','TRY A DIFFERENT POSITION'),
 'blocked':('最初に行ける場所を選んで','CHOOSE A REACHABLE TILE'),
 'clear':('ステージクリア！','STAGE CLEAR!'),
 'all':('全ステージクリア！','ALL CLEAR!'),
 'found':('ただひとつの位置、発見！','THE ONE POSITION FOUND.'),
 'reset':('やり直す','RESET'),
 'next':('次へ','NEXT'),
 'replay':('最初から','REPLAY'),
 'ready':('位置を選択','CHOOSE POSITION'),
 'wait':('自動進行中','AUTO PLAY'),
 'count':('反転','FLIPS'),
 'try':('挑戦','TRIES'),
 'total':('合計挑戦','TOTAL TRIES'),
}

DOG=[
"......PP....",".....PGGP...",".....PGGPP..","..P..PGGGGP.",".P.PPGGPGGPP",
".PGGGGGGGGP.","..PGYGGGGGP.","..PGGGGGGP..","...PPGPGPP..","...P.P.P.P..","...P.P.P.P.."]
def dog(x,y,scale=1,face=1):
    cols={"P":PURPLE,"G":GOLD,"Y":YELLOW}
    for j,row in enumerate(DOG):
        for i,c in enumerate(row):
            if c in cols:p.rect(x+(i if face>0 else 11-i)*scale,y+j*scale,scale,scale,cols[c])

class Game:
    def __init__(self):
        verify();p.init(W,H,title="ONE POSITION | Day 001",fps=30,display_scale=2)
        p.colors[:]=PALETTE*4;p.mouse(True)
        self.font=p.Font(str(Path(__file__).with_name("jp.bdf")))
        self.stage=0;self.total=0;self.tries=0;self.lang=0;self.reset()
        p.run(self.update,self.draw)
    def tr(self,k):return TEXT[k][self.lang]
    def put(self,x,y,s,col=PURPLE,center=False):
        font=self.font if self.lang==0 else None
        width=font.text_width(s) if font else len(s)*4
        p.text(x-width//2 if center else x,y,s,col,font)
    def label(self,x,y,w,h,s,fill=YELLOW,ink=PURPLE):
        p.rect(x+2,y+2,w,h,PURPLE);p.rect(x,y,w,h,fill);p.rectb(x,y,w,h,ink)
        self.put(x+w//2,y+(h-(11 if self.lang==0 else 6))//2,s,ink,True)
    def reset(self):
        self.n,self.walls,self.relays=load_board(self.stage)
        self.available=set(parents(self.walls,0,self.n))-{0}
        self.pos=0;self.selected=None;self.phase="select";self.face=1
        self.path=deque();self.pending=deque();self.changed=set();self.wave=0
        self.tick=0;self.notice=0;self.last=set();self.cell=min(30,160//self.n)
        self.left=(W-self.cell*self.n)//2;self.top=64
    def advance(self):
        if self.phase!="done":return
        self.total+=self.tries
        if self.stage==len(BOARDS)-1:self.stage=0;self.total=0
        else:self.stage+=1
        self.tries=0;self.reset()
    def select(self,a):
        if self.phase!="select":return
        if a not in self.available:self.notice=45;return
        self.tries+=1;self.selected=a
        self.path=deque(route(self.walls,0,a,self.n))
        self.pending=deque(waves(a,self.n,self.relays));self.phase="walking";self.tick=0
    def move_one(self):
        if self.path:
            nxt=self.path.popleft()
            if nxt%self.n!=self.pos%self.n:self.face=1 if nxt%self.n>self.pos%self.n else -1
            self.pos=nxt
    def simulate(self):
        if self.notice:self.notice-=1
        if self.tick:self.tick-=1;return
        if self.phase=="walking":
            if self.path:self.move_one();self.tick=3
            else:self.phase="bark";self.tick=10
        elif self.phase=="bark":
            self.phase="chain";self.tick=0
        elif self.phase=="chain":
            if self.pending:
                self.last=set(self.pending.popleft());self.changed|=self.last
                self.walls^=self.last;self.wave+=1;self.tick=12
            else:
                self.last=set()
                after=route(self.walls,self.pos,self.n*self.n-1,self.n)
                if after is None:self.phase="wrong"
                else:self.path=deque(after);self.phase="running"
        elif self.phase=="running":
            if self.path:self.move_one();self.tick=3
            else:self.phase="done"
    def click(self,x,y):
        if 177<=x<218 and 10<=y<34:self.lang=1-self.lang;return
        if 12<=x<100 and 268<=y<292:self.reset();return
        if 110<=x<212 and 268<=y<292:
            if self.phase=="done":self.advance()
            elif self.phase=="wrong":self.reset()
            return
        if self.left<=x<self.left+self.cell*self.n and self.top<=y<self.top+self.cell*self.n:
            self.select((y-self.top)//self.cell*self.n+(x-self.left)//self.cell)
    def update(self):
        if p.btnp(p.KEY_L):self.lang=1-self.lang
        if p.btnp(p.KEY_R):self.reset();return
        if p.btnp(p.KEY_N) or p.btnp(p.KEY_RETURN):self.advance();return
        if p.btnp(p.MOUSE_BUTTON_LEFT):self.click(p.mouse_x,p.mouse_y)
        self.simulate()
    def draw(self):
        p.cls(BLUE);p.rect(0,0,W,7,YELLOW)
        p.rect(9,10,36,34,YELLOW);p.rect(20,15,12,4,GOLD);p.rect(27,15,5,22,GOLD);p.rect(19,36,20,4,GOLD)
        p.text(51,11,"YORIMICHI ARCADE / 001",PURPLE)
        p.text(51,22,"O N E   P O S I T I O N",PURPLE)
        p.line(50,32,173,32,PURPLE)
        self.put(51,35,self.tr("tag"))
        p.rect(177,10,40,23,YELLOW);p.rectb(177,10,40,23,PURPLE)
        p.text(181,18,"JP / EN",PURPLE)
        p.rect(181 if self.lang==0 else 201,26,9,2,GOLD)
        self.put(12,49,self.tr("stage")+(" %02d/%02d"%(self.stage+1,len(BOARDS))))
        p.rect(173,48,39,12,GOLD if self.phase=="select" else YELLOW)
        p.text(177,52,"WAN: "+("1" if self.phase=="select" else "0"),PURPLE)
        p.rectb(self.left-3,self.top-3,self.cell*self.n+6,self.cell*self.n+6,PURPLE)
        for a in range(self.n*self.n):
            c=self.cell;x=self.left+a%self.n*c;y=self.top+a//self.n*c
            if a in self.walls:
                z=max(2,c//5);p.rect(x+z,y+z,c-2*z,c-2*z,PURPLE)
                p.line(x+z+2,y+z+2,x+c-z-2,y+z+2,BLUE)
            else:
                p.rect(x+1,y+1,c-2,c-2,YELLOW)
                if a in self.available and self.phase=="select":p.pset(x+c//2,y+c//2,GOLD)
            if a==0 or a==self.n*self.n-1:
                p.rectb(x+2,y+2,c-4,c-4,GOLD);p.text(x+3,y+3,"S" if a==0 else "G",PURPLE)
            if a in self.relays:
                cx=x+c//2;cy=y+c//2;r=max(3,c//5)
                p.line(cx-r,cy,cx,cy-r,GOLD);p.line(cx,cy-r,cx+r,cy,GOLD)
                p.line(cx+r,cy,cx,cy+r,GOLD);p.line(cx,cy+r,cx-r,cy,GOLD)
                p.pset(cx,cy,GOLD)
            if a==self.selected:p.rectb(x+1,y+1,c-2,c-2,GOLD)
            if a in self.last:p.rectb(x+2,y+2,c-4,c-4,BLUE if self.tick%4<2 else GOLD)
        c=self.cell;x=self.left+self.pos%self.n*c;y=self.top+self.pos//self.n*c
        scale=2 if c>=28 else 1
        dog(x+(c-12*scale)//2,y+(c-11*scale)//2,scale,self.face)
        if self.phase=="select":
            s1=self.tr("blocked" if self.notice else "select");s2=self.tr("rule" if self.relays else "basic")
        elif self.phase=="walking":s1=self.tr("walking");s2=self.tr("auto")
        elif self.phase in ("bark","chain"):s1=self.tr("bark")+" "+self.tr("chain")+" "+str(self.wave);s2=self.tr("once")
        elif self.phase=="running":s1=self.tr("running");s2=self.tr("count")+" "+str(len(self.changed))
        elif self.phase=="wrong":s1=self.tr("wrong");s2=self.tr("retry")
        else:
            s1=self.tr("all" if self.stage==len(BOARDS)-1 else "clear")
            s2=self.tr("total")+" "+str(self.total+self.tries) if self.stage==len(BOARDS)-1 else self.tr("found")
        self.put(W//2,225,s1,center=True);self.put(W//2,239,s2,center=True)
        if self.relays:
            self.put(12,253,self.tr("relay"))
        else:self.put(12,253,self.tr("auto"))
        self.put(194,253,self.tr("try")+" "+str(self.tries),center=True)
        self.label(12,268,88,24,self.tr("reset"))
        if self.phase=="done":self.label(110,268,102,24,self.tr("replay" if self.stage==len(BOARDS)-1 else "next"),GOLD,YELLOW)
        else:self.label(110,268,102,24,self.tr("ready" if self.phase=="select" else "again" if self.phase=="wrong" else "wait"),BLUE,PURPLE)

if __name__=="__main__":Game()
