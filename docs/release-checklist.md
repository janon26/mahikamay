# v0.2 release-candidate checklist

Automated regression (17 Dec 2026):

- [x] `python -m unittest discover -s tests -q` — 34 tests passed.
- [x] Controls documented in the README and in-app help.
- [x] Generated drawings and recordings stay out of Git.

Final release-day verification (18 Dec 2026):

- [x] Full regression suite: 34 tests passed.
- [x] Invalid camera smoke test exits with camera-number guidance.
- [x] README and in-app help list the same keyboard controls.

Physical webcam checks:

- [ ] Draw, erase, resize, choose colours, polish shapes, undo, and redo.
- [ ] Mirror, camera/dark/whiteboard backgrounds, glow, rainbow, and skeleton.
- [ ] Save a transparent PNG, record an MP4, restart, switch cameras, and quit.
- [ ] Verify `s u y h g w b r f k m [ ] q`, `Space`, `c`, `R`, and `t`.
