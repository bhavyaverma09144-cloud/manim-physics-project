import numpy as np
from manim import *


def create_ceiling_pivot(origin, width=1.4, color="#1A1A1A"):
    """Draws a textbook hatched fixed ceiling support with a pin joint."""
    line = Line(
        origin + LEFT * (width / 2),
        origin + RIGHT * (width / 2),
        color=color,
        stroke_width=3,
    )
    hatches = VGroup()
    num_hatches = 7
    for i in range(num_hatches):
        x_off = -width / 2 + (i + 0.5) * (width / num_hatches)
        p_start = origin + np.array([x_off, 0.0, 0.0])
        p_end = p_start + np.array([0.14, 0.16, 0.0])
        hatches.add(Line(p_start, p_end, color=color, stroke_width=2))

    pin = Dot(origin, radius=0.07, color=color)
    return VGroup(line, hatches, pin)


def create_spring(p1, p2, coils=10, width=0.16, color="#2C3E50"):
    """Generates a dynamic helical zigzag spring between two 3D points."""
    vec = p2 - p1
    length = np.linalg.norm(vec)
    if length < 1e-4:
        return VMobject()
    unit = vec / length
    perp = np.array([-unit[1], unit[0], 0.0])

    pts = [p1, p1 + 0.1 * vec]
    for i in range(1, coils * 2):
        alpha = 0.1 + 0.8 * (i / (coils * 2))
        offset = width * (1 if i % 2 == 1 else -1) * perp
        pts.append(p1 + alpha * vec + offset)
    pts.extend([p1 + 0.9 * vec, p2])

    spring = VMobject(color=color, stroke_width=2.2)
    spring.set_points_as_corners(pts)
    return spring
