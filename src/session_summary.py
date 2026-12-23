def stroke_count(actions):
    """Count completed ink strokes, excluding eraser actions."""
    return sum(action[0] == "stroke" for action in actions)


def format_summary(actions, recording, background):
    status = "on" if recording else "off"
    return f"Strokes: {stroke_count(actions)}  REC: {status}  Background: {background}"
