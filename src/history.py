"""Small helpers for keeping interactive history bounded."""


def append_action(actions, action, limit):
    """Append an action and discard the oldest entries beyond ``limit``."""
    if limit < 1:
        actions.clear()
        return
    actions.append(action)
    del actions[:-limit]
