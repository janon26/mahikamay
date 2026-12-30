# MahiKamay: 2-Week Improvement Timeline

**24 Nov 2026 to 18 Dec 2026**, two sessions a day, about 30 to 45 minutes each.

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

## Extended schedule (1 to 18 Dec): deferred features and release

| Date | Morning | Evening |
|---|---|---|
| Tue 1 Dec | [Deferred] Keep left and right hands stable across frames (fallback by screen side) so labels don't flip | [Deferred] Calibrate the pinch range with `k` (record your min and max pinch) |
| Wed 2 Dec | [Deferred] Glow brush mode with `g` (soft neon halo) | [Deferred] Rainbow brush mode with `w` (colour cycles as you draw) |
| Thu 3 Dec | [Deferred] Background modes with `b`: camera, dark, whiteboard | [Deferred] Record the session to an MP4 with `r` |
| Fri 4 Dec | [Done] FPS counter with `f`, and check you stay at 25 fps or more | [Done] Redo with `y`. Add an immediate wand toggle gesture: on the drawing hand, extend only the index finger and thumb into an L shape to turn the wand off; fold the thumb back down to turn the wand on again. |
| Sat 5 Dec | [Done] First-run tutorial overlay that fades after about 10 seconds | [Done] Brief visual flash when the wand toggles on or off |
| Sun 6 Dec | [Done] README: screenshots or a GIF, plus a feature list | [Done] Code tidy pass: remove dead code, check line count, format |
| Mon 7 Dec | [Done] Full run-through; test every gesture for 10 minutes and identify the highest-priority deferred feature | [Done] Keep `v0.2` release preparation paused until the deferred work is complete |
| Tue 8 Dec | [Done] Implement stable left/right hand assignment with screen-side fallback | [Done] Test hand assignment while hands enter, leave, cross, and re-enter the camera view |
| Wed 9 Dec | [Done] Add pinch calibration with `k`; record minimum and maximum pinch distances | [Done] Test calibration across different hand distances and confirm brush/eraser sizing remains stable |
| Thu 10 Dec | [Done] Add glow brush mode with `g`, using a soft halo without changing stored stroke data | [Done] Test glow mode with drawing, erasing, undo, shape polishing, and transparent PNG saving |
| Fri 11 Dec | [Done] Add rainbow brush mode with `w`, cycling colour while drawing | [Done] Test rainbow strokes, undo/redo, shape polishing, mirror mode, and colour-selection interactions |
| Sat 12 Dec | [Done] Add background modes with `b`: live camera, dark canvas, and whiteboard | [Done] Test switching backgrounds while drawing and confirm saved transparent PNGs remain correct |
| Sun 13 Dec | [Done] Add MP4 session recording with `r`, including camera frames and drawing overlay | [Done] Test start/stop recording, restart behavior, unavailable-camera handling, and output file creation |
| Mon 14 Dec | Integrate all six deferred features and resolve keyboard/gesture conflicts | Run a complete feature interaction test across drawing, erasing, resizing, colours, shapes, undo/redo, mirror, backgrounds, glow, rainbow, and recording |
| Tue 15 Dec | Fix the three most important issues found during integration testing | Perform a second targeted test pass and document any known limitations |
| Wed 16 Dec | [Done] Performance and reliability pass: confirm FPS, camera switching, restart behavior, and memory stability | [Done] Test a longer 10–15 minute session and verify recordings, saved drawings, and settings persistence |
| Thu 17 Dec | [Done] Release-candidate cleanup: remove dead code, format files, update README, and check controls | [Done] Run the full regression checklist and prepare the `v0.2` tag |
| Fri 18 Dec | [Done] Final automated/startup run-through of every documented control path; physical webcam pass remains local | [Done] Tag `v0.2`, push the final release, and write the next-steps list |
| Tue 22 Dec | [Done] Harden settings, gesture sizing, and background cycling against bad input | [Done] Release camera setup failures cleanly and run the regression suite |

## Deferred backlog and acceptance criteria

The following items are scheduled above and should be marked `[Done]` as they are completed:

- Stable left/right hand labels across frames, with screen-side fallback.
- Pinch-range calibration with `k`.
- Glow brush mode with `g`.
- Rainbow brush mode with `w`.
- Background modes with `b`: camera, dark, and whiteboard.
- Session recording to MP4 with `r`.

Before tagging `v0.2`, all six deferred features must be implemented or explicitly documented as excluded, existing drawing behavior must still work, automated tests must pass, and the full manual gesture regression test must succeed.

## Checkpoints
- **Sun 29 Nov:** everything so far saves, undoes and survives a restart.
- **Mon 30 Nov:** gestures are tested and week 1 is pushed.
- **Fri 18 Dec:** final run-through complete; tag v0.2 only if the release checks pass, with the deferred backlog resolved or documented.

## If you fall behind
Drop, in this order: the glow brush, the rainbow brush, recording, the tutorial overlay. Never drop the tests (30 Nov) or the final run-through (18 Dec).

## Post-release follow-up (19 to 30 Dec)

| Date | Task |
|---|---|
| Sat 19 Dec | Prevent recording filename collisions and show the saved path clearly |
| Sun 20 Dec | Improve camera-disconnect recovery without restarting |
| Mon 21 Dec | [Done] Add tests for camera reconnect and failed camera startup |
| Tue 22 Dec | Capture a short demo GIF from a real webcam session |
| Wed 23 Dec | [Done] Add a small session summary: strokes, recording status, and current background |
| Thu 24 Dec | [Done] Add configurable output folders for drawings and recordings |
| Fri 25 Dec | [Done] Test and reduce memory growth during long sessions |
| Sat 26 Dec | [Done] Add an export option for a flattened, non-transparent PNG |
| Sun 27 Dec | [Done] Improve shape-polishing feedback with a visible hold-progress indicator |
| Mon 28 Dec | [Done] Add a reset-preferences option or `--reset-settings` flag |
| Tue 29 Dec | [Done] Run a usability pass with a first-time user: clarify the first-run guide, save/export feedback, CLI examples, and recovery steps |
| Wed 30 Dec | [Done] Update the README with the local demo workflow, limitations, and troubleshooting; webcam footage remains local |
