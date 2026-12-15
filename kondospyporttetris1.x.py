#!/usr/bin/env python3
# AC Kondo's Py Tetris Port 0.1 | © AC Kondo 1999–2026
# Original Tetris created by Alexey Pajitnov, June 6, 1984.
# Tetris brand and related rights belong to their respective owners, including The Tetris Company.
# Unofficial fan project; not affiliated with or endorsed by The Tetris Company.
import random
from array import array
import pygame as pg

W,H,C = 800,600,24
COLS,ROWS = 10,20
FPS=60
GRAVITY=(48,43,38,33,28,23,18,13,8,6,5,5,5,4,4,4,3,3,3,2,2,2,2,2,2,2,2,2,2,1)
SHAPES=[[(0,1),(1,1),(2,1),(3,1)],[(1,0),(2,0),(1,1),(2,1)],[(1,0),(0,1),(1,1),(2,1)],[(1,0),(2,0),(0,1),(1,1)],[(0,0),(1,0),(1,1),(2,1)],[(0,0),(0,1),(1,1),(2,1)],[(2,0),(0,1),(1,1),(2,1)]]
COLORS=[(75,220,240),(240,210,65),(180,95,235),(65,210,100),(235,70,85),(75,110,245),(245,150,60)]

def rotate(shape,kind):
    if kind==1:return shape[:]
    n=3 if kind==0 else 2
    return [(n-y,x) for x,y in shape]

class Game:
    def __init__(self):
        self.board=[[None]*COLS for _ in range(ROWS)]
        self.score=self.lines=self.level=self.timer=0
        self.over=False
        self.next=random.randrange(7)
        self.spawn()
    def spawn(self):
        self.kind=self.next; self.next=random.randrange(7)
        self.shape=SHAPES[self.kind][:]; self.x=3; self.y=-1; self.timer=0
        self.over=not self.valid(self.shape,self.x,self.y)
    def valid(self,shape,x,y):
        return all(0<=x+a<COLS and y+b<ROWS and (y+b<0 or self.board[y+b][x+a] is None) for a,b in shape)
    def move(self,dx):
        if self.valid(self.shape,self.x+dx,self.y):self.x+=dx
    def turn(self):
        s=rotate(self.shape,self.kind)
        if self.valid(s,self.x,self.y):self.shape=s
    def fall(self,soft=False):
        if self.valid(self.shape,self.x,self.y+1):
            self.y+=1
            if soft:self.score+=1
            return
        if any(self.y+b<0 for a,b in self.shape):self.over=True;return True
        for a,b in self.shape:self.board[self.y+b][self.x+a]=self.kind
        remaining=[r for r in self.board if None in r]
        n=ROWS-len(remaining)
        self.board=[[None]*COLS for _ in range(n)]+remaining
        self.score+=(0,40,100,300,1200)[n]*(self.level+1)
        self.lines+=n;self.level=self.lines//10
        self.spawn()
        return True

def make_ost():
    """Original looping chiptune, synthesized entirely in memory."""
    rate=22050
    # Korobeiniki: traditional public-domain melody (Type A style).
    melody=[(76,2),(71,1),(72,1),(74,2),(72,1),(71,1),(69,2),(69,1),(72,1),(76,2),(74,1),(72,1),(71,3),(72,1),(74,2),(76,2),(72,2),(69,2),(69,2),(0,2),(74,3),(77,1),(81,2),(79,1),(77,1),(76,3),(72,1),(76,2),(74,1),(72,1),(71,2),(71,1),(72,1),(74,2),(76,2),(72,2),(69,2),(69,2)]
    samples=array('h')
    for n,d in melody:
        beat=int(rate*0.145*d)
        f=440*2**((n-69)/12)
        for i in range(beat):
            t=i/rate
            env=min(1,i/80,(beat-i)/300)
            lead=1 if (t*f)%1<0.25 else -1
            low=4*abs((t*f/4)%1-0.5)-1
            samples.append(int(env*(2300*lead+1100*low)) if n else 0)
    return pg.mixer.Sound(buffer=samples.tobytes())

def make_impact():
    import math
    rate=22050
    samples=array('h')
    for i in range(int(rate*0.14)):
        t=i/rate
        phase=2*math.pi*(115*t-270*t*t)
        samples.append(int(11000*math.sin(phase)*math.exp(-30*t)))
    return pg.mixer.Sound(buffer=samples.tobytes())

def main():
    pg.mixer.pre_init(22050,-16,1,512)
    pg.init(); screen=pg.display.set_mode((W,H));pg.display.set_caption("AC Kondo's Py Tetris Port 0.1")
    clock=pg.time.Clock();font=pg.font.SysFont('monospace',24,bold=True);small=pg.font.SysFont('monospace',16)
    g=Game();paused=False;running=True;held=0;das=0;acc=0
    menu=True; selected=0; muted=False; help_screen=False
    ost=None; impact=None; music_channel=None
    try:
        if pg.mixer.get_init()==(22050,-16,1):
            ost=make_ost();impact=make_impact();music_channel=pg.mixer.Channel(0);pg.mixer.set_reserved(1)
    except (pg.error, ValueError):
        ost=None
    def toggle_music():
        nonlocal muted
        muted=not muted
        if ost: ost.set_volume(0 if muted else 1)

    def text(s,x,y,f=font,color=(235,240,255)):
        screen.blit(f.render(s,True,color),(x,y))
    def block(x,y,k):
        r=pg.Rect(x,y,C,C);col=COLORS[k];pg.draw.rect(screen,col,r.inflate(-2,-2));pg.draw.line(screen,(255,255,255),(x+3,y+3),(x+C-4,y+3),2);pg.draw.rect(screen,(20,25,45),r.inflate(-10,-10),2)
    while running:
        elapsed=min(clock.tick(FPS),100);acc+=elapsed
        for e in pg.event.get():
            if e.type==pg.QUIT:running=False
            if e.type==pg.KEYDOWN:
                if e.key==pg.K_m:toggle_music();continue
                if menu:
                    if help_screen:
                        if e.key in (pg.K_ESCAPE,pg.K_RETURN):help_screen=False
                    elif e.key==pg.K_ESCAPE:running=False
                    elif e.key in (pg.K_UP,pg.K_DOWN):selected=(selected+(-1 if e.key==pg.K_UP else 1))%4
                    elif e.key in (pg.K_RETURN,pg.K_SPACE):
                        if selected==0:g=Game();menu=False;paused=False;held=das=0;acc=0
                        elif selected==1:toggle_music()
                        elif selected==2:help_screen=True
                        else:running=False
                    continue
                if e.key==pg.K_ESCAPE:menu=True;held=das=0;acc=0
                elif e.key==pg.K_r:g=Game();paused=False;held=das=0
                elif e.key==pg.K_p:paused=not paused
                elif not paused and not g.over:
                    if e.key in (pg.K_LEFT,pg.K_RIGHT):held=-1 if e.key==pg.K_LEFT else 1;das=0;g.move(held)
                    elif e.key in (pg.K_UP,pg.K_x):g.turn()
                    elif e.key==pg.K_z:
                        s=g.shape
                        for _ in range(3):s=rotate(s,g.kind)
                        if g.valid(s,g.x,g.y):g.shape=s
            if e.type==pg.KEYUP and ((e.key==pg.K_LEFT and held==-1) or (e.key==pg.K_RIGHT and held==1)):held=das=0
        if music_channel is not None:
            if menu or paused or g.over or muted:
                if music_channel.get_busy():music_channel.stop()
            elif not music_channel.get_busy():music_channel.play(ost,loops=-1)
        while acc>=1000/FPS:
            acc-=1000/FPS
            if menu or paused or g.over:continue
            keys=pg.key.get_pressed()
            if held:
                das+=1
                if das>=16 and (das-16)%6==0:g.move(held)
            soft=keys[pg.K_DOWN];g.timer+=1
            interval=GRAVITY[min(g.level,29)]
            if soft:interval=min(interval,2)
            if g.timer>=interval:
                g.timer=0
                if g.fall(soft) and impact is not None:impact.play()
        if menu:
            screen.fill((12,15,30))
            title=pg.font.SysFont('monospace',48,bold=True)
            def center(label,y,f=font,color=(235,240,255)):
                img=f.render(label,True,color);screen.blit(img,((W-img.get_width())//2,y))
            center("AC KONDO'S PY TETRIS PORT",65,pg.font.SysFont('monospace',36,bold=True),(110,180,255))
            center('VERSION 0.1',130)
            if help_screen:
                for i,label in enumerate(['LEFT / RIGHT: MOVE','UP / X / Z: ROTATE','DOWN: SOFT DROP','P: PAUSE   R: RESTART','M: MUSIC   ESC: MENU','ENTER / ESC: BACK']):center(label,205+i*40,small)
            else:
                for i,label in enumerate(['PLAY','MUSIC: '+('UNAVAILABLE' if ost is None else 'OFF' if muted else 'ON'),'HELP','EXIT']):
                    if i==selected:pg.draw.rect(screen,(40,65,110),(235,205+i*58,330,46),border_radius=4)
                    center(('> ' if i==selected else '')+label,215+i*58)
                center('ARROWS + ENTER',465,small)
            center('© AC Kondo 1999–2026',510,small)
            center('Original Tetris: Alexey Pajitnov — June 6, 1984',535,small)
            center('Tetris rights: The Tetris Company | Unofficial fan project',560,small)
            pg.display.flip();continue
        screen.fill((12,15,30));text("AC KONDO'S PY",36,32);text("TETRIS PORT",36,62);text("VERSION 0.1",36,94,small,(110,180,255))
        ox,oy=280,60
        pg.draw.rect(screen,(105,125,180),(ox-4,oy-4,C*COLS+8,C*ROWS+8),4)
        pg.draw.rect(screen,(4,6,14),(ox,oy,C*COLS,C*ROWS))
        for y,row in enumerate(g.board):
            for x,k in enumerate(row):
                if k is not None:block(ox+x*C,oy+y*C,k)
        if not g.over:
            for a,b in g.shape:
                if g.y+b>=0:block(ox+(g.x+a)*C,oy+(g.y+b)*C,g.kind)
        text('SCORE',550,65);text(str(g.score).zfill(7),550,100)
        text('LINES',550,155);text(str(g.lines),550,190)
        text('LEVEL',550,245);text(str(g.level),550,280)
        text('NEXT',550,335)
        for a,b in SHAPES[g.next]:block(560+a*C,375+b*C,g.next)
        for i,s in enumerate(['LEFT/RIGHT: MOVE','UP/X/Z: ROTATE','DOWN: SOFT DROP','P: PAUSE','R: RESTART','M: MUSIC','ESC: MENU']):text(s,36,160+i*30,small)
        text('60 FPS TARGET',550,480,small);text('© AC Kondo 1999–2026',36,565,small)
        if paused or g.over:
            pg.draw.rect(screen,(15,20,40),(ox,250,240,90));text('GAME OVER' if g.over else 'PAUSED',ox+25,265);text('R: Restart' if g.over else 'P: Resume',ox+25,300,small)
        pg.display.flip()
    pg.quit()

if __name__=='__main__':main()
