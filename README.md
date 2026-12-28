# Random Motion Studio

A real-time generative animation playground built with Python, Tkinter, and the standard library. Four animated scenes combine randomised motion, colour and particle behaviour.

## Scenes

| Key | Scene | Description |
|---|---|---|
| 1 | Particle Field | Moving particles connect when they pass close to one another. |
| 2 | Orbital Dance | Orbiting bodies follow layered elliptical paths. |
| 3 | Fireworks | Random bursts run continuously; click to create a burst at the pointer. |
| 4 | Flow Field | Particles follow a changing trigonometric vector field and leave trails. |

## Controls

- 1–4: switch scenes
- Space: pause / resume
- R: regenerate the random particle layout
- Mouse click: launch a firework
- C: clear active particles and fireworks
- Esc: exit

## Requirements

- Python 3.10 or newer
- Tkinter (included with standard Windows Python distributions)

No third-party packages are required.

## Run

    git clone https://github.com/ayushsinghrajputt00-del/PYTHON.git
    cd PYTHON
    python main.py

On Windows, you can also run: py main.py

## Project structure

    PYTHON/
    ├── main.py
    ├── README.md
    ├── requirements.txt
    └── .gitignore

## Concepts demonstrated

- Object-oriented programming and dataclasses
- Event-driven GUI programming with Tkinter
- Animation loops using after()
- Delta-time movement
- Random number generation
- Trigonometry and vector fields
- Particle systems, simple physics and colour generation

This is a self-contained learning project. It needs no network access, external assets, API keys or paid services.
