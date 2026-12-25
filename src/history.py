"""Small helpers for keeping interactive history bounded."""


def append_action(actions, action, limit):
    """Append an action and discard the oldest entries beyond ``limit``."""
    actions.append(action)
    del actions[:-limit]
