"""Minimal interactive 3D shape inspector."""
import math
import tkinter as tk
from tkinter import ttk

TAU = math.tau
SHAPES = ("Cube", "Sphere", "Pyramid", "Cone", "Cylinder", "Torus", "Tetrahedron", "Octahedron")

class ShapeInspector:
    def __init__(self, root):
        self.root = root
        root.title("3D Shape Inspector")
        root.geometry("1100x760")
        root.configure(bg="black")
        self.kind = tk.StringVar(value="Cube")
        self.yaw, self.pitch, self.zoom = .55, -.25, 1.0
        self.pan_x = self.pan_y = 0.0
        self.drag = None
        self.vertices, self.faces = [], []
        bar = tk.Frame(root, bg="black")
        bar.pack(fill="x", padx=16, pady=12)
        tk.Label(bar, text="OBJECT", bg="black", fg="#888", font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0,10))
        selector = ttk.Combobox(bar, textvariable=self.kind, values=SHAPES, state="readonly", width=16)
        selector.pack(side="left")
        selector.bind("<<ComboboxSelected>>", lambda e: self.draw())
        tk.Button(bar, text="RESET VIEW", command=self.reset, bg="#202020", fg="white",
                  activebackground="#333", relief="flat", padx=14, pady=6).pack(side="right")
        self.canvas = tk.Canvas(root, bg="#000000", highlightthickness=0, cursor="crosshair")
        self.canvas.pack(fill="both", expand=True, padx=4, pady=4)
        self.canvas.bind("<Configure>", lambda e: self.draw())
        self.canvas.bind("<ButtonPress-1>", self.start_rotate)
        self.canvas.bind("<B1-Motion>", self.rotate)
        self.canvas.bind("<ButtonPress-3>", self.start_pan)
        self.canvas.bind("<B3-Motion>", self.pan)
        self.canvas.bind("<MouseWheel>", self.wheel)
        self.canvas.bind("<Button-4>", lambda e: self.change_zoom(1.12))
        self.canvas.bind("<Button-5>", lambda e: self.change_zoom(1/1.12))
        self.make_mesh()
        self.draw()

    def reset(self):
        self.yaw, self.pitch, self.zoom = .55, -.25, 1.0
        self.pan_x = self.pan_y = 0.0
        self.draw()

    def start_rotate(self, e):
        self.drag = (e.x, e.y)

    def rotate(self, e):
        if self.drag is None: return
        x, y = self.drag
        self.yaw += (e.x-x)*.009
        self.pitch = max(-1.52, min(1.52, self.pitch+(e.y-y)*.009))
        self.drag = (e.x, e.y)
        self.draw()

    def start_pan(self, e):
        self.drag = (e.x, e.y, self.pan_x, self.pan_y)

    def pan(self, e):
        if self.drag is None: return
        x, y, px, py = self.drag
        self.pan_x, self.pan_y = px+(e.x-x), py+(e.y-y)
        self.draw()

    def wheel(self, e):
        self.change_zoom(1.12 if e.delta > 0 else 1/1.12)

    def change_zoom(self, factor):
        self.zoom = max(.18, min(5.0, self.zoom*factor))
        self.draw()

    def make_mesh(self):
        k = self.kind.get()
        v, f = [], []
        n = 24
        if k == "Cube":
            v = [(x,y,z) for z in (-1,1) for y in (-1,1) for x in (-1,1)]
            f = [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
        elif k == "Pyramid":
            v=[(-1,-.8,-1),(1,-.8,-1),(1,-.8,1),(-1,-.8,1),(0,1.25,0)]
            f=[(0,3,2,1),(0,1,4),(1,2,4),(2,3,4),(3,0,4)]
        elif k == "Tetrahedron":
            v=[(0,1.2,0),(-1,-.7,-.8),(1,-.7,-.8),(0,-.7,1)]
            f=[(0,1,2),(0,2,3),(0,3,1),(1,3,2)]
        elif k == "Octahedron":
            v=[(0,1.25,0),(0,-1.25,0),(-1,0,0),(1,0,0),(0,0,-1),(0,0,1)]
            f=[(0,2,4),(0,4,3),(0,3,5),(0,5,2),(1,4,2),(1,3,4),(1,5,3),(1,2,5)]
        elif k in ("Cone","Cylinder"):
            for i in range(n):
                a=TAU*i/n; v.append((math.cos(a),-.9,math.sin(a)))
            if k == "Cone":
                v.append((0,1.2,0)); f=[tuple(reversed(range(n)))]
                f += [(i,(i+1)%n,n) for i in range(n)]
            else:
                v += [(math.cos(TAU*i/n),.9,math.sin(TAU*i/n)) for i in range(n)]
                f=[tuple(range(n)),tuple(range(n,2*n))]
                f += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        elif k == "Sphere":
            rings, seg = 16, 24
            for j in range(rings+1):
                lat=-math.pi/2+math.pi*j/rings
                for i in range(seg):
                    lon=TAU*i/seg
                    v.append((math.cos(lat)*math.cos(lon),math.sin(lat),math.cos(lat)*math.sin(lon)))
            for j in range(rings):
                for i in range(seg):
                    a=j*seg+i; b=j*seg+(i+1)%seg
                    f.append((a,b,b+seg,a+seg))
        elif k == "Torus":
            rings, sides = 32, 12
            for i in range(rings):
                u=TAU*i/rings
                for j in range(sides):
                    w=TAU*j/sides; r=.68+.28*math.cos(w)
                    v.append((r*math.cos(u),.28*math.sin(w),r*math.sin(u)))
            for i in range(rings):
                for j in range(sides):
                    a=i*sides+j; b=i*sides+(j+1)%sides
                    f.append((a,b,((i+1)%rings)*sides+(j+1)%sides,((i+1)%rings)*sides+j))
        self.vertices, self.faces = v, f

    def draw(self):
        if not hasattr(self, "canvas"): return
        if not self.vertices or self.kind.get() != getattr(self, "_mesh_kind", None):
            self.make_mesh()
            self._mesh_kind = self.kind.get()
        c=self.canvas; c.delete("all")
        w=max(1,c.winfo_width()); h=max(1,c.winfo_height())
        cx=w/2+self.pan_x; cy=h/2+self.pan_y
        ca,sa=math.cos(self.yaw),math.sin(self.yaw)
        cb,sb=math.cos(self.pitch),math.sin(self.pitch)
        scale=min(w,h)*.30*self.zoom
        projected=[]
        for x,y,z in self.vertices:
            rx=x*ca-z*sa; rz=x*sa+z*ca
            ry=y*cb-rz*sb; rz2=y*sb+rz*cb
            depth=4.2-rz2
            factor=3.5/max(1.4,depth)
            projected.append((cx+rx*scale*factor,cy-ry*scale*factor,rz2))
        faces=[]
        for face in self.faces:
            pts=[projected[i] for i in face]
            faces.append((sum(p[2] for p in pts)/len(pts),pts))
        for depth,pts in sorted(faces,key=lambda a:a[0]):
            shade=max(65,min(235,int(150+depth*35)))
            fill=f"#{shade:02x}{shade:02x}{shade:02x}"
            coords=[v for p in pts for v in p[:2]]
            c.create_polygon(*coords,fill=fill,outline="#f0f0f0",width=1.0)
        c.create_text(16, h-16, anchor="sw", text="LEFT DRAG  ROTATE     RIGHT DRAG  MOVE     SCROLL  ZOOM",
                      fill="#666666", font=("Consolas",9))

def main():
    root=tk.Tk()
    ShapeInspector(root)
    root.mainloop()

if __name__ == "__main__":
    main()