"""Stand-in: a flat silhouette. Replaced by the drawn sprite before shipping."""
import math
W, H = 100, 110


def build(blink=False):
    g = {}
    for y in range(H):
        for x in range(W):
            dx, dy = x - 50, y - 44
            head = (dx / 30.0) ** 2 + (dy / 31.0) ** 2 <= 1
            body = y > 70 and abs(dx) < 22 + (y - 70) * 0.75
            neck = 60 < y <= 74 and abs(dx) < 8
            if head or body or neck:
                g[(x, y)] = '#2b3478'
    return g
