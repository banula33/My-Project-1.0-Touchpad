# Gesture Controlled Touchpad (Windows)

Control your mouse with hand gestures from your webcam.

## Features

- Cursor movement with index finger
- Left click with thumb-index pinch
- Right click with thumb-middle pinch
- Motion smoothing and click cooldown to reduce jitter

## Requirements

- Windows 10/11
- Python 3.10 or 3.11
- Webcam

## Setup

1. Create and activate a virtual environment:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

## Run

```powershell
python src/main.py
```

Press `q` in the camera window to quit.

## Gesture Controls

- Move pointer: index finger tip
- Left click: thumb-index pinch
- Right click: thumb-middle pinch

## Tuning

Edit constants in `src/main.py`:

- `FRAME_MARGIN` limits the active movement area
- `SMOOTHING` increases/decreases pointer smoothing
- `LEFT_CLICK_DISTANCE` and `RIGHT_CLICK_DISTANCE` control pinch sensitivity
- `CLICK_COOLDOWN_SECONDS` helps prevent repeated accidental clicks

## Safety

- PyAutoGUI fail-safe is enabled. Moving mouse to top-left corner can trigger a stop.
- If tracking is noisy, increase `SMOOTHING` and click thresholds slightly.
