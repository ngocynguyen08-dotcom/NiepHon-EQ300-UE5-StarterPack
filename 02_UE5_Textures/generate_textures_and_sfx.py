import math
import os
import struct
import wave
import zlib

BASE_DIR = r"C:\Users\PC\.gemini\antigravity\scratch\NiepHon_EQ300_StarterPack"
TEX_DIR = os.path.join(BASE_DIR, "02_UE5_Textures")
SFX_DIR = os.path.join(BASE_DIR, "03_UE5_Audio_SFX")
os.makedirs(TEX_DIR, exist_ok=True)
os.makedirs(SFX_DIR, exist_ok=True)


def write_png_rgba(path, width, height, pixels):
    """Write an RGBA PNG (pixels is bytearray of size width*height*4)."""
    def chunk(chunk_type, data):
        c = chunk_type + data
        return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)

    raw = bytearray()
    stride = width * 4
    for y in range(height):
        raw.append(0)  # filter type 0
        start = y * stride
        raw.extend(pixels[start:start + stride])

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = bytearray(b"\x89PNG\r\n\x1a\n")
    png.extend(chunk(b"IHDR", ihdr))
    png.extend(chunk(b"IDAT", zlib.compress(bytes(raw), 6)))
    png.extend(chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


class Canvas:
    def __init__(self, w, h, bg=(0, 0, 0, 0)):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 4)
        if bg != (0, 0, 0, 0):
            r, g, b, a = bg
            for i in range(0, len(self.buf), 4):
                self.buf[i] = r
                self.buf[i + 1] = g
                self.buf[i + 2] = b
                self.buf[i + 3] = a

    def blend_pixel(self, x, y, r, g, b, a):
        if x < 0 or y < 0 or x >= self.w or y >= self.h or a <= 0:
            return
        idx = (y * self.w + x) * 4
        sa = a / 255.0
        da = self.buf[idx + 3] / 255.0
        out_a = sa + da * (1.0 - sa)
        if out_a <= 0.0:
            return
        dr, dg, db = self.buf[idx], self.buf[idx + 1], self.buf[idx + 2]
        self.buf[idx] = int((r * sa + dr * da * (1.0 - sa)) / out_a)
        self.buf[idx + 1] = int((g * sa + dg * da * (1.0 - sa)) / out_a)
        self.buf[idx + 2] = int((b * sa + db * da * (1.0 - sa)) / out_a)
        self.buf[idx + 3] = int(out_a * 255.0)

    def fill_rect(self, x0, y0, x1, y1, color):
        r, g, b, a = color
        for y in range(max(0, int(y0)), min(self.h, int(y1))):
            for x in range(max(0, int(x0)), min(self.w, int(x1))):
                self.blend_pixel(x, y, r, g, b, a)

    def fill_ellipse(self, cx, cy, rx, ry, color):
        r, g, b, a = color
        x0 = max(0, int(cx - rx - 2))
        x1 = min(self.w, int(cx + rx + 3))
        y0 = max(0, int(cy - ry - 2))
        y1 = min(self.h, int(cy + ry + 3))
        for y in range(y0, y1):
            dy = (y + 0.5 - cy) / max(ry, 0.001)
            for x in range(x0, x1):
                dx = (x + 0.5 - cx) / max(rx, 0.001)
                d = math.hypot(dx, dy)
                if d <= 1.0:
                    cov = 1.0
                else:
                    edge = (d - 1.0) * min(rx, ry)
                    if edge >= 1.2:
                        continue
                    cov = max(0.0, 1.0 - edge / 1.2)
                self.blend_pixel(x, y, r, g, b, int(a * cov))

    def draw_line(self, x0, y0, x1, y1, thickness, color):
        r, g, b, a = color
        rad = thickness * 0.5
        bx0 = max(0, int(min(x0, x1) - rad - 2))
        bx1 = min(self.w, int(max(x0, x1) + rad + 3))
        by0 = max(0, int(min(y0, y1) - rad - 2))
        by1 = min(self.h, int(max(y0, y1) + rad + 3))
        vx, vy = x1 - x0, y1 - y0
        l2 = vx * vx + vy * vy
        for y in range(by0, by1):
            py = y + 0.5
            for x in range(bx0, bx1):
                px = x + 0.5
                if l2 < 1e-6:
                    dist = math.hypot(px - x0, py - y0)
                else:
                    t = max(0.0, min(1.0, ((px - x0) * vx + (py - y0) * vy) / l2))
                    dist = math.hypot(px - (x0 + t * vx), py - (y0 + t * vy))
                if dist <= rad + 1.2:
                    cov = 1.0 if dist <= rad else max(0.0, 1.0 - (dist - rad) / 1.2)
                    self.blend_pixel(x, y, r, g, b, int(a * cov))

    def draw_arc(self, cx, cy, rx, ry, a_start, a_end, thickness, color, steps=40):
        pts = []
        for i in range(steps + 1):
            ang = a_start + (a_end - a_start) * (i / steps)
            pts.append((cx + math.cos(ang) * rx, cy + math.sin(ang) * ry))
        for i in range(len(pts) - 1):
            self.draw_line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], thickness, color)

    def fill_polygon(self, pts, color):
        r, g, b, a = color
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        bx0, bx1 = max(0, int(min(xs) - 1)), min(self.w, int(max(xs) + 2))
        by0, by1 = max(0, int(min(ys) - 1)), min(self.h, int(max(ys) + 2))
        n = len(pts)
        for y in range(by0, by1):
            py = y + 0.5
            for x in range(bx0, bx1):
                px = x + 0.5
                inside = False
                j = n - 1
                for i in range(n):
                    xi, yi = pts[i]
                    xj, yj = pts[j]
                    if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / ((yj - yi) + 1e-9) + xi):
                        inside = not inside
                    j = i
                if inside:
                    self.blend_pixel(x, y, r, g, b, a)


def generate_pastel_palette():
    """64 curated pastel colors (8x8 grid on 256x256) for Chibi Toy-Diorama UE5 Master Material."""
    palette = [
        # Row 0: Skin & Blush tones
        (255, 232, 218), (255, 215, 196), (244, 192, 168), (218, 158, 128),
        (168, 114, 86),  (255, 170, 178), (255, 134, 152), (242, 196, 206),
        # Row 1: Hair colors (Lam Chi, So Hoang Du, Bach Khuynh Thanh, Tieu Hac...)
        (42, 38, 52),    (66, 58, 82),    (98, 72, 62),    (148, 108, 86),
        (246, 218, 148), (235, 238, 248), (196, 86, 108),  (124, 158, 214),
        # Row 2: Starfall Uniform & Duong Van Guild (Sky pastel & Navy)
        (248, 250, 255), (210, 234, 255), (144, 198, 252), (88, 152, 232),
        (56, 78, 126),   (42, 52, 82),    (255, 214, 118), (232, 172, 74),
        # Row 3: Ch1 Nha Ba Nguoi (Warm vintage countryside diorama)
        (246, 236, 214), (226, 202, 166), (196, 152, 108), (154, 108, 72),
        (114, 76, 52),   (186, 114, 92),  (148, 164, 126), (112, 132, 96),
        # Row 4: Wild Grass Bloodline & Nature Greens
        (188, 244, 154), (132, 224, 122), (82, 192, 104),  (54, 146, 86),
        (255, 242, 138), (255, 184, 214), (255, 156, 124), (174, 232, 224),
        # Row 5: Ch2 Ca Trong Chau (Ocean, Mermaid, Fishing Village)
        (182, 242, 252), (116, 214, 242), (68, 168, 216),  (48, 108, 164),
        (242, 226, 184), (214, 176, 132), (252, 198, 164), (144, 114, 168),
        # Row 6: Ch5 Stage & Ch6 Cultivation (Red/Gold/Silk)
        (255, 112, 126), (218, 62, 82),   (168, 42, 62),   (255, 226, 136),
        (246, 182, 78),  (238, 194, 255), (186, 136, 246), (136, 92, 206),
        # Row 7: Niep Hon AI Glitch, EQ 300 Vision & Dark Accents
        (82, 248, 255),  (255, 96, 216),  (168, 86, 255),  (255, 234, 86),
        (255, 86, 112),  (92, 82, 114),   (54, 46, 68),    (32, 26, 42),
    ]
    c = Canvas(256, 256)
    cell = 32
    for idx, (r, g, b) in enumerate(palette):
        gx, gy = idx % 8, idx // 8
        c.fill_rect(gx * cell, gy * cell, (gx + 1) * cell, (gy + 1) * cell, (r, g, b, 255))
    out = os.path.join(TEX_DIR, "T_Chibi_PastelPalette_256.png")
    write_png_rgba(out, 256, 256, c.buf)
    print("Generated:", out)


def draw_chibi_face(c, ox, oy, idx):
    """Draw one 256x256 chibi expression cell at (ox, oy)."""
    ink = (56, 40, 48, 255)
    white = (255, 255, 255, 255)
    blush = (255, 148, 166, 145)
    blush_strong = (255, 112, 140, 200)
    tear = (120, 216, 255, 230)
    red = (238, 66, 92, 255)
    purple_glow = (196, 86, 255, 255)
    gold = (255, 218, 86, 255)

    lx, rx = ox + 78, ox + 178
    ey = oy + 120
    mx, my = ox + 128, oy + 176

    def normal_blush(strong=False):
        col = blush_strong if strong else blush
        c.fill_ellipse(lx - 18, ey + 34, 24, 12, col)
        c.fill_ellipse(rx + 18, ey + 34, 24, 12, col)

    def glossy_eye(cx, cy, r_x=22, r_y=28, iris_col=(72, 54, 78, 255), shine=True):
        c.fill_ellipse(cx, cy, r_x, r_y, ink)
        c.fill_ellipse(cx, cy + 4, r_x * 0.78, r_y * 0.78, iris_col)
        if shine:
            c.fill_ellipse(cx - r_x * 0.32, cy - r_y * 0.34, r_x * 0.34, r_y * 0.34, white)
            c.fill_ellipse(cx + r_x * 0.28, cy + r_y * 0.32, r_x * 0.16, r_y * 0.16, white)

    if idx == 0:  # 0: Happy bright
        normal_blush()
        glossy_eye(lx, ey)
        glossy_eye(rx, ey)
        c.draw_arc(lx, ey - 38, 20, 10, math.pi * 1.15, math.pi * 1.85, 6, ink)
        c.draw_arc(rx, ey - 38, 20, 10, math.pi * 1.15, math.pi * 1.85, 6, ink)
        c.draw_arc(mx, my - 6, 20, 16, 0.15 * math.pi, 0.85 * math.pi, 7, ink)

    elif idx == 1:  # 1: Smiling ^ ^ (Gia Nai)
        normal_blush(True)
        c.draw_arc(lx, ey + 8, 24, 22, math.pi * 1.1, math.pi * 1.9, 9, ink)
        c.draw_arc(rx, ey + 8, 24, 22, math.pi * 1.1, math.pi * 1.9, 9, ink)
        c.draw_arc(mx - 12, my - 4, 12, 12, 0.1 * math.pi, 0.9 * math.pi, 7, ink)
        c.draw_arc(mx + 12, my - 4, 12, 12, 0.1 * math.pi, 0.9 * math.pi, 7, ink)

    elif idx == 2:  # 2: Sparkly excited
        normal_blush(True)
        glossy_eye(lx, ey, 24, 30, (92, 118, 210, 255), False)
        glossy_eye(rx, ey, 24, 30, (92, 118, 210, 255), False)
        for ex in (lx, rx):
            c.draw_line(ex, ey - 14, ex, ey + 14, 6, gold)
            c.draw_line(ex - 14, ey, ex + 14, ey, 6, gold)
            c.fill_ellipse(ex, ey, 8, 8, white)
        c.fill_ellipse(mx, my + 2, 18, 16, (238, 118, 134, 255))
        c.draw_arc(mx, my + 2, 18, 16, 0, math.pi * 2, 6, ink)

    elif idx == 3:  # 3: Deadpan Poker Face (So Hoang Du EQ=0)
        c.fill_ellipse(lx, ey + 4, 11, 13, ink)
        c.fill_ellipse(rx, ey + 4, 11, 13, ink)
        c.draw_line(lx - 18, ey - 24, lx + 18, ey - 24, 6, ink)
        c.draw_line(rx - 18, ey - 24, rx + 18, ey - 24, 6, ink)
        c.draw_line(mx - 16, my, mx + 16, my, 7, ink)

    elif idx == 4:  # 4: Suspicious squinting
        c.draw_line(lx - 24, ey - 10, lx + 24, ey - 10, 8, ink)
        c.draw_line(rx - 24, ey - 10, rx + 24, ey - 10, 8, ink)
        c.fill_ellipse(lx + 6, ey + 4, 11, 12, ink)
        c.fill_ellipse(rx + 6, ey + 4, 11, 12, ink)
        c.draw_line(lx - 20, ey - 30, lx + 22, ey - 20, 7, ink)
        c.draw_line(rx - 22, ey - 20, rx + 20, ey - 30, 7, ink)
        c.draw_arc(mx, my + 8, 16, 8, math.pi * 1.15, math.pi * 1.85, 6, ink)

    elif idx == 5:  # 5: Scared / Shocked
        c.fill_ellipse(lx, ey, 22, 24, white)
        c.fill_ellipse(rx, ey, 22, 24, white)
        c.draw_arc(lx, ey, 22, 24, 0, math.pi * 2, 6, ink)
        c.draw_arc(rx, ey, 22, 24, 0, math.pi * 2, 6, ink)
        c.fill_ellipse(lx, ey, 6, 6, ink)
        c.fill_ellipse(rx, ey, 6, 6, ink)
        # Sweat drop
        c.fill_ellipse(rx + 36, ey - 32, 10, 14, tear)
        # Wavy mouth
        c.draw_arc(mx - 14, my, 10, 8, 0, math.pi, 6, ink)
        c.draw_arc(mx, my, 10, 8, math.pi, math.pi * 2, 6, ink)
        c.draw_arc(mx + 14, my, 10, 8, 0, math.pi, 6, ink)

    elif idx == 6:  # 6: Embarrassed blushing
        normal_blush(True)
        for bx in (lx - 28, lx - 14, lx, rx, rx + 14, rx + 28):
            c.draw_line(bx, ey + 28, bx - 8, ey + 42, 4, red)
        glossy_eye(lx, ey, 20, 22)
        glossy_eye(rx, ey, 20, 22)
        c.draw_arc(mx, my, 10, 10, 0, math.pi * 2, 6, ink)

    elif idx == 7:  # 7: Waterfall crying
        c.fill_rect(lx - 14, ey + 6, lx + 14, oy + 236, tear)
        c.fill_rect(rx - 14, ey + 6, rx + 14, oy + 236, tear)
        c.draw_line(lx - 20, ey - 10, lx + 18, ey + 4, 9, ink)
        c.draw_line(lx - 20, ey + 18, lx + 18, ey + 4, 9, ink)
        c.draw_line(rx + 20, ey - 10, rx - 18, ey + 4, 9, ink)
        c.draw_line(rx + 20, ey + 18, rx - 18, ey + 4, 9, ink)
        c.fill_ellipse(mx, my + 8, 22, 16, (238, 118, 134, 255))
        c.draw_arc(mx, my + 8, 22, 16, 0, math.pi * 2, 6, ink)

    elif idx == 8:  # 8: Dark shadow face (Mat den toi sam)
        for y in range(oy + 12, oy + 128):
            alpha = int(170 * (1.0 - (y - (oy + 12)) / 116.0))
            c.fill_rect(ox + 16, y, ox + 240, y + 1, (54, 42, 82, alpha))
        c.fill_ellipse(lx, ey + 8, 18, 18, ink)
        c.fill_ellipse(rx, ey + 8, 18, 18, ink)
        c.draw_line(mx - 14, my + 4, mx + 14, my + 4, 6, ink)

    elif idx == 9:  # 9: Angry anime vein
        glossy_eye(lx, ey, 20, 20, (140, 42, 62, 255), True)
        glossy_eye(rx, ey, 20, 20, (140, 42, 62, 255), True)
        c.draw_line(lx - 20, ey - 32, lx + 24, ey - 14, 9, ink)
        c.draw_line(rx + 20, ey - 32, rx - 24, ey - 14, 9, ink)
        # Anime anger vein mark top-right
        vx, vy = ox + 210, oy + 52
        c.draw_arc(vx - 12, vy - 12, 10, 10, 0, math.pi * 0.5, 6, red)
        c.draw_arc(vx + 12, vy - 12, 10, 10, math.pi * 0.5, math.pi, 6, red)
        c.draw_arc(vx - 12, vy + 12, 10, 10, math.pi * 1.5, math.pi * 2, 6, red)
        c.draw_arc(vx + 12, vy + 12, 10, 10, math.pi, math.pi * 1.5, 6, red)
        c.draw_arc(mx, my + 16, 22, 18, math.pi * 1.1, math.pi * 1.9, 8, ink)

    elif idx == 10:  # 10: Malicious / Creepy smirk
        c.draw_line(lx - 24, ey - 12, lx + 22, ey - 4, 8, ink)
        c.draw_line(rx + 24, ey - 12, rx - 22, ey - 4, 8, ink)
        c.fill_ellipse(lx, ey + 6, 12, 12, (118, 42, 148, 255))
        c.fill_ellipse(rx, ey + 6, 12, 12, (118, 42, 148, 255))
        c.fill_ellipse(lx, ey + 6, 5, 5, white)
        c.fill_ellipse(rx, ey + 6, 5, 5, white)
        c.draw_arc(mx + 4, my - 12, 28, 18, 0.05 * math.pi, 0.72 * math.pi, 7, ink)

    elif idx == 11:  # 11: 100% Corruption / Blackening (Hac hoa)
        for y in range(oy + 10, oy + 160):
            alpha = int(205 * (1.0 - (y - (oy + 10)) / 150.0))
            c.fill_rect(ox + 12, y, ox + 244, y + 1, (36, 18, 54, alpha))
        for ex in (lx, rx):
            c.fill_ellipse(ex, ey + 4, 24, 16, (255, 56, 138, 110))
            c.fill_ellipse(ex, ey + 4, 14, 10, purple_glow)
            c.fill_ellipse(ex, ey + 4, 6, 6, white)
        c.draw_line(mx - 24, my + 4, mx - 12, my - 6, 7, ink)
        c.draw_line(mx - 12, my - 6, mx, my + 6, 7, ink)
        c.draw_line(mx, my + 6, mx + 12, my - 6, 7, ink)
        c.draw_line(mx + 12, my - 6, mx + 24, my + 4, 7, ink)

    elif idx == 12:  # 12: Dizzy / Offline (@ @)
        for ex in (lx, rx):
            pts = []
            for t in range(45):
                ang = t * 0.42
                rad = t * 0.55
                pts.append((ex + math.cos(ang) * rad, ey + math.sin(ang) * rad))
            for i in range(len(pts) - 1):
                c.draw_line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 5, ink)
        c.draw_arc(mx, my + 4, 12, 12, 0, math.pi * 2, 6, ink)

    elif idx == 13:  # 13: Hypnotized by Mac Can (Heart eyes!)
        normal_blush(True)
        pink = (255, 92, 168, 255)
        for ex in (lx, rx):
            c.fill_ellipse(ex - 9, ey - 6, 12, 12, pink)
            c.fill_ellipse(ex + 9, ey - 6, 12, 12, pink)
            c.fill_polygon([(ex - 20, ey - 2), (ex + 20, ey - 2), (ex, ey + 24)], pink)
            c.fill_ellipse(ex - 10, ey - 8, 4, 4, white)
        c.draw_arc(mx, my - 4, 14, 14, 0.1 * math.pi, 0.9 * math.pi, 6, ink)

    elif idx == 14:  # 14: Smug wink (Dac y)
        normal_blush()
        glossy_eye(lx, ey)
        c.draw_arc(rx, ey + 6, 22, 16, math.pi * 1.1, math.pi * 1.9, 8, ink)
        c.draw_arc(mx + 4, my - 8, 22, 16, 0.1 * math.pi, 0.8 * math.pi, 7, ink)

    elif idx == 15:  # 15: Disdain / Unimpressed (Khinh bi)
        c.fill_ellipse(lx, ey + 6, 18, 12, ink)
        c.fill_ellipse(rx, ey + 6, 18, 12, ink)
        c.fill_rect(lx - 24, ey - 16, lx + 24, ey + 2, (0, 0, 0, 0))
        c.draw_line(lx - 24, ey - 4, lx + 24, ey - 4, 8, ink)
        c.draw_line(rx - 24, ey - 4, rx + 24, ey - 4, 8, ink)
        c.fill_ellipse(lx, ey + 6, 6, 6, white)
        c.fill_ellipse(rx, ey + 6, 6, 6, white)
        c.draw_arc(mx, my + 12, 18, 10, math.pi * 1.15, math.pi * 1.85, 7, ink)


def generate_faces_sheet():
    c = Canvas(1024, 1024)
    for idx in range(16):
        gx, gy = idx % 4, idx // 4
        draw_chibi_face(c, gx * 256, gy * 256, idx)
    out = os.path.join(TEX_DIR, "T_Chibi_Faces_4x4_1024.png")
    write_png_rgba(out, 1024, 1024, c.buf)
    print("Generated:", out)


def generate_vfx_textures():
    # 1. Chibi Star (512x512)
    c = Canvas(512, 512)
    cx, cy = 256, 256
    outer_pts, inner_pts = [], []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        r = 205 if i % 2 == 0 else 98
        outer_pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
        r2 = 182 if i % 2 == 0 else 86
        inner_pts.append((cx + math.cos(ang) * r2, cy + math.sin(ang) * r2))
    c.fill_polygon(outer_pts, (94, 54, 42, 255))
    c.fill_polygon(inner_pts, (255, 224, 88, 255))
    c.fill_ellipse(cx - 28, cy - 38, 34, 22, (255, 252, 214, 220))
    write_png_rgba(os.path.join(TEX_DIR, "T_VFX_StarChibi_512.png"), 512, 512, c.buf)

    # 2. Malice Thundercloud (512x512) for EQ 300 Vision
    c = Canvas(512, 512)
    outline = (48, 22, 74, 255)
    body = (128, 62, 186, 245)
    hi = (176, 112, 232, 220)
    puffs = [(160, 230, 88, 76), (256, 188, 104, 92), (352, 232, 86, 74), (256, 258, 138, 68)]
    for x, y, rx, ry in puffs:
        c.fill_ellipse(x, y, rx + 12, ry + 12, outline)
    for x, y, rx, ry in puffs:
        c.fill_ellipse(x, y, rx, ry, body)
    c.fill_ellipse(238, 166, 62, 34, hi)
    # Neon lightning bolt below cloud
    bolt = [(248, 280), (298, 280), (266, 352), (312, 352), (222, 466), (248, 376), (206, 376)]
    c.fill_polygon(bolt, (255, 92, 216, 255))
    bolt_in = [(254, 290), (286, 290), (258, 358), (292, 358), (236, 440), (254, 372), (222, 372)]
    c.fill_polygon(bolt_in, (255, 244, 154, 255))
    write_png_rgba(os.path.join(TEX_DIR, "T_VFX_MaliceCloud_512.png"), 512, 512, c.buf)

    # 3. Code Disintegrate Cube Face (256x256)
    c = Canvas(256, 256, (18, 34, 58, 255))
    c.fill_rect(8, 8, 248, 248, (72, 242, 255, 255))
    c.fill_rect(22, 22, 234, 234, (28, 42, 74, 255))
    # Digital binary bars inside
    bars = [(44, 52, 136, 74), (156, 52, 210, 74), (44, 96, 98, 118),
            (116, 96, 210, 118), (44, 140, 174, 162), (44, 184, 116, 206), (138, 184, 210, 206)]
    for i, (x0, y0, x1, y1) in enumerate(bars):
        col = (255, 96, 216, 255) if i % 3 == 1 else (96, 248, 255, 255)
        c.fill_rect(x0, y0, x1, y1, col)
    write_png_rgba(os.path.join(TEX_DIR, "T_VFX_CodeCube_256.png"), 256, 256, c.buf)

    # 4. Soft Toon Smoke Puff (512x512)
    c = Canvas(512, 512)
    c.fill_ellipse(256, 256, 212, 212, (232, 242, 255, 235))
    c.fill_ellipse(236, 228, 168, 162, (255, 255, 255, 250))
    write_png_rgba(os.path.join(TEX_DIR, "T_VFX_SoftToonSmoke_512.png"), 512, 512, c.buf)

    # 5. Comic Impact Burst ("BOP!" starburst backdrop 512x512)
    c = Canvas(512, 512)
    spikes_out, spikes_in = [], []
    for i in range(24):
        ang = i * math.pi / 12
        r = 236 if i % 2 == 0 else 132
        spikes_out.append((256 + math.cos(ang) * r, 256 + math.sin(ang) * r))
        r2 = 212 if i % 2 == 0 else 118
        spikes_in.append((256 + math.cos(ang) * r2, 256 + math.sin(ang) * r2))
    c.fill_polygon(spikes_out, (54, 34, 48, 255))
    c.fill_polygon(spikes_in, (255, 216, 72, 255))
    c.fill_ellipse(256, 256, 108, 108, (255, 114, 138, 255))
    write_png_rgba(os.path.join(TEX_DIR, "T_VFX_ComicBurst_512.png"), 512, 512, c.buf)
    print("Generated 5 VFX textures in:", TEX_DIR)


def save_wav(filename, samples, sr=44100):
    path = os.path.join(SFX_DIR, filename)
    with wave.open(path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        for s in samples:
            v = max(-1.0, min(1.0, s))
            frames.extend(struct.pack("<h", int(v * 32767)))
        wf.writeframes(bytes(frames))
    print("Generated SFX:", path)


def generate_sfx_pack():
    sr = 44100

    # 1. Niep Hon AI Notice (//...// crisp dual-tone sci-fi chime)
    s = []
    for i in range(int(sr * 0.45)):
        t = i / sr
        env = math.exp(-t * 8.0)
        freq = 1174.66 if t < 0.14 else 1567.98  # D6 -> G6
        val = (0.55 * math.sin(2 * math.pi * freq * t) +
               0.25 * math.sin(2 * math.pi * freq * 2.0 * t)) * env
        # subtle bitcrush step
        val = round(val * 24) / 24.0
        s.append(val * 0.8)
    save_wav("SFX_NiepHon_Notice.wav", s)

    # 2. EQ Vision ON (shimmering crystalline sweep up)
    s = []
    for i in range(int(sr * 0.55)):
        t = i / sr
        env = math.sin(min(1.0, t / 0.08) * math.pi / 2) * math.exp(-max(0, t - 0.15) * 6.0)
        f1 = 440 + 660 * (t / 0.55)
        f2 = f1 * 1.5
        val = (0.5 * math.sin(2 * math.pi * f1 * t) + 0.35 * math.sin(2 * math.pi * f2 * t)) * env
        s.append(val * 0.75)
    save_wav("SFX_EQVision_On.wav", s)

    # 3. EQ Vision OFF (gentle sweep down)
    s = []
    for i in range(int(sr * 0.35)):
        t = i / sr
        env = math.exp(-t * 9.0)
        f = 920 - 520 * (t / 0.35)
        s.append(math.sin(2 * math.pi * f * t) * env * 0.65)
    save_wav("SFX_EQVision_Off.wav", s)

    # 4. Affection UP (cheerful candy arpeggio C5-E5-G5-C6)
    notes = [523.25, 659.25, 783.99, 1046.50]
    s = []
    for i in range(int(sr * 0.52)):
        t = i / sr
        idx = min(len(notes) - 1, int(t / 0.09))
        lt = t - idx * 0.09
        env = math.exp(-lt * 10.0) if idx < 3 else math.exp(-lt * 6.5)
        f = notes[idx]
        val = (0.65 * math.sin(2 * math.pi * f * t) + 0.25 * math.sin(2 * math.pi * f * 2 * t)) * env
        s.append(val * 0.75)
    save_wav("SFX_Affection_Up.wav", s)

    # 5. Hatred Spike (ominous dissonant rumble + warning)
    s = []
    for i in range(int(sr * 0.6)):
        t = i / sr
        env = math.exp(-t * 4.5)
        val = (0.5 * math.sin(2 * math.pi * 110 * t) +
               0.4 * math.sin(2 * math.pi * 116.54 * t) +
               0.25 * math.sin(2 * math.pi * 233 * t)) * env
        val = max(-0.85, min(0.85, val * 1.4))
        s.append(val * 0.8)
    save_wav("SFX_Hatred_Spike.wav", s)

    # 6. Code Erasure (digital glitch dissolve sweeping skyward)
    s = []
    for i in range(int(sr * 1.1)):
        t = i / sr
        env = math.exp(-t * 2.2)
        f = 220 + 1800 * (t ** 1.7)
        glitch = 1.0 if int(t * 45) % 3 != 0 else 0.3
        val = (math.sin(2 * math.pi * f * t) * 0.5 +
               math.sin(2 * math.pi * (f * 1.414) * t) * 0.35) * env * glitch
        val = round(val * 10) / 10.0
        s.append(val * 0.75)
    save_wav("SFX_Code_Erase.wav", s)

    # 7. Chibi Pop! (bouncy grass sprout / potato bonk)
    s = []
    for i in range(int(sr * 0.18)):
        t = i / sr
        env = math.exp(-t * 22.0)
        f = 260 + 620 * math.exp(-t * 25.0)
        s.append(math.sin(2 * math.pi * f * t) * env * 0.9)
    save_wav("SFX_Chibi_Pop.wav", s)

    # 8. Clue Found (crystal chord)
    s = []
    for i in range(int(sr * 0.65)):
        t = i / sr
        env = math.exp(-t * 4.5)
        val = (math.sin(2 * math.pi * 880 * t) +
               0.7 * math.sin(2 * math.pi * 1108.73 * t) +
               0.6 * math.sin(2 * math.pi * 1318.51 * t)) * env * 0.32
        s.append(val)
    save_wav("SFX_Clue_Found.wav", s)

    # 9. UI Click (crisp Nintendo tap)
    s = []
    for i in range(int(sr * 0.06)):
        t = i / sr
        env = math.exp(-t * 65.0)
        s.append(math.sin(2 * math.pi * 980 * t) * env * 0.7)
    save_wav("SFX_UI_Click.wav", s)

    # 10. Rank 5-Star Fanfare
    melody = [(523.25, 0.0, 0.12), (659.25, 0.11, 0.12), (783.99, 0.22, 0.12),
              (1046.50, 0.33, 0.45), (1318.51, 0.33, 0.45), (1567.98, 0.33, 0.45)]
    s = [0.0] * int(sr * 0.9)
    for freq, start, dur in melody:
        i0 = int(start * sr)
        i1 = min(len(s), int((start + dur) * sr))
        for i in range(i0, i1):
            lt = (i - i0) / sr
            env = math.exp(-lt * 5.0)
            s[i] += (0.3 * math.sin(2 * math.pi * freq * lt) +
                     0.1 * math.sin(2 * math.pi * freq * 2 * lt)) * env
    save_wav("SFX_Rank_5Star.wav", s)


if __name__ == "__main__":
    generate_pastel_palette()
    generate_faces_sheet()
    generate_vfx_textures()
    generate_sfx_pack()
    print("ALL_ASSETS_DONE")
