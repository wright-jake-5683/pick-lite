"""The steps for bringing one part into the tray. No ROS in here."""

HOME = (0.15, 0.0, 0.45)  # out of the camera's view
TRAY_Y = 0.20  # what lies further to the left has already been sorted
SLOTS = ((0.29, 0.26), (0.35, 0.26), (0.41, 0.26))
ABOVE, TOUCH, DROP = 0.12, 0.02, 0.04  # heights of the tip in meters


def on_table(parts):
    return [p for p in parts if p[1] < TRAY_Y]


def steps(part, number):
    """Where to go and whether the suction is on when we get there. `number`: how many are in the tray already."""
    x, y = part[0], part[1]
    slot = SLOTS[number % len(SLOTS)]
    return [
        ((x, y, ABOVE), False),
        ((x, y, TOUCH), True),
        ((x, y, ABOVE), True),
        ((*slot, ABOVE), True),
        ((*slot, DROP), False),
        ((*slot, ABOVE), False),
        (HOME, False),
    ]
