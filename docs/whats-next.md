# What's next

The deferred drawing features are implemented. The next pass is focused on
reliability and release checks rather than adding more controls.

Known limitations:

- A camera disconnect pauses capture while the app retries; reconnect and press
  `R` if the camera does not return.
- Recording depends on the system OpenCV MP4 codec. If it is unavailable, the
  app reports a recording failure and keeps drawing.
- Hand roles can fall back to screen side when tracking loses a hand briefly.
- Shape polishing only applies to one continuous, confidently closed stroke.

Release-day status:

- Automated regression and camera-startup checks pass.
- The physical webcam checklist remains the final local operator step.

Next steps after `v0.2`:

1. Capture and publish a short demo GIF from a real webcam session when a
   camera-safe recording is available.
2. Improve camera-disconnect recovery without restarting the process.
3. Keep the control surface stable while collecting user feedback.
