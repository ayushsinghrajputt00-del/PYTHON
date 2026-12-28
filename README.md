# MotionLab Pro

An interactive generative-art and numerical simulation studio built with Python and Tkinter. MotionLab Pro includes eight live simulation engines and a desktop control deck.

## Simulation engines
| Mode | What it demonstrates |
|---|---|
| Particle Network | Proximity detection, particle motion and dynamic graph edges |
| Orbital System | Parametric motion and elliptical orbital paths |
| Fireworks Lab | Particle emitters, velocity, gravity and particle lifetime |
| Flow Field | Trigonometric vector fields and continuous particle advection |
| Boids Flocking | Local-neighbour alignment, cohesion-like motion and separation |
| Wave Interference | Superposition-style animated sine waves |
| Gravity Sandbox | Interactive central gravity well, orbital velocity and boundary collisions |
| 3D Starfield | Perspective projection and depth-based star movement |

## Live controls
- Change simulation mode from the control deck or press 1–8.
- Adjust particle count and simulation speed while the app is running.
- Switch between Aurora, Spectrum, Ember and Ice palettes.
- Toggle persistent trails.
- Click the simulation area to add a burst in Fireworks Lab, move the gravity well in Gravity Sandbox, or apply an impulse in other modes.
- Pause/resume, rebuild, and randomise the scene.
- Save and load settings as portable JSON presets.
- Export the current canvas frame as a PostScript (.ps) image.

## Run on Windows
```powershell
python main.py
```

## Requirements
- Python 3.10+
- Tkinter (included with standard Windows Python distributions)
- No third-party packages or network connection required

## Concepts demonstrated
Object-oriented design, event-driven GUI programming, delta-time animation, vector arithmetic, trigonometry, local-neighbour simulation, particle systems, JSON persistence and file export.

## Hardware notes
The app uses the Python standard library and is designed to remain lightweight. Reduce particle count if the Particle Network or Boids mode becomes slow on lower-power hardware.