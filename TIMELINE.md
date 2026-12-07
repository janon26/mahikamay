# MahiKamay: 2-Week Improvement Timeline

**24 Nov 2026 to 7 Dec 2026**, two sessions a day (28 in total), about 30 to 45 minutes each.

## How to use this
- One small improvement per session. If one runs long, shrink it, don't spill it into the next slot.
- End every session with a test run, then a commit and a push.
- Keep the key bindings below so nothing clashes: `s` save, `u` undo, `y` redo, `h` skeleton, `g` glow, `w` rainbow, `b` background, `r` record, `f` FPS, `k` calibrate, `[` `]` eraser size. Existing keys: `q` quit, `c` clear.

Status notes: `[Done]` means implemented and reviewed, `[Deferred]` means moved to the backlog, and unmarked future entries are still upcoming.

## Week 1 (24 to 30 Nov): make it feel good and keep your work

| Date       | Morning                                                                                                                          | Evening                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Tue 24 Nov | Remember brush size and colour between runs (small settings file, git-ignored)                                                 | Smooth the drawn line by averaging the last few fingertip positions to remove jitter                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| Wed 25 Nov | Cursor dot at the index fingertip, in the current colour and brush size, so you see where ink will land                        | Undo the last stroke with `u` (store strokes as a list)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| Thu 26 Nov | Save the drawing as a transparent PNG with `s` into a `drawings/` folder. Show a short "Saved!" message on screen after saving | When drawing a rectangle, circle, or triangle, the whole singular stroke starts and ends around the same spot. When finger is held at that spot for 1 whole second, I want it to polish the shape the 1 continuous stroke was drawing, whether it was a rectangle, circle, or triangle. Polish means to clear out the jittery lines used to make the shape and replace the original stroke with this cleaner shape. When drawing a circle and holding it at the start-end spot, replace the stroke with a cleaner circle/oval approximately the same size and position as the original drawing. |
| Fri 27 Nov | Adjustable eraser size with `[` and `]`                                                                                        | Toggle the hand skeleton on and off with `h`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| Sat 28 Nov | Mirror mode: toggle key (`m`) to flip the canvas horizontally, handy for symmetrical drawings                                  | Round, anti-aliased brush ends for nicer strokes                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| Sun 29 Nov | Move tunable numbers (timings, thresholds, sizes) into one `config.py`                                                         | Friendly error if no camera is found, plus a `--camera N` option                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| Mon 30 Nov | Move gesture checks (finger up, together, pinch) into `gestures.py` as pure functions                                          | Unit tests for those gestures using fake landmark data. Review week 1, push                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |

## Week 2 (1 to 7 Dec): new features and polish

| Date | Morning | Evening |
|---|---|---|
| Tue 1 Dec | [Deferred] Keep left and right hands stable across frames (fallback by screen side) so labels don't flip | [Deferred] Calibrate the pinch range with `k` (record your min and max pinch) |
| Wed 2 Dec | [Deferred] Glow brush mode with `g` (soft neon halo) | [Deferred] Rainbow brush mode with `w` (colour cycles as you draw) |
| Thu 3 Dec | [Deferred] Background modes with `b`: camera, dark, whiteboard | [Deferred] Record the session to an MP4 with `r` |
| Fri 4 Dec | [Done] FPS counter with `f`, and check you stay at 25 fps or more | [Done] Redo with `y`. Add an immediate wand toggle gesture: on the drawing hand, extend only the index finger and thumb into an L shape to turn the wand off; fold the thumb back down to turn the wand on again. |
| Sat 5 Dec | [Done] First-run tutorial overlay that fades after about 10 seconds | [Done] Brief visual flash when the wand toggles on or off |
| Sun 6 Dec | [Done] README: screenshots or a GIF, plus a feature list | [Done] Code tidy pass: remove dead code, check line count, format |
| Mon 7 Dec | [Done] Full run-through: test every gesture for 10 minutes, fix the top 3 annoyances, and choose the highest-value deferred item | [Done] If the final run-through passes, tag **v0.2**, make the final push, and write a "what's next" list |

## Deferred backlog

- Stable left/right hand labels across frames, with screen-side fallback.
- Pinch-range calibration with `k`.
- Glow brush mode with `g`.
- Rainbow brush mode with `w`.
- Background modes with `b`: camera, dark, and whiteboard.
- Session recording to MP4 with `r`.

## Checkpoints
- **Sun 29 Nov:** everything so far saves, undoes and survives a restart.
- **Mon 30 Nov:** gestures are tested and week 1 is pushed.
- **Mon 7 Dec:** final run-through complete; tag v0.2 only if the release checks pass, with the deferred backlog documented.

## If you fall behind
Drop, in this order: the glow brush, the rainbow brush, recording, the tutorial overlay. Never drop the tests (30 Nov) or the final run-through (7 Dec).
