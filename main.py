"""MotionLab Pro: interactive generative-art and particle simulation studio."""
from __future__ import annotations
import colorsys, json, math, random, time, tkinter as tk
from tkinter import ttk, filedialog, messagebox
from dataclasses import dataclass, asdict
from pathlib import Path

BG="#080d18"; PANEL="#101a2b"; TEXT="#e7efff"; MUTED="#8292ad"; TAU=math.tau
SCENES=("Particle Network","Orbital System","Fireworks Lab","Flow Field","Boids Flocking","Wave Interference","Gravity Sandbox","3D Starfield","3D Shape Inspector")
PALETTES=("Aurora","Spectrum","Ember","Ice")

def colour(h,s=.8,v=1):
    r,g,b=colorsys.hsv_to_rgb(h%1,s,v)
    return f"#{int(r*255):02x}{int(g*255):02x}{int(b*255):02x}"

@dataclass
class Dot:
    x:float; y:float; vx:float; vy:float; hue:float
    life:float=1.0; size:float=2.0

class MotionLab:
    def __init__(self,root):
        self.root=root; root.title("MotionLab Pro | Generative Simulation Studio")
        root.geometry("1280x820"); root.minsize(920,620); root.configure(bg=BG)
        self.mode=tk.StringVar(value=SCENES[0]); self.count=tk.IntVar(value=115)
        self.speed=tk.DoubleVar(value=1.0); self.palette=tk.StringVar(value=PALETTES[0])
        self.trails=tk.BooleanVar(value=False); self.paused=False; self.running=True
        self.w=900; self.h=700; self.dots=[]; self.sparks=[]; self.stars=[]; self.gravity_center=(450,350); self.hue=0
        self.camera_yaw=0.0; self.camera_pitch=0.0; self.camera_x=0.0; self.camera_y=0.0; self.camera_zoom=1.0
        self.auto_rotate=tk.BooleanVar(value=False); self.drag_origin=None
        self.shape_type=tk.StringVar(value="Cube"); self.place_shapes=tk.BooleanVar(value=False)
        self.objects=[]
        self.started=time.perf_counter(); self.last=self.started; self.frames=0; self.fps=0
        self._build_ui(); self._seed(); self._bind()
        root.protocol("WM_DELETE_WINDOW",self.close); self.tick()

    def _build_ui(self):
        top=tk.Frame(self.root,bg=BG); top.pack(fill="x",padx=18,pady=(14,8))
        tk.Label(top,text="MOTIONLAB",bg=BG,fg=TEXT,font=("Segoe UI",21,"bold")).pack(side="left")
        tk.Label(top,text="PRO  /  GENERATIVE SIMULATION STUDIO",bg=BG,fg=MUTED,font=("Consolas",9)).pack(side="left",padx=16,pady=(9,0))
        self.status=tk.Label(top,text="INITIALISING",bg=BG,fg="#70e1c1",font=("Consolas",9)); self.status.pack(side="right",pady=8)
        body=tk.Frame(self.root,bg=BG); body.pack(fill="both",expand=True,padx=18,pady=(0,14))
        side=tk.Frame(body,bg=PANEL,width=245); side.pack(side="left",fill="y",padx=(0,12)); side.pack_propagate(False)
        tk.Label(side,text="CONTROL DECK",bg=PANEL,fg=TEXT,font=("Segoe UI",11,"bold")).pack(anchor="w",padx=16,pady=(17,12))
        self._label(side,"SIMULATION")
        self.scene_box=ttk.Combobox(side,textvariable=self.mode,values=SCENES,state="readonly")
        self.scene_box.pack(fill="x",padx=14,pady=(0,12)); self.scene_box.bind("<<ComboboxSelected>>",lambda e:self.change_scene())
        camera=tk.Frame(side,bg=PANEL); camera.pack(fill="x",padx=14,pady=(0,8))
        tk.Checkbutton(camera,text="Auto-rotate 3D camera",variable=self.auto_rotate,bg=PANEL,fg=TEXT,selectcolor="#263650",activebackground=PANEL,activeforeground=TEXT).pack(anchor="w")
        tk.Button(camera,text="RESET 3D CAMERA",command=self.reset_camera,bg="#263650",fg=TEXT,relief="flat",bd=0,pady=6).pack(fill="x",pady=(4,0))
        self._label(side,"OBJECTS & SHAPES")
        ttk.Combobox(side,textvariable=self.shape_type,values=("Cube","Sphere","Pyramid","Cone","Cylinder","Torus","Tetrahedron","Octahedron"),state="readonly").pack(fill="x",padx=14,pady=(0,5))
        tk.Checkbutton(side,text="Place shapes with canvas click",variable=self.place_shapes,bg=PANEL,fg=TEXT,selectcolor="#263650",activebackground=PANEL,activeforeground=TEXT).pack(anchor="w",padx=14,pady=2)
        tk.Button(side,text="＋  ADD SHAPE AT CENTRE",command=self.add_shape_center,bg="#263650",fg=TEXT,relief="flat",bd=0,pady=6).pack(fill="x",padx=14,pady=(3,4))
        tk.Button(side,text="CLEAR ALL SHAPES",command=self.clear_shapes,bg="#263650",fg=TEXT,relief="flat",bd=0,pady=6).pack(fill="x",padx=14,pady=(0,8))
        self._label(side,"PARTICLE COUNT")
        self.count_text=tk.Label(side,text=str(self.count.get()),bg=PANEL,fg="#8ee8ff",font=("Consolas",10))
        self.count_text.pack(anchor="e",padx=16)
        tk.Scale(side,from_=20,to=260,resolution=5,orient="horizontal",variable=self.count,command=self._count_changed,
                 bg=PANEL,fg=TEXT,troughcolor="#263650",highlightthickness=0,showvalue=False).pack(fill="x",padx=12)
        self._label(side,"SIMULATION SPEED")
        self.speed_text=tk.Label(side,text="1.00×",bg=PANEL,fg="#8ee8ff",font=("Consolas",10)); self.speed_text.pack(anchor="e",padx=16)
        tk.Scale(side,from_=.2,to=2.5,resolution=.05,orient="horizontal",variable=self.speed,command=self._speed_changed,
                 bg=PANEL,fg=TEXT,troughcolor="#263650",highlightthickness=0,showvalue=False).pack(fill="x",padx=12)
        self._label(side,"COLOUR PALETTE")
        ttk.Combobox(side,textvariable=self.palette,values=PALETTES,state="readonly").pack(fill="x",padx=14,pady=(0,10))
        tk.Checkbutton(side,text="Persistent trails",variable=self.trails,bg=PANEL,fg=TEXT,
                       selectcolor="#263650",activebackground=PANEL,activeforeground=TEXT).pack(anchor="w",padx=14,pady=5)
        tk.Frame(side,bg="#263650",height=1).pack(fill="x",padx=14,pady=12)
        for label,fn in (("▶  PLAY / PAUSE",self.toggle),("↻  REBUILD SCENE",self._seed),
                         ("✦  RANDOMISE",self.randomise),("▣  EXPORT FRAME",self.export),
                         ("SAVE PRESET",self.save_preset),("LOAD PRESET",self.load_preset)):
            tk.Button(side,text=label,command=fn,bg="#1c2b43",fg=TEXT,activebackground="#2b4264",
                      activeforeground="white",relief="flat",bd=0,pady=9,font=("Segoe UI",9,"bold")).pack(fill="x",padx=14,pady=3)
        tk.Label(side,text="SHORTCUTS\nSpace  Pause / resume\nR  Rebuild scene\nClick  Set gravity / burst\n1–8  Switch simulation\nEsc  Exit",justify="left",bg=PANEL,fg=MUTED,font=("Consolas",8)).pack(anchor="w",padx=16,pady=(14,8))
        stage=tk.Frame(body,bg="#050912",highlightbackground="#243650",highlightthickness=1)
        stage.pack(side="left",fill="both",expand=True)
        self.canvas=tk.Canvas(stage,bg="#050912",highlightthickness=0,cursor="crosshair")
        self.canvas.pack(fill="both",expand=True)
        self.canvas.bind("<Configure>",self.resize)
        self.canvas.bind("<ButtonPress-1>",self.canvas_press); self.canvas.bind("<ButtonPress-3>",self.canvas_pan_start); self.canvas.bind("<ButtonRelease-1>",self.canvas_release); self.canvas.bind("<ButtonRelease-3>",self.canvas_release)
        self.canvas.bind("<B1-Motion>",self.canvas_drag); self.canvas.bind("<B3-Motion>",self.canvas_pan); self.canvas.bind("<MouseWheel>",self.canvas_zoom)
        bottom=tk.Frame(self.root,bg=BG); bottom.pack(fill="x",padx=20,pady=(0,10))
        self.info=tk.Label(bottom,text="READY  |  EIGHT SIMULATION ENGINES  |  LIVE PARAMETERS",bg=BG,fg=MUTED,font=("Consolas",8))
        self.info.pack(side="left")
        tk.Label(bottom,text="PYTHON 3  •  TKINTER  •  NUMERICAL SIMULATION",bg=BG,fg="#52627e",font=("Consolas",8)).pack(side="right")

    def _label(self,parent,text):
        tk.Label(parent,text=text,bg=PANEL,fg=MUTED,font=("Consolas",8,"bold")).pack(anchor="w",padx=16,pady=(8,0))
    def _count_changed(self,v):
        self.count_text.config(text=str(int(float(v))))
    def _speed_changed(self,v):
        self.speed_text.config(text=f"{float(v):.2f}×")
    def _bind(self):
        self.root.bind("<space>",lambda e:self.toggle()); self.root.bind("r",lambda e:self._seed())
        for i in range(1,9):
            self.root.bind_all(f"<KeyPress-{i}>",lambda e,n=i:self.choose(n))
            self.root.bind_all(f"<KeyPress-KP_{i}>",lambda e,n=i:self.choose(n))
        self.root.bind("<Escape>",lambda e:self.close())
    def resize(self,e):
        self.w=max(1,e.width); self.h=max(1,e.height)
        if self.trails.get(): self.canvas.delete("all")
    def choose(self,n):
        self.mode.set(SCENES[n-1]); self.change_scene()
    def change_scene(self):
        self._seed()
        if self.mode.get()=="3D Shape Inspector":
            self.objects.clear()
            self.shape_type.set("Cube")
            self.add_shape_center()
            self.objects[-1]["size"]=115
            self.objects[-1]["spin"]=0.0
            self.canvas.configure(bg="#000000")
        else:
            self.canvas.configure(bg="#050912")
    def _seed(self):
        self.dots=[]; self.sparks=[]; self.canvas.delete("all")
        for _ in range(self.count.get()):
            a=random.random()*TAU; v=random.uniform(.3,1.7)
            self.dots.append(Dot(random.uniform(0,self.w),random.uniform(0,self.h),math.cos(a)*v,math.sin(a)*v,random.random(),1,random.uniform(1.3,3)))
        if self.mode.get()=="Gravity Sandbox":
            cx,cy=self.w/2,self.h/2
            for q in self.dots:
                dx=q.x-cx; dy=q.y-cy; r=max(35,math.hypot(dx,dy)); v=math.sqrt(5200/r)
                q.vx=-dy/r*v; q.vy=dx/r*v
            self.gravity_center=(cx,cy)
        self.stars=[(random.uniform(-1,1),random.uniform(-1,1),random.uniform(.04,1)) for _ in range(max(180,self.count.get()*2))]
        self.status.config(text="SCENE RESET")
    def randomise(self):
        self.hue=random.random(); self._seed()
    def toggle(self):
        self.paused=not self.paused; self.status.config(text="PAUSED" if self.paused else "RUNNING")
    def canvas_press(self,e):
        if self.mode.get() in ("3D Starfield","3D Shape Inspector"): self.drag_origin=(e.x,e.y)
        elif self.place_shapes.get(): self.add_shape(e.x,e.y)
        else: self.pointer(e)
    def canvas_release(self,e):
        self.drag_origin=None
    def canvas_drag(self,e):
        if self.mode.get() in ("3D Starfield","3D Shape Inspector") and self.drag_origin:
            ox,oy=self.drag_origin; self.camera_yaw+=(e.x-ox)*.008
            self.camera_pitch=max(-1.45,min(1.45,self.camera_pitch+(e.y-oy)*.008))
            self.drag_origin=(e.x,e.y)
    def canvas_pan_start(self,e):
        if self.mode.get()=="3D Shape Inspector": self.drag_origin=(e.x,e.y)
    def canvas_pan(self,e):
        if self.mode.get()=="3D Shape Inspector" and self.drag_origin:
            ox,oy=self.drag_origin; self.camera_x+=(e.x-ox); self.camera_y+=(e.y-oy)
            self.drag_origin=(e.x,e.y)
    def canvas_zoom(self,e):
        if self.mode.get()=="3D Shape Inspector":
            self.camera_zoom=max(.2,min(5.0,self.camera_zoom*(1.12 if e.delta>0 else 1/1.12)))
    def reset_camera(self):
        self.camera_yaw=0.0; self.camera_pitch=0.0; self.camera_x=0.0; self.camera_y=0.0; self.camera_zoom=1.0
        self.status.config(text="3D CAMERA RESET")
    def add_shape(self,x,y):
        size=115 if self.mode.get()=="3D Shape Inspector" else random.randint(24,43)
        spin=0.0 if self.mode.get()=="3D Shape Inspector" else random.choice((-.55,-.3,.3,.55))
        self.objects.append({"kind":self.shape_type.get(),"x":float(x),"y":float(y),"size":size,"angle":random.random()*TAU,"spin":spin,"hue":random.random()})
        self.status.config(text=f"{self.shape_type.get().upper()} ADDED")
    def add_shape_center(self):
        self.add_shape(self.w/2,self.h/2)
    def clear_shapes(self):
        self.objects.clear(); self.status.config(text="SHAPES CLEARED")
    def _shape_mesh(self,kind):
        v=[]; f=[]; n=12
        if kind=="Cube":
            v=[(x,y,z) for z in (-1,1) for y in (-1,1) for x in (-1,1)]
            f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
        elif kind=="Pyramid":
            v=[(-1,-.8,-1),(1,-.8,-1),(1,-.8,1),(-1,-.8,1),(0,1.25,0)]
            f=[(0,3,2,1),(0,1,4),(1,2,4),(2,3,4),(3,0,4)]
        elif kind=="Tetrahedron":
            v=[(0,1.2,0),(-1,-.7,-.8),(1,-.7,-.8),(0,-.7,1)]
            f=[(0,1,2),(0,2,3),(0,3,1),(1,3,2)]
        elif kind=="Octahedron":
            v=[(0,1.25,0),(0,-1.25,0),(-1,0,0),(1,0,0),(0,0,-1),(0,0,1)]
            f=[(0,2,4),(0,4,3),(0,3,5),(0,5,2),(1,4,2),(1,3,4),(1,5,3),(1,2,5)]
        elif kind in ("Cone","Cylinder"):
            for i in range(n):
                q=TAU*i/n; v.append((math.cos(q),-.9,math.sin(q)))
            if kind=="Cone":
                v.append((0,1.2,0)); f.append(tuple(reversed(range(n))))
                f.extend((i,(i+1)%n,n) for i in range(n))
            else:
                v.extend((math.cos(TAU*i/n),.9,math.sin(TAU*i/n)) for i in range(n))
                f.append(tuple(range(n))); f.append(tuple(range(n,2*n)))
                f.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        elif kind=="Sphere":
            rings=8; seg=12
            for j in range(rings+1):
                lat=-math.pi/2+math.pi*j/rings
                for i in range(seg):
                    lon=TAU*i/seg
                    v.append((math.cos(lat)*math.cos(lon),math.sin(lat),math.cos(lat)*math.sin(lon)))
            for j in range(rings):
                for i in range(seg):
                    a=j*seg+i; b=j*seg+(i+1)%seg
                    f.append((a,b,b+seg,a+seg))
        elif kind=="Torus":
            rings=12; sides=7
            for i in range(rings):
                u=TAU*i/rings
                for j in range(sides):
                    w=TAU*j/sides; r=.68+.28*math.cos(w)
                    v.append((r*math.cos(u),.28*math.sin(w),r*math.sin(u)))
            for i in range(rings):
                for j in range(sides):
                    a=i*sides+j; b=i*sides+(j+1)%sides
                    f.append((a,b,((i+1)%rings)*sides+(j+1)%sides,((i+1)%rings)*sides+j))
        return v,f

    def _draw_objects(self,dt):
        for obj in self.objects:
            obj["angle"]+=obj["spin"]*dt
            x,y,s,a=obj["x"],obj["y"],obj["size"],obj["angle"]
            kind=obj["kind"]; verts,faces=self._shape_mesh(kind)
            ca,sa=math.cos(a),math.sin(a); cb,sb=math.cos(a*.63),math.sin(a*.63)
            projected=[]
            for px,py,pz in verts:
                rx=px*ca-pz*sa; rz=px*sa+pz*ca
                ry=py*cb-rz*sb; rz2=py*sb+rz*cb
                if self.mode.get()=="3D Shape Inspector":
                    yaw=self.camera_yaw; pitch=self.camera_pitch
                    rx2=rx*math.cos(yaw)-rz2*math.sin(yaw)
                    rz3=rx*math.sin(yaw)+rz2*math.cos(yaw)
                    ry2=ry*math.cos(pitch)-rz3*math.sin(pitch)
                    rz2=ry*math.sin(pitch)+rz3*math.cos(pitch)
                    rx,ry=rx2,ry2
                    depth=4.2-rz2; k=3.5/max(1.5,depth)*self.camera_zoom
                    projected.append((x+self.camera_x+rx*s*k,y+self.camera_y-ry*s*k,rz2))
                else:
                    depth=4.2-rz2; k=3.5/max(1.5,depth)
                    projected.append((x+rx*s*k,y-ry*s*k,rz2))
            base=self._hue(obj["hue"])
            ordered=[]
            for face in faces:
                pts=[projected[i] for i in face]
                depth=sum(p[2] for p in pts)/len(pts)
                ordered.append((depth,pts))
            for depth,pts in sorted(ordered,key=lambda q:q[0]):
                light=max(.35,min(1.0,.68+depth*.18))
                fill=colour(base,.76,light)
                coords=[v for p in pts for v in p[:2]]
                self.canvas.create_polygon(*coords,fill=fill,outline=colour(base,.5,1),width=1.2)
    def pointer(self,e):
        if self.mode.get()=="3D Starfield": return
        if self.mode.get()=="Fireworks Lab": self._burst(e.x,e.y)
        elif self.mode.get()=="Gravity Sandbox": self.gravity_center=(e.x,e.y)
        else:
            for p in self.dots:
                dx=p.x-e.x; dy=p.y-e.y; d=max(20,math.hypot(dx,dy))
                if d<180: p.vx+=dx/d*3; p.vy+=dy/d*3
    def _burst(self,x,y):
        group=[]
        for _ in range(85):
            a=random.random()*TAU; v=random.uniform(1,6)
            group.append(Dot(x,y,math.cos(a)*v,math.sin(a)*v,random.random(),1,random.uniform(1,3)))
        self.sparks.append(group)
    def _hue(self,i=0):
        pal=self.palette.get()
        if pal=="Ember": return (0.02+i*.0008+self.hue)%1
        if pal=="Ice": return (.48+i*.0006+self.hue)%1
        if pal=="Spectrum": return (i*.013+self.hue)%1
        return (.34+i*.001+self.hue)%1
    def _draw_dot(self,p,r=None):
        size=p.size if r is None else r
        c=colour(self._hue(p.hue),.78,max(.2,p.life))
        self.canvas.create_oval(p.x-size,p.y-size,p.x+size,p.y+size,fill=c,outline="")
    def _step_network(self,dt):
        for p in self.dots:
            p.x=(p.x+p.vx*dt*65)%self.w; p.y=(p.y+p.vy*dt*65)%self.h
        limit=125
        for i,a in enumerate(self.dots):
            for b in self.dots[i+1:]:
                d=math.hypot(a.x-b.x,a.y-b.y)
                if d<limit:
                    self.canvas.create_line(a.x,a.y,b.x,b.y,fill=colour(self._hue((a.hue+b.hue)/2),.5,.25+.45*(1-d/limit)))
            self._draw_dot(a)
    def _step_orbits(self,t):
        cx,cy=self.w/2,self.h/2; scale=min(self.w,self.h)*.39
        for n in range(1,6):
            r=scale*n/5
            self.canvas.create_oval(cx-r,cy-r*.72,cx+r,cy+r*.72,outline="#25344e")
        self.canvas.create_oval(cx-8,cy-8,cx+8,cy+8,fill="#ffe5a3",outline="")
        for i in range(18):
            a=t*(.2+i*.025)*(-1 if i%2 else 1)+i*1.7; r=scale*(.12+(i%6)*.15)
            x=cx+math.cos(a)*r; y=cy+math.sin(a)*r*.72
            self.canvas.create_line(cx,cy,x,y,fill="#1c2b42")
            self.canvas.create_oval(x-4,y-4,x+4,y+4,fill=colour(self._hue(i/18)),outline="")
    def _step_fireworks(self,dt):
        if random.random()<.035 and len(self.sparks)<6: self._burst(random.randint(40,self.w-40),random.randint(40,max(41,self.h-40)))
        alive=[]
        for group in self.sparks:
            for p in group:
                p.x+=p.vx*dt*60; p.y+=p.vy*dt*60; p.vy+=.12*dt*60; p.life-=dt*.55
                if p.life>0: self._draw_dot(p)
            group=[p for p in group if p.life>0]
            if group: alive.append(group)
        self.sparks=alive
    def _step_flow(self,dt,t):
        for p in self.dots:
            a=(math.sin(p.x*.005+t*.4)+math.cos(p.y*.006-t*.3)+math.sin((p.x+p.y)*.002))*1.8
            p.vx+=(math.cos(a)-p.vx)*.04; p.vy+=(math.sin(a)-p.vy)*.04
            ox,oy=p.x,p.y; p.x+=p.vx*dt*85; p.y+=p.vy*dt*85
            if not (0<=p.x<self.w and 0<=p.y<self.h): p.x=random.random()*self.w; p.y=random.random()*self.h
            self.canvas.create_line(ox,oy,p.x,p.y,fill=colour(self._hue(p.hue),.7,.8),width=1.2)
    def _step_boids(self,dt):
        # Local alignment and separation; bounded neighbour checks keep this lightweight.
        snapshot=[(p.x,p.y,p.vx,p.vy) for p in self.dots]
        for i,p in enumerate(self.dots):
            near=[q for j,q in enumerate(snapshot) if i!=j and (q[0]-p.x)**2+(q[1]-p.y)**2<85**2]
            if near:
                avx=sum(q[2] for q in near)/len(near); avy=sum(q[3] for q in near)/len(near)
                sx=sum(p.x-q[0] for q in near); sy=sum(p.y-q[1] for q in near)
                p.vx+=(avx-p.vx)*.018+sx*.000015; p.vy+=(avy-p.vy)*.018+sy*.000015
            mag=max(.45,math.hypot(p.vx,p.vy)); p.vx=p.vx/mag*1.5; p.vy=p.vy/mag*1.5
            p.x=(p.x+p.vx*dt*65)%self.w; p.y=(p.y+p.vy*dt*65)%self.h
            self.canvas.create_line(p.x-p.vx*5,p.y-p.vy*5,p.x+p.vx*3,p.y+p.vy*3,fill=colour(self._hue(p.hue)),width=2)
    def _step_waves(self,t):
        self.canvas.create_line(0,self.h/2,self.w,self.h/2,fill="#23344f")
        for i in range(5):
            pts=[]
            for x in range(0,self.w+5,5):
                y=self.h/2+math.sin(x*.012+t*(.7+i*.13)+i)*self.h*(.06+i*.025)+math.sin(x*.025-t*.8+i)*18
                pts.extend((x,y))
            self.canvas.create_line(*pts,fill=colour(self._hue(i/5),.75,.9),width=2,smooth=True)
    def _step_gravity(self,dt):
        cx,cy=self.gravity_center
        self.canvas.create_oval(cx-7,cy-7,cx+7,cy+7,fill="#ffe3a1",outline="")
        for p in self.dots:
            dx=cx-p.x; dy=cy-p.y; r2=max(500,dx*dx+dy*dy); inv=1/math.sqrt(r2)
            force=9500/r2
            p.vx+=dx*inv*force*dt*60; p.vy+=dy*inv*force*dt*60
            p.x+=p.vx*dt*60; p.y+=p.vy*dt*60
            if p.x<0 or p.x>self.w: p.vx*=-.92; p.x=max(0,min(self.w,p.x))
            if p.y<0 or p.y>self.h: p.vy*=-.92; p.y=max(0,min(self.h,p.y))
            self._draw_dot(p)
    def _step_starfield(self,dt):
        cx,cy=self.w/2,self.h/2; focal=min(self.w,self.h)*.58
        if self.auto_rotate.get(): self.camera_yaw+=dt*.22
        cyaw,syaw=math.cos(self.camera_yaw),math.sin(self.camera_yaw)
        cp,sp=math.cos(self.camera_pitch),math.sin(self.camera_pitch)
        for i,(sx,sy,z) in enumerate(self.stars):
            old_z=z; z-=dt*.52
            if z<=.025:
                sx=random.uniform(-1,1); sy=random.uniform(-1,1); z=1.0; old_z=z
            rx=sx*cyaw-self.camera_x
            rz=sx*syaw
            ry=sy*cp-rz*sp-self.camera_y
            depth=max(.025,z+rz*.22)
            vertical=sy*sp+rz*cp
            x=cx+rx*focal/depth; y=cy+vertical*focal/depth
            if 0<=x<self.w and 0<=y<self.h:
                radius=max(.55,3.8*(1-z))
                shade=max(0,min(1,1-z)); c=colour(self._hue(shade),.22,.38+shade*.62)
                if z<.78:
                    tail_x=cx+rx*focal/max(.025,depth+dt*.52)
                    tail_y=cy+vertical*focal/max(.025,depth+dt*.52)
                    self.canvas.create_line(tail_x,tail_y,x,y,fill=c,width=max(1,int(radius)))
                self.canvas.create_oval(x-radius,y-radius,x+radius,y+radius,fill=c,outline="")
            self.stars[i]=(sx,sy,z)
        self.canvas.create_text(18,self.h-18,anchor="sw",text="DRAG TO LOOK  •  AUTO-ROTATE AVAILABLE  •  RESET CAMERA",fill="#8292ad",font=("Consolas",8))
    def tick(self):
        if not self.running: return
        now=time.perf_counter(); dt=min(now-self.last,.04); self.last=now; t=now-self.started
        self.frames+=1
        if self.frames%15==0: self.fps=1/max(dt,.001)
        if not self.paused:
            if (not self.trails.get()) or (self.frames % 45 == 0): self.canvas.delete("all")
            self.hue=(self.hue+dt*.025)%1
            mode=self.mode.get(); scale=dt*self.speed.get()
            if mode=="Particle Network": self._step_network(scale)
            elif mode=="Orbital System": self._step_orbits(t*self.speed.get())
            elif mode=="Fireworks Lab": self._step_fireworks(scale)
            elif mode=="Flow Field": self._step_flow(scale,t*self.speed.get())
            elif mode=="Boids Flocking": self._step_boids(scale)
            elif mode=="Gravity Sandbox": self._step_gravity(scale)
            elif mode=="3D Starfield": self._step_starfield(scale)
            else: self._step_waves(t*self.speed.get())
        if mode=="3D Shape Inspector" and not self.objects:
            self.shape_type.set("Cube"); self.add_shape_center()
        self._draw_objects(scale if not self.paused else 0)
        if mode!="3D Shape Inspector":
            self.canvas.create_rectangle(8,8,230,42,fill="#0a1220",outline="#23344d")
            self.canvas.create_text(18,16,anchor="nw",text=self.mode.get().upper(),fill=TEXT,font=("Consolas",9,"bold"))
            self.canvas.create_text(218,29,anchor="se",text=f"{self.fps:.0f} FPS  |  {len(self.dots)} AGENTS",fill=MUTED,font=("Consolas",8))
            self.info.config(text=f"{'PAUSED' if self.paused else 'LIVE'}  |  {self.mode.get()}  |  SPEED {self.speed.get():.2f}×  |  {self.palette.get()} PALETTE")
        else:
            self.canvas.create_text(16,self.h-16,anchor="sw",text="LEFT DRAG: ROTATE   RIGHT DRAG: MOVE   SCROLL: ZOOM",fill="#666666",font=("Consolas",8))
        self.root.after(16,self.tick)
    def export(self):
        path=filedialog.asksaveasfilename(defaultextension=".ps",filetypes=[("PostScript frame","*.ps")],initialfile="motionlab-frame.ps")
        if path:
            try: self.canvas.postscript(file=path,colormode="color")
            except Exception as e: messagebox.showerror("Export failed",str(e))
    def save_preset(self):
        path=filedialog.asksaveasfilename(defaultextension=".json",filetypes=[("MotionLab preset","*.json")],initialfile="motionlab-preset.json")
        if path:
            data={"scene":self.mode.get(),"particle_count":self.count.get(),"speed":self.speed.get(),"palette":self.palette.get(),"trails":self.trails.get()}
            Path(path).write_text(json.dumps(data,indent=2),encoding="utf-8")
            self.status.config(text="PRESET SAVED")
    def load_preset(self):
        path=filedialog.askopenfilename(filetypes=[("MotionLab preset","*.json")])
        if path:
            try:
                data=json.loads(Path(path).read_text(encoding="utf-8"))
                self.mode.set(data.get("scene",SCENES[0])); self.count.set(max(20,min(260,int(data.get("particle_count",115)))))
                self.speed.set(max(.2,min(2.5,float(data.get("speed",1)))))
                self.palette.set(data.get("palette","Aurora")); self.trails.set(bool(data.get("trails",True)))
                self._count_changed(self.count.get()); self._speed_changed(self.speed.get()); self._seed()
                self.status.config(text="PRESET LOADED")
            except Exception as e: messagebox.showerror("Invalid preset",str(e))
    def close(self):
        self.running=False; self.root.destroy()

def main():
    root=tk.Tk(); MotionLab(root); root.mainloop()
if __name__=="__main__": main()