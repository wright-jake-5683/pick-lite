"""Finding parts in a picture. No ROS in here, so it can be tested with a picture and nothing else."""
import cv2
import numpy as np


def find_parts(picture, threshold=120, min_area=200):
    """Pixel centers of the bright spots and how round each is, the roundest first."""
    gray = cv2.cvtColor(picture, cv2.COLOR_BGR2GRAY)
    _, bright = cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY)
    contours, _ = cv2.findContours(bright, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    found = []
    for contour in contours:
        area, around = cv2.contourArea(contour), cv2.arcLength(contour, True)
        if area < min_area:
            continue
        (u, v), _ = cv2.minEnclosingCircle(contour)
        found.append((u, v, min(1.0, 4 * np.pi * area / around ** 2)))
    return sorted(found, key=lambda p: -p[2])


def to_meters(u, v, width=640, height=480, pixels_per_meter=1000, center_x=0.35):
    """From the picture to meters from the arm's base."""
    return center_x + (height / 2 - v) / pixels_per_meter, (width / 2 - u) / pixels_per_meter
