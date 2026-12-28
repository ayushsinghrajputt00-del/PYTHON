"""Random Motion Studio — generative animation playground.
Run with: python main.py
Requires only Python's standard library and Tkinter.
"""
from __future__ import annotations
import colorsys, math, random, time, tkinter as tk
from dataclasses import dataclass

WIDTH, HEIGHT = 1100, 720
BG = "#080b14"
TAU = math.tau

def hue_color(hue: float, saturation: float = .78, value: float = 1.0) -> str:
    r, g, b = colorsys.hsv_to_rgb(hue % 1.0, saturation, value)
    return f"#{int(r*255):02x}{int(g*255):02x}{int(b*255):02x}"

@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    radius: float
    hue: float
    life: float = 1.0

class RandomMotionStudio:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        root.title("Random Motion Studio | Python Generative Art")
        root.geometry(f"{WIDTH}x{HEIGHT}")
        root.minsize(760, 520)
        root.configure(bg=BG)
        self.canvas = tk.Canvas(root, bg=BG, highlightthickness=0, cursor="crosshair")
        self.canvas.pack(fill="both", expand=True)
        self.width, self.height = WIDTH, HEIGHT
        self.center_x, self.center_y = WIDTH/2, HEIGHT/2
        self.mode, self.paused, self.running = 1, False, True
        self.particles: list[Particle] = []
        self.fireworks: list[list[Particle]] = []
        self.stars: list[tuple[float,float,float,float]] = []
        self.start_time = self.last_time = time.perf_counter()
        self.hue_shift = 0.0
        self._seed_stars()
        self._seed_particles(145)
        self._bind_controls()
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.animate()

    def _bind_controls(self) -> None:
        for key in "1234":
            self.root.bind(key, lambda _e, k=int(key): self.set_mode(k))
        self.root.bind("<space>", self.toggle_pause)
        self.root.bind("r", self.regenerate)
        self.root.bind("R", self.regenerate)
        self.root.bind("c", self.clear_effects)
        self.root.bind("C", self.clear_effects)
        self.root.bind("<Escape>", lambda _e: self.close())
        self.canvas.bind("<Button-1>", self.pointer_firework)
        self.canvas.bind("<Configure>", self.resize)

    def _seed_stars(self) -> None:
        self.stars = [(random.random(), random.random(), random.uniform(.5,1.8), random.uniform(0,TAU)) for _ in range(125)]

    def _seed_particles(self, count: int) -> None:
        self.particles = []
        for _ in range(count):
            angle, speed = random.uniform(0,TAU), random.uniform(.25,1.7)
            self.particles.append(Particle(random.uniform(0,self.width), random.uniform(0,self.height),
                math.cos(angle)*speed, math.sin(angle)*speed, random.uniform(1.2,3.8), random.random()))

    def resize(self, event: tk.Event) -> None:
        self.width, self.height = max(1,event.width), max(1,event.height)
        self.center_x, self.center_y = self.width/2, self.height/2

    def set_mode(self, mode: int) -> None:
        self.mode = mode
        self.fireworks.clear()
        self.particles.clear()
        if mode in (1,4):
            self._seed_particles(145 if mode == 1 else 95)

    def toggle_pause(self, _event=None) -> None:
        self.paused = not self.paused

    def regenerate(self, _event=None) -> None:
        self._seed_stars()
        self._seed_particles(145)
        self.fireworks.clear()

    def clear_effects(self, _event=None) -> None:
        self.fireworks.clear()
        self.particles.clear()

    def pointer_firework(self, event: tk.Event) -> None:
        self._explode(float(event.x), float(event.y), random.random())

    def _explode(self, x: float, y: float, hue: float) -> None:
        sparks = []
        for _ in range(random.randint(42,76)):
            angle, speed = random.uniform(0,TAU), random.uniform(1.1,5.2)
            sparks.append(Particle(x,y,math.cos(angle)*speed,math.sin(angle)*speed,
                random.uniform(1.1,3.0),(hue+random.uniform(-.08,.08))%1,random.uniform(.75,1)))
        self.fireworks.append(sparks)

    def draw_background(self, elapsed: float) -> None:
        c = self.canvas
        c.delete("all")
        c.create_rectangle(0,0,self.width,self.height,fill=BG,outline="")
        for xr,yr,radius,phase in self.stars:
            pulse=.45+.55*abs(math.sin(elapsed*.8+phase))
            x,y=xr*self.width,yr*self.height
            r=radius*pulse
            c.create_oval(x-r,y-r,x+r,y+r,fill="#7184a8",outline="")

    def draw_header(self, fps: float) -> None:
        c=self.canvas
        labels={1:"01  PARTICLE FIELD",2:"02  ORBITAL DANCE",3:"03  FIREWORKS",4:"04  FLOW FIELD"}
        c.create_text(30,25,anchor="nw",text="RANDOM MOTION STUDIO",fill="#e8edff",font=("Segoe UI",16,"bold"))
        c.create_text(31,52,anchor="nw",text="GENERATIVE ART / PYTHON + TKINTER",fill="#7585a8",font=("Consolas",8))
        c.create_text(self.width-30,29,anchor="ne",text=labels[self.mode],fill="#91e7ff",font=("Consolas",10,"bold"))
        c.create_text(self.width-30,50,anchor="ne",text=f"{fps:02.0f} FPS | {len(self.particles):03d} PARTICLES",fill="#7585a8",font=("Consolas",8))
        c.create_text(self.width/2,self.height-22,text="1-4 SCENES   SPACE PAUSE   R REGENERATE   CLICK FIREWORK   C CLEAR   ESC EXIT",fill="#7785a0",font=("Consolas",8))
        if self.paused:
            c.create_text(self.center_x,self.center_y,text="PAUSED",fill="#ffffff",font=("Segoe UI",24,"bold"))

    def update_particle_field(self, dt: float) -> None:
        for p in self.particles:
            p.x+=p.vx*dt*60; p.y+=p.vy*dt*60
            if p.x < -8: p.x=self.width+8
            if p.x > self.width+8: p.x=-8
            if p.y < -8: p.y=self.height+8
            if p.y > self.height+8: p.y=-8
        for i,a in enumerate(self.particles):
            for b in self.particles[i+1:]:
                dx,dy=a.x-b.x,a.y-b.y
                d2=dx*dx+dy*dy
                if d2 < 105*105:
                    distance=math.sqrt(d2); alpha=1-distance/105
                    color=hue_color((a.hue+b.hue)/2+self.hue_shift,.55,.55+alpha*.35)
                    self.canvas.create_line(a.x,a.y,b.x,b.y,fill=color,width=max(1,alpha*1.3))
        for p in self.particles:
            r=p.radius
            self.canvas.create_oval(p.x-r,p.y-r,p.x+r,p.y+r,fill=hue_color(p.hue+self.hue_shift),outline="")

    def update_orbits(self, elapsed: float) -> None:
        cx,cy=self.center_x,self.center_y
        scale=min(self.width,self.height)*.34
        for factor in (1,.68,.36):
            r=scale*factor
            self.canvas.create_oval(cx-r,cy-r,cx+r,cy+r,outline="#24304a")
        self.canvas.create_oval(cx-8,cy-8,cx+8,cy+8,fill="#f6d98b",outline="")
        for i in range(13):
            orbit=.18+(i%5)*.17
            speed=(.25+(i%4)*.11)*(1 if i%2 else -1)
            angle=elapsed*speed+i*1.71
            x=cx+math.cos(angle)*scale*orbit
            y=cy+math.sin(angle)*scale*orbit*(.58+(i%3)*.12)
            r=2.5+(i%4)*1.2
            color=hue_color(i/13+self.hue_shift,.62,1)
            self.canvas.create_line(cx,cy,x,y,fill="#1c2940")
            self.canvas.create_oval(x-r-5,y-r-5,x+r+5,y+r+5,outline="#25344d")
            self.canvas.create_oval(x-r,y-r,x+r,y+r,fill=color,outline="")

    def update_fireworks(self, dt: float) -> None:
        if random.random()<.045 and len(self.fireworks)<5:
            self._explode(random.uniform(self.width*.12,self.width*.88),
                random.uniform(self.height*.16,self.height*.68),random.random())
        alive=[]
        for sparks in self.fireworks:
            for p in sparks:
                p.x+=p.vx*dt*60; p.y+=p.vy*dt*60
                p.vy+=.045*dt*60; p.vx*=.992; p.vy*=.992; p.life-=dt*.48
                if p.life>0:
                    r=p.radius*max(.25,p.life)
                    self.canvas.create_oval(p.x-r,p.y-r,p.x+r,p.y+r,
                        fill=hue_color(p.hue+self.hue_shift,.72,p.life),outline="")
            sparks=[p for p in sparks if p.life>0]
            if sparks: alive.append(sparks)
        self.fireworks=alive

    def update_flow_field(self, dt: float, elapsed: float) -> None:
        for p in self.particles:
            angle=(math.sin(p.x*.004+elapsed*.55)+math.cos(p.y*.005-elapsed*.42)+math.sin((p.x+p.y)*.002))*1.7
            p.vx+=(math.cos(angle)-p.vx)*.035
            p.vy+=(math.sin(angle)-p.vy)*.035
            ox,oy=p.x,p.y
            p.x+=p.vx*dt*90; p.y+=p.vy*dt*90
            if not (0<=p.x<=self.width and 0<=p.y<=self.height):
                p.x=random.uniform(0,self.width); p.y=random.uniform(0,self.height)
            self.canvas.create_line(ox,oy,p.x,p.y,fill=hue_color(p.hue+self.hue_shift,.68,.88),width=1.2)

    def animate(self) -> None:
        if not self.running: return
        now=time.perf_counter()
        dt=min(now-self.last_time,.04)
        self.last_time=now
        elapsed=now-self.start_time
        if not self.paused:
            self.hue_shift=(self.hue_shift+dt*.035)%1
            self.draw_background(elapsed)
            if self.mode==1: self.update_particle_field(dt)
            elif self.mode==2: self.update_orbits(elapsed)
            elif self.mode==3: self.update_fireworks(dt)
            elif self.mode==4: self.update_flow_field(dt,elapsed)
        self.draw_header(1/dt if dt>0 else 0)
        self.root.after(16,self.animate)

    def close(self) -> None:
        self.running=False
        self.root.destroy()

def main() -> None:
    root=tk.Tk()
    RandomMotionStudio(root)
    root.mainloop()

if __name__=="__main__":
    main()
