# 🪄 MahiKamay

> Draw in the air with your hands.

MahiKamay turns a webcam feed into a magical drawing canvas. MediaPipe tracks your hands in real time, while OpenCV and NumPy turn your index-finger movements into colourful strokes on top of the live camera view.

## What it can do

- Draw with a tracked index fingertip.
- Smooth fingertip movement to reduce jitter.
- Change brush size with a left-hand pinch.
- Calibrate pinch sizing with `k` for different hand distances.
- Keep left/right hand roles stable when hands cross or briefly leave the frame.
- Select colours with an extended left pinky.
- Erase with the right index and middle fingers together.
- Adjust eraser size with the left-hand pinch or `[` and `]`.
- Undo the last drawing or erasing action.
- Redo an undone action with `y`.
- Toggle the wand immediately with an index-and-thumb L pose.
- Show a live FPS counter with `f`.
- Polish closed triangles, rectangles, circles, and ovals into cleaner shapes.
- Save drawings as transparent PNG files.
- Toggle a soft glow halo with `g` without changing saved stroke data.
- Toggle rainbow brush colours while drawing with `w`.
- Cycle camera, dark, and whiteboard backgrounds with `b`.
- Hide or show the hand-tracking skeleton.
- Mirror the canvas with `m` for symmetrical drawing.
- Remember brush size and selected colour between runs.
- Show a first-run tutorial and a brief flash when the wand changes state.
- Choose a camera with `--camera N` and get a readable error if it is unavailable.
- Record the camera view and drawing overlay to an MP4 with `r`, and restart with `R`.
- Show a live session summary with completed strokes, recording status, and background mode.

## Demo

The app keeps the camera feed visible while drawing, so the cursor, skeleton,
wand state, and ink are all visible together. A typical session looks like:

1. Hold a right fist to turn the wand on.
2. Point with the right index finger to draw.
3. Hold the starting point for one second to polish a closed shape.
4. Press `s` to save the transparent drawing.

![MahiKamay drawing workflow](docs/demo.svg)

The small workflow graphic above is a lightweight preview for the README. A
webcam GIF is not checked in: camera frames stay local, and the repository does
not include a recorded session. To capture one locally, press `r` during a
short session and convert the resulting MP4 with your preferred video tool.

The session summary appears beneath the wand status while the app is running.

### First session

1. Start the app and wait for the camera image and the welcome guide.
2. Hold a right fist until the wand says `WAND ON`, then point with the right index finger.
3. Press `s` to save a transparent drawing, or `e` to save it on the current background.
4. Look for the filename in the on-screen confirmation; files go to `drawings/` by default.

## Quick start

MahiKamay works best with Python 3.11 or 3.12 because computer-vision packages may lag behind the newest Python releases.

```bash
python -m venv .venv
```

Activate the environment:

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

Install dependencies and launch:

```bash
pip install -r requirements.txt
python src/main.py
```

You need a working webcam and permission for Python to access it.

If your computer has more than one camera, choose one by device number:

```bash
python src/main.py --camera 1
```

Choose different output folders when launching the app:

```bash
python src/main.py --drawings-dir exports/drawings --recordings-dir exports/recordings
```

To restore the default brush, colour, tutorial, and pinch preferences:

```bash
python src/main.py --reset-settings
```

The tunable timings, gesture thresholds, brush sizes, and camera defaults are
kept in [`src/config.py`](src/config.py). Local brush and colour preferences
are saved separately in the ignored `settings.json` file.

The camera-independent hand-pose checks are kept in [`src/gestures.py`](src/gestures.py),
so they can be tested with landmark data without opening a webcam.

## Hand controls

The wand starts off. Hold a right-hand fist for about 0.7 seconds to turn it on or off.

| Hand pose | Action |
| --- | --- |
| Right fist, held | Toggle the wand |
| Right index + thumb in an L | Turn the wand off; fold the thumb to turn it on |
| Right index finger only | Draw |
| Right index + middle fingers together | Erase |
| Both palms open, held for about 1 second | Clear the canvas |
| Left thumb + index pinch, with middle/ring/pinky down | Adjust brush size |
| Same left pinch while erasing | Adjust eraser size |
| Left pinky extended by itself | Open the colour selector |

For brush and eraser sizing, hold the desired pinch position steady until the confirmation ring completes.

## Keyboard controls

| Key | Action |
| --- | --- |
| `Space` | Clear the canvas |
| `c` | Clear the canvas |
| `s` | Save a transparent PNG to `drawings/` |
| `e` | Export a flattened PNG using the current background |
| `g` | Show / hide the glow halo |
| `w` | Toggle rainbow brush mode |
| `b` | Cycle camera / dark / whiteboard background |
| `u` | Undo the latest action |
| `y` | Redo the latest undone action |
| `f` | Show / hide the FPS counter |
| `m` | Mirror / unmirror the canvas |
| `[` / `]` | Decrease / increase eraser size |
| `k` | Calibrate pinch range for brush and eraser sizing |
| `h` | Hide / show the hand skeleton |
| `t` | Show the tutorial again |
| `r` | Start / stop MP4 session recording |
| `R` | Restart the application |
| `q` | Quit |

## Shape polishing

Draw a triangle, rectangle, circle, or oval as one continuous stroke. Return near the starting point and hold for about one second; a progress ring shows when polishing will trigger. When the shape is recognized confidently, MahiKamay replaces the rough stroke with a cleaner geometric version while preserving its colour and brush thickness.

Uncertain scribbles are left unchanged. Polished shapes remain undoable with `u`.

## Saved files

- Drawings are saved as transparent PNGs in `drawings/` by default; use `--drawings-dir` to choose another folder.
- Press `e` to export the current drawing as a flattened, non-transparent PNG on the active camera, dark, or whiteboard background.
- Session recordings are saved as uniquely named MP4 files in `recordings/` by default; use `--recordings-dir` to choose another folder. Stopping a recording shows the full saved path.
- A failed recording start leaves no empty MP4 file behind.
- Glow is a display-only effect; saved PNGs contain the original solid strokes.
- Rainbow colours are stored per stroke segment, so undo, redo, mirroring, and saved PNGs preserve them.
- Backgrounds are display-only; saved PNGs remain transparent ink.
- Brush size and selected colour are stored locally in the ignored `settings.json` file.
- Undo history keeps the newest 500 actions so long sessions do not retain an
  unbounded number of completed strokes.
- Camera access and hand tracking remain local to your computer.

## Limitations

- A physical webcam is required for drawing and recording; automated checks do
  not replace the final hands-on gesture pass.
- Camera recovery retries the capture, but an unavailable device still needs a
  reconnect or an application restart with `R`.
- MP4 output depends on the OpenCV codec available on the host machine.
- Shape polishing only changes one continuous, confidently closed stroke.

## Troubleshooting

- Make sure the webcam is connected and available to Python.
- If the default camera cannot be opened, try `python src/main.py --camera 1`
  (or another device number). The application prints a helpful error instead
  of starting without a camera.
- Use a well-lit background with your hand clearly visible.
- If MediaPipe cannot be installed, use Python 3.11 or 3.12.
- If the camera disconnects, MahiKamay retries it automatically and keeps the
  drawing when it reconnects; press `R` to restart the camera and tracking loop
  manually if needed.
- Press `q` to close the application.
- If you are unsure what to try, press `t` to replay the guide or hover the `?` icon for controls.

## Project layout

```text
src/
├── main.py          # camera loop, drawing, and UI
├── gestures.py      # camera-independent hand-pose checks
├── config.py        # tunable timings, sizes, and thresholds
└── hand_tracker.py  # MediaPipe hand-landmark tracking
```

See [PLAN.md](PLAN.md) for the technical direction and [TIMELINE.md](TIMELINE.md) for the development roadmap.

## Release-candidate check

Run the automated checks from the project virtual environment:

```powershell
.venv\Scripts\python.exe -m unittest discover -s tests -q
```

For a manual pass, verify drawing, erasing, brush and eraser sizing, colour
selection, shape polishing, undo/redo, mirror mode, all three backgrounds,
glow, rainbow mode, recording, saving, restart, and every keyboard control.
