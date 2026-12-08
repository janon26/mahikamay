def assign_hands(candidates, width, previous=None):
    """Assign detected hands to physical Left/Right roles."""
    previous = previous or {}
    result = {}
    unused = list(candidates)
    for role, old_point in previous.items() if len(unused) == len(previous) == 2 else []:
        if not unused:
            break
        candidate = min(
            unused,
            key=lambda item: sum((a - b) ** 2 for a, b in zip(item["points"][0], old_point)),
        )
        result[role] = candidate["points"]
        unused.remove(candidate)

    for candidate in unused:
        label = candidate.get("label")
        role = label if label in ("Left", "Right") and label not in result else None
        if role is None:
            role = "Right" if candidate["points"][0][0] < width / 2 else "Left"
        if role not in result:
            result[role] = candidate["points"]
    return result
