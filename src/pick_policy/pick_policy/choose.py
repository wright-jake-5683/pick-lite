"""Which part next? In the big project a trained model decides. Here it is a rule."""


def choose(parts, min_score=0.7):
    """The nearest part that the detector is sure about, or None. Each part is (x, y, score)."""
    good = [p for p in parts if p[2] >= min_score]
    return min(good, key=lambda p: p[0] ** 2 + p[1] ** 2, default=None)
