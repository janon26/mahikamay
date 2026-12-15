# What's next

The deferred drawing features are implemented. The next pass is focused on
reliability and release checks rather than adding more controls.

Known limitations:

- A camera disconnect ends the current session; reconnect and press `R` to
  restart the application.
- Recording depends on the system OpenCV MP4 codec. If it is unavailable, the
  app reports a recording failure and keeps drawing.
- Hand roles can fall back to screen side when tracking loses a hand briefly.
- Shape polishing only applies to one continuous, confidently closed stroke.

Before release, run the full gesture checklist and a longer recording session.
