# AI Hand Gesture Volume Controller

A beginner-friendly Python computer-vision project based on the Trainlyze AI Task 2, Project 1.

## What it does
- Opens your webcam.
- Uses MediaPipe Hands to detect 21 hand landmarks.
- Tracks landmark 4 (thumb tip) and landmark 8 (index fingertip).
- Calculates the Euclidean distance between those fingertips.
- Uses NumPy interpolation to map the distance to 0–100% Windows master volume.
- Shows a live camera window with a volume percentage and bar.

## Requirements
- Windows 10/11 (the `pycaw` audio interface in this project is Windows-specific).
- Python 3.10 recommended.
- A working webcam and an audio playback device.

## Setup in VS Code terminal

Open this folder in VS Code, then run:

```bash
py -3.10 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

If `py -3.10` is not available but `python` points to Python 3.10, use:

```bash
python -m venv .venv
.venv\Scripts\activate
```

## How to use
1. Allow camera access if Windows asks.
2. Keep one hand visible in front of the camera.
3. Bring your thumb and index finger closer to lower the volume.
4. Move them farther apart to raise the volume.
5. Press **Q** while the camera window is selected to close the project.

## Important notes
- This project controls the Windows system master volume, not just the volume inside the camera window.
- The volume mapping range is set to 30–200 camera pixels in `app.py`. You can adjust those two values if needed.
- If the webcam is busy in another app, close that app and run the project again.
- macOS/Linux audio control is not included in this beginner version.

## Project files
- `app.py` — main application.
- `requirements.txt` — required Python packages.
