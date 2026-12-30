"""Which part next? In the big project a trained model decides. Here it is a rule."""


def choose(parts, min_score=0.7):
    """The nearest part that the detector is sure about, or None. Each part is (x, y, score)."""
    good = [p for p in parts if p[2] >= min_score]
    return min(good, key=lambda p: p[0] ** 2 + p[1] ** 2, default=None)


class Patience:
    """Stays with a part that has disappeared for a moment, because the arm itself may be covering it."""

    def __init__(self, seconds):
        self.seconds, self.target, self.seen = seconds, None, 0.0

    def choose(self, parts, now, min_score=0.7):
        """Like choose(), but the last target counts until it has been gone for longer than `seconds`."""
        again = [p for p in parts if self.target and abs(p[0] - self.target[0]) + abs(p[1] - self.target[1]) < 0.02]
        if again:
            self.seen = now
        elif self.target is None or now - self.seen > self.seconds:
            self.target, self.seen = choose(parts, min_score), now
        return self.target
