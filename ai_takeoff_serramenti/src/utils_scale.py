import math

def scale_from_bar(pixel_len: float, real_len_mm: float) -> float:
    assert pixel_len > 0 and real_len_mm > 0
    return real_len_mm / pixel_len  # mm per pixel

def scale_from_two_points(p1, p2, real_len_mm: float) -> float:
    # p1, p2 = (x, y) in px
    dist_px = math.dist(p1, p2)
    return real_len_mm / dist_px  # mm/px
