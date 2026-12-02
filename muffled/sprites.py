"""MUFFLED — Mature Dark Pixel Art Generator (Deltarune / OMORI-grade atmospheric pixel art).

Features:
  - Slender, deep-indigo/dark-blue Loom sprite (24x34, 4 dirs x 4 frames x 5 fade stages -> B&W)
  - Pixelated Lamppost-Man figure (from attached sketch) for the pitch-black spawn room & streets
  - Pixelated Scourers inspired directly by scourers.zip (Carrier with shoulder pole/basket,
    Lamppost-Man stalker, bloodied Fallen/Disassembled husks, and 10 tall eerie Scourer enemies)
  - Completely pitch-black sick/bloodied non-main NPCs before revival; gaunt/sickly main NPCs
    with shadowed sunken portraits before revival -> mature, grounded living forms after revival
  - Rich, painterly, non-childish dual palettes for all 5 regions + pitch-black void tile ('V')
  - All 8 Storybook Intro Slides completely rebuilt with layered dithered lighting & cinema framing!
"""

import math
import random
import numpy as np
import pygame

from muffled.config import TILE_SIZE


# 4x4 Bayer matrix for authentic crisp pixel-art dithering in skies & lighting!
_BAYER4 = np.array([
    [0,  8,  2, 10],
    [12, 4, 14,  6],
    [3, 11,  1,  9],
    [15, 7, 13,  5],
], dtype=np.float32) / 16.0


def _desaturate_surface(surf: pygame.Surface, saturation: float) -> pygame.Surface:
    """Fast NumPy-vectorized saturation fade toward stark monochrome while preserving alpha."""
    if saturation >= 0.999:
        return surf.copy()
    out = surf.copy()
    rgb = pygame.surfarray.pixels3d(out)
    arr = rgb.astype(np.float32)
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    if saturation <= 0.01:
        c = np.clip((lum - 128.0) * 1.24 + 128.0, 12.0, 246.0)
        rgb[:, :, 0] = c.astype(np.uint8)
        rgb[:, :, 1] = c.astype(np.uint8)
        rgb[:, :, 2] = c.astype(np.uint8)
    else:
        for ch in range(3):
            rgb[:, :, ch] = np.clip(lum + (arr[:, :, ch] - lum) * saturation, 0, 255).astype(np.uint8)
    del rgb
    return out


def _outline_surface(surf: pygame.Surface, outline_col=(10, 10, 14)) -> pygame.Surface:
    """Fast NumPy-vectorized 1px crisp dark pixel outline."""
    w, h = surf.get_size()
    out = pygame.Surface((w, h), pygame.SRCALPHA)
    alpha = pygame.surfarray.array_alpha(surf)
    opaque = alpha > 110
    dilated = np.zeros_like(opaque)
    dilated[1:, :] |= opaque[:-1, :]
    dilated[:-1, :] |= opaque[1:, :]
    dilated[:, 1:] |= opaque[:, :-1]
    dilated[:, :-1] |= opaque[:, 1:]
    border = dilated & (~opaque)

    rgb = pygame.surfarray.pixels3d(out)
    a = pygame.surfarray.pixels_alpha(out)
    rgb[border] = outline_col
    a[border] = 255
    del rgb, a
    out.blit(surf, (0, 0))
    return out


def _dither_gradient(surf: pygame.Surface, y0: int, y1: int, col_top, col_bot, x0=0, x1=None):
    """Fills a vertical region with crisp ordered-dithered pixel-art gradient (no mushy blur)."""
    w, h = surf.get_size()
    if x1 is None:
        x1 = w
    y0 = max(0, y0)
    y1 = min(h, y1)
    x0 = max(0, x0)
    x1 = min(w, x1)
    if y1 <= y0 or x1 <= x0:
        return
    rh = y1 - y0
    rw = x1 - x0
    t = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]  # (rh, 1)
    # Quantize to 6 crisp pixel-art color bands using Bayer dithering
    steps = 6.0
    bayer = np.tile(_BAYER4, (rh // 4 + 2, rw // 4 + 2))[:rh, :rw]
    scaled = t * steps + (bayer - 0.5) * 0.85
    idx = np.clip(np.floor(scaled), 0, steps) / steps  # (rh, rw)

    c0 = np.array(col_top, dtype=np.float32)
    c1 = np.array(col_bot, dtype=np.float32)
    img = (c0[None, None, :] * (1.0 - idx[:, :, None]) + c1[None, None, :] * idx[:, :, None]).astype(np.uint8)
    # pygame surfarray is (W, H, 3)
    px = pygame.surfarray.pixels3d(surf)
    px[x0:x1, y0:y1] = np.transpose(img, (1, 0, 2))
    del px


# Mature, atmospheric, moody dual palettes (NO bright cartoon greens or neon toys!)
REGION_PALETTES = {
    "outskirts": {
        "muffled": {
            "grass1": (28, 30, 34), "grass2": (22, 24, 28), "grass_hi": (42, 44, 50),
            "path1": (56, 54, 54), "path2": (44, 42, 44), "path_edge": (30, 28, 32),
            "wall1": (26, 26, 32), "wall2": (16, 16, 22), "wall_top": (42, 42, 50),
            "tree1": (26, 28, 32), "tree2": (16, 18, 22), "trunk": (30, 26, 28),
            "water1": (16, 18, 24), "water2": (28, 30, 38), "accent": (96, 98, 108),
            "flower": (88, 28, 34), "roof1": (36, 34, 40), "roof2": (24, 22, 28),
            "bg": (6, 6, 9),
        },
        "restored": {
            "grass1": (52, 86, 64), "grass2": (40, 70, 52), "grass_hi": (78, 118, 84),
            "path1": (132, 114, 92), "path2": (108, 92, 74), "path_edge": (76, 64, 52),
            "wall1": (74, 70, 86), "wall2": (50, 48, 62), "wall_top": (104, 98, 118),
            "tree1": (36, 74, 54), "tree2": (24, 52, 40), "trunk": (74, 50, 40),
            "water1": (36, 86, 122), "water2": (68, 128, 164), "accent": (218, 182, 98),
            "flower": (196, 134, 78), "roof1": (122, 56, 52), "roof2": (88, 38, 36),
            "bg": (18, 26, 28),
        },
    },
    "village": {
        "muffled": {
            "grass1": (32, 33, 37), "grass2": (25, 26, 30), "grass_hi": (46, 48, 54),
            "path1": (62, 60, 62), "path2": (48, 46, 50), "path_edge": (34, 32, 38),
            "wall1": (52, 50, 56), "wall2": (34, 32, 38), "wall_top": (70, 68, 76),
            "tree1": (30, 32, 36), "tree2": (18, 20, 24), "trunk": (36, 32, 32),
            "water1": (20, 22, 26), "water2": (34, 36, 42), "accent": (92, 94, 104),
            "flower": (102, 24, 30), "roof1": (44, 42, 48), "roof2": (28, 26, 32),
            "bg": (8, 8, 12),
        },
        "restored": {
            "grass1": (58, 94, 66), "grass2": (44, 76, 52), "grass_hi": (88, 128, 86),
            "path1": (146, 128, 102), "path2": (122, 104, 82), "path_edge": (88, 74, 58),
            "wall1": (162, 148, 132), "wall2": (124, 110, 96), "wall_top": (188, 174, 156),
            "tree1": (42, 84, 56), "tree2": (28, 60, 42), "trunk": (82, 54, 40),
            "water1": (44, 102, 138), "water2": (82, 146, 178), "accent": (226, 176, 86),
            "flower": (188, 84, 98), "roof1": (132, 58, 52), "roof2": (96, 40, 36),
            "bg": (20, 28, 26),
        },
    },
    "mines": {
        "muffled": {
            "grass1": (24, 26, 30), "grass2": (18, 20, 24), "grass_hi": (38, 40, 46),
            "path1": (44, 44, 48), "path2": (32, 32, 36), "path_edge": (20, 20, 26),
            "wall1": (36, 38, 44), "wall2": (20, 22, 28), "wall_top": (54, 56, 64),
            "tree1": (42, 46, 52), "tree2": (26, 30, 36), "trunk": (38, 34, 34),
            "water1": (12, 14, 18), "water2": (24, 28, 34), "accent": (84, 92, 98),
            "flower": (98, 22, 28), "roof1": (40, 38, 44), "roof2": (26, 24, 30),
            "bg": (5, 6, 9),
        },
        "restored": {
            "grass1": (48, 44, 68), "grass2": (36, 32, 54), "grass_hi": (72, 66, 98),
            "path1": (92, 82, 102), "path2": (70, 62, 82), "path_edge": (48, 42, 60),
            "wall1": (64, 56, 88), "wall2": (40, 34, 60), "wall_top": (94, 82, 124),
            "tree1": (118, 72, 178), "tree2": (76, 44, 126), "trunk": (94, 66, 48),
            "water1": (32, 108, 122), "water2": (68, 168, 168), "accent": (224, 162, 78),
            "flower": (78, 188, 164), "roof1": (112, 76, 54), "roof2": (78, 52, 36),
            "bg": (14, 12, 24),
        },
    },
    "mountains": {
        "muffled": {
            "grass1": (56, 60, 66), "grass2": (44, 48, 54), "grass_hi": (74, 78, 86),
            "path1": (44, 46, 52), "path2": (34, 36, 42), "path_edge": (24, 26, 32),
            "wall1": (42, 46, 54), "wall2": (26, 30, 36), "wall_top": (76, 80, 88),
            "tree1": (36, 40, 46), "tree2": (22, 26, 32), "trunk": (36, 34, 36),
            "water1": (44, 48, 56), "water2": (64, 70, 78), "accent": (112, 118, 128),
            "flower": (108, 26, 34), "roof1": (46, 50, 56), "roof2": (30, 34, 40),
            "bg": (10, 12, 16),
        },
        "restored": {
            "grass1": (166, 176, 198), "grass2": (136, 148, 174), "grass_hi": (212, 196, 208),
            "path1": (102, 96, 118), "path2": (78, 74, 96), "path_edge": (54, 52, 72),
            "wall1": (74, 86, 118), "wall2": (48, 58, 86), "wall_top": (196, 174, 188),
            "tree1": (34, 78, 78), "tree2": (22, 54, 58), "trunk": (78, 56, 48),
            "water1": (74, 136, 174), "water2": (122, 184, 212), "accent": (216, 138, 162),
            "flower": (88, 178, 176), "roof1": (112, 52, 64), "roof2": (78, 34, 44),
            "bg": (22, 30, 48),
        },
    },
    "desert": {
        "muffled": {
            "grass1": (68, 66, 64), "grass2": (56, 54, 52), "grass_hi": (84, 82, 78),
            "path1": (52, 50, 48), "path2": (40, 38, 36), "path_edge": (28, 26, 26),
            "wall1": (50, 48, 46), "wall2": (34, 32, 30), "wall_top": (74, 72, 68),
            "tree1": (42, 42, 40), "tree2": (28, 28, 26), "trunk": (40, 38, 34),
            "water1": (36, 38, 40), "water2": (52, 54, 58), "accent": (110, 108, 104),
            "flower": (112, 24, 30), "roof1": (56, 54, 50), "roof2": (38, 36, 34),
            "bg": (12, 12, 11),
        },
        "restored": {
            "grass1": (176, 132, 84), "grass2": (150, 108, 66), "grass_hi": (204, 162, 106),
            "path1": (138, 92, 64), "path2": (112, 72, 48), "path_edge": (82, 50, 34),
            "wall1": (144, 100, 68), "wall2": (106, 68, 46), "wall_top": (182, 142, 96),
            "tree1": (46, 98, 66), "tree2": (30, 68, 48), "trunk": (96, 64, 42),
            "water1": (32, 118, 132), "water2": (72, 164, 174), "accent": (222, 178, 88),
            "flower": (156, 94, 192), "roof1": (74, 54, 118), "roof2": (48, 34, 82),
            "bg": (26, 20, 38),
        },
    },
}


class SpriteBank:
    """Builds and caches all mature dark pixel art surfaces cleanly."""

    def __init__(self):
        self.loom = {}          # loom[stage][dir][frame] -> Surface (24x34)
        self.slash = {}         # slash[dir][frame] -> Surface (42x42)
        self.tiles = {}         # tiles[region][state][tile_char] -> Surface (24x24)
        self.npcs = {}          # npcs[npc_id][state] -> Surface (24x34)
        self.portraits = {}     # portraits[portrait_id][state] -> Surface (44x44)
        self.enemies = {}       # enemies[enemy_type] -> [frame0, frame1]
        self.bosses = {}        # bosses[boss_id] -> Surface
        self.slides = []        # 8 high-craft dithered Surfaces (280x136)
        self.slides_reprise = []
        self.props = {}         # lamppost_bench, fallen_husk, disassembled_husk, save_lantern, etc.
        self.items = {}
        self.souls = []
        self.secret_relic = None
        self.title_logo = None

        self._build_all()

    def _build_all(self):
        self._build_loom()
        self._build_slashes()
        self._build_tiles()
        self._build_npcs_and_portraits()
        self._build_enemies()
        self._build_bosses()
        self._build_props_and_items()
        self._build_souls()
        self._build_intro_slides()
        self._build_secret_relic()
        self._build_title_logo()

    # ------------------------------------------------------------------
    # 1. THE LOOM — Tall, Skinny, Deep Indigo / Dark Blue (NO yellow!)
    # ------------------------------------------------------------------
    def _draw_loom_base(self, direction: str, frame: int) -> pygame.Surface:
        s = pygame.Surface((24, 34), pygame.SRCALPHA)
        # Authentic deep indigo/dark-blue palette honoring loomfront.png!
        hair_cap = (78, 84, 166)
        hair_side = (62, 68, 144)
        face_dark = (22, 26, 106)
        neck_col = (18, 22, 92)
        eye_glow = (146, 158, 246)
        eye_core = (206, 214, 255)
        coat_mid = (30, 38, 128)
        coat_dark = (14, 18, 78)
        coat_hi = (54, 64, 162)
        trim_col = (94, 108, 198)
        leg_col = (18, 24, 96)
        leg_dark = (10, 14, 62)

        bob = -1 if frame in (1, 3) else 0
        step_l = 2 if frame == 1 else (-1 if frame == 3 else 0)
        step_r = -step_l

        # Subtle ground shadow
        pygame.draw.ellipse(s, (0, 0, 0, 88), (7, 29, 10, 4))

        # Skinny tall legs (slender proportions!)
        if direction in ("down", "up"):
            pygame.draw.rect(s, leg_col, (9, 24 + max(0, step_l), 2, 7))
            pygame.draw.rect(s, leg_col, (13, 24 + max(0, step_r), 2, 7))
            pygame.draw.rect(s, leg_dark, (9, 29 + max(0, step_l), 2, 2))
            pygame.draw.rect(s, leg_dark, (13, 29 + max(0, step_r), 2, 2))
        else:
            pygame.draw.rect(s, leg_col, (10 + step_l, 24, 2, 7))
            pygame.draw.rect(s, leg_dark, (12 + step_r, 24, 2, 7))

        # Slender torso / dark indigo coat + thin arms
        if direction in ("down", "up"):
            # Narrow torso (width 6) + thin arms (width 2 each)
            pygame.draw.rect(s, coat_dark, (7, 14 + bob, 2, 10))   # Left skinny arm
            pygame.draw.rect(s, coat_dark, (15, 14 + bob, 2, 10))  # Right skinny arm
            pygame.draw.rect(s, coat_mid, (9, 14 + bob, 6, 11))    # Slender torso
            pygame.draw.line(s, coat_hi, (10, 15 + bob), (10, 23 + bob))
            pygame.draw.rect(s, trim_col, (9, 14 + bob, 6, 1))     # Subtle slate-blue collar
            if direction == "down":
                pygame.draw.line(s, coat_dark, (12, 16 + bob), (12, 24 + bob))
            else:
                pygame.draw.line(s, coat_hi, (13, 15 + bob), (13, 23 + bob))
        else:
            # Side profile — very lean like loomright.png!
            pygame.draw.rect(s, coat_mid, (9, 14 + bob, 6, 11))
            pygame.draw.rect(s, coat_dark, (11, 14 + bob, 2, 10))  # Slender hanging arm
            pygame.draw.rect(s, trim_col, (9, 14 + bob, 6, 1))
            # Subtle fluttering dark-blue coat hem behind
            hem = 1 if frame in (1, 2) else 0
            if direction == "right":
                pygame.draw.rect(s, coat_dark, (7 - hem, 21 + bob, 2 + hem, 4))
            else:
                pygame.draw.rect(s, coat_dark, (15, 21 + bob, 2 + hem, 4))

        # Distinct skinny neck (2px wide!)
        pygame.draw.rect(s, neck_col, (11, 12 + bob, 2, 2))

        # Slender Head (deep midnight blue face + muted slate-indigo hair tufts!)
        if direction == "down":
            pygame.draw.rect(s, face_dark, (9, 5 + bob, 6, 7))
            pygame.draw.rect(s, hair_cap, (9, 3 + bob, 6, 2))
            pygame.draw.rect(s, hair_side, (7, 5 + bob, 2, 5))
            pygame.draw.rect(s, hair_side, (15, 5 + bob, 2, 5))
            # Haunting periwinkle glowing eyes
            pygame.draw.rect(s, eye_glow, (9, 7 + bob, 2, 3))
            pygame.draw.rect(s, eye_glow, (13, 7 + bob, 2, 3))
            s.set_at((10, 7 + bob), eye_core)
            s.set_at((13, 7 + bob), eye_core)
        elif direction == "up":
            pygame.draw.rect(s, hair_cap, (9, 3 + bob, 6, 3))
            pygame.draw.rect(s, hair_side, (7, 5 + bob, 10, 6))
            pygame.draw.rect(s, face_dark, (9, 10 + bob, 6, 2))
        elif direction == "right":
            pygame.draw.rect(s, hair_cap, (8, 3 + bob, 7, 4))
            pygame.draw.rect(s, hair_side, (7, 5 + bob, 4, 6))
            pygame.draw.rect(s, face_dark, (11, 7 + bob, 4, 5))
            pygame.draw.rect(s, eye_glow, (13, 7 + bob, 2, 3))
            s.set_at((14, 7 + bob), eye_core)
        else:
            pygame.draw.rect(s, hair_cap, (9, 3 + bob, 7, 4))
            pygame.draw.rect(s, hair_side, (13, 5 + bob, 4, 6))
            pygame.draw.rect(s, face_dark, (9, 7 + bob, 4, 5))
            pygame.draw.rect(s, eye_glow, (9, 7 + bob, 2, 3))
            s.set_at((9, 7 + bob), eye_core)

        return _outline_surface(s, (6, 6, 12))

    def _build_loom(self):
        sats = [1.0, 0.70, 0.44, 0.18, 0.0]
        base_frames = {d: [self._draw_loom_base(d, f) for f in range(4)] for d in ("down", "up", "left", "right")}
        for stage, sat in enumerate(sats):
            self.loom[stage] = {d: [_desaturate_surface(img, sat) for img in base_frames[d]] for d in base_frames}

    # ------------------------------------------------------------------
    # 2. SHARP STEEL-COBALT SLASH ARCS (Hollow Knight / Dark Fantasy feel)
    # ------------------------------------------------------------------
    def _build_slashes(self):
        right_frames = []
        for f in range(4):
            surf = pygame.Surface((42, 42), pygame.SRCALPHA)
            if f == 0:
                pts = [(14, 5), (27, 9), (36, 21), (27, 33), (14, 37), (23, 29), (28, 21), (23, 13)]
                pygame.draw.polygon(surf, (218, 226, 255, 240), pts)
                pygame.draw.lines(surf, (92, 114, 232, 255), False, [(15, 6), (28, 10), (36, 21), (28, 32), (15, 36)], 2)
            elif f == 1:
                pts = [(12, 3), (30, 8), (39, 21), (30, 34), (12, 39), (25, 30), (30, 21), (25, 12)]
                pygame.draw.polygon(surf, (246, 248, 255, 255), pts)
                pygame.draw.lines(surf, (132, 152, 248, 245), False, [(14, 5), (29, 10), (37, 21), (29, 32), (14, 37)], 2)
            elif f == 2:
                pts = [(16, 8), (31, 13), (38, 21), (31, 29), (16, 34), (26, 26), (31, 21), (26, 16)]
                pygame.draw.polygon(surf, (176, 188, 244, 175), pts)
            else:
                pygame.draw.lines(surf, (138, 146, 198, 90), False, [(20, 12), (32, 17), (36, 21), (32, 25), (20, 30)], 2)
            right_frames.append(surf)

        self.slash["right"] = right_frames
        self.slash["left"] = [pygame.transform.flip(s, True, False) for s in right_frames]
        self.slash["up"] = [pygame.transform.rotate(s, 90) for s in right_frames]
        self.slash["down"] = [pygame.transform.rotate(s, -90) for s in right_frames]

    # ------------------------------------------------------------------
    # 3. DUAL-PALETTE 24x24 TILESETS (+ Pitch-Black Void tile 'V'!)
    # ------------------------------------------------------------------
    def _make_tile(self, region: str, state: str, kind: str) -> pygame.Surface:
        p = REGION_PALETTES[region][state]
        T = TILE_SIZE
        s = pygame.Surface((T, T), pygame.SRCALPHA)
        rng = random.Random(hash((region, kind)) & 0xFFFFFFFF)

        if kind == "V":  # Pitch-black abyss / void (solid wall for the spawn room!)
            s.fill((4, 4, 6))
            return s

        def base_ground():
            s.fill(p["grass1"])
            for _ in range(22):
                x, y = rng.randint(0, T - 2), rng.randint(0, T - 2)
                c = p["grass2"] if rng.random() < 0.72 else p["grass_hi"]
                s.fill(c, (x, y, rng.randint(1, 3), 1))
            if region == "desert":
                for ry in (5, 13, 20):
                    pygame.draw.line(s, p["grass2"], (2, ry), (12, ry + 1))
                    pygame.draw.line(s, p["grass_hi"], (12, ry - 1), (22, ry))
            elif region == "mines":
                pygame.draw.rect(s, p["grass2"], (0, 0, T, T), 1)
                pygame.draw.line(s, p["grass2"], (12, 0), (12, 12))
                pygame.draw.line(s, p["grass2"], (0, 12), (T, 12))

        if kind == ".":
            base_ground()
        elif kind == ",":
            base_ground()
            for gx, gy in ((4, 7), (15, 5), (9, 17), (18, 16)):
                s.set_at((gx, gy), p["grass_hi"])
                s.set_at((gx + 1, gy - 1), p["grass_hi"])
            if state == "restored":
                for fx, fy in ((6, 10), (17, 14)):
                    s.fill(p["flower"], (fx, fy, 2, 2))
            else:
                # Subtle dark dried crimson/ash stain flecks in muffled wilds
                if rng.random() < 0.4:
                    s.fill((68, 14, 18), (7, 13, 3, 2))
                    s.set_at((10, 14), (48, 10, 14))
        elif kind == "p":  # Weathered worn dirt/stone cobblestone path
            s.fill(p["path1"])
            pygame.draw.rect(s, p["path2"], (1, 1, 10, 10), 1)
            pygame.draw.rect(s, p["path2"], (12, 2, 10, 9), 1)
            pygame.draw.rect(s, p["path2"], (2, 13, 12, 9), 1)
            pygame.draw.rect(s, p["path2"], (15, 13, 8, 9), 1)
            for _ in range(16):
                s.set_at((rng.randint(0, T - 1), rng.randint(0, T - 1)), p["path_edge"])
            # Weathered fracture crack
            pygame.draw.line(s, p["path_edge"], (5, 8), (11, 12))
        elif kind == "b":  # Creaking dark timber bridge
            s.fill(p["trunk"])
            for y in range(0, T, 6):
                pygame.draw.rect(s, p["path2"], (0, y, T, 5))
                pygame.draw.line(s, p["wall2"], (0, y + 5), (T, y + 5))
                s.set_at((3, y + 2), p["wall2"])
                s.set_at((T - 4, y + 2), p["wall2"])
        elif kind == "#":  # Heavy weathered masonry / cliff rock
            s.fill(p["wall1"])
            pygame.draw.rect(s, p["wall_top"], (0, 0, T, 6))
            pygame.draw.line(s, p["wall2"], (0, 6), (T, 6))
            pygame.draw.line(s, p["wall2"], (0, 14), (T, 14))
            pygame.draw.line(s, p["wall2"], (11, 6), (11, 14))
            pygame.draw.line(s, p["wall2"], (5, 14), (5, T))
            pygame.draw.line(s, p["wall2"], (18, 14), (18, T))
            pygame.draw.rect(s, p["wall2"], (0, T - 2, T, 2))
        elif kind == "T":  # Dead gnarled tree (muffled) -> mature deep forest tree (restored)
            base_ground()
            pygame.draw.ellipse(s, (0, 0, 0, 90), (4, 18, 16, 5))
            if region == "mines":
                pts = [(12, 2), (19, 10), (17, 21), (7, 21), (5, 10)]
                pygame.draw.polygon(s, p["tree1"], pts)
                pygame.draw.polygon(s, p["tree2"], [(12, 2), (19, 10), (17, 21), (12, 21)])
                pygame.draw.line(s, p["accent"] if state == "restored" else p["wall_top"], (10, 5), (9, 16))
            elif region == "desert":
                pygame.draw.rect(s, p["trunk"], (10, 10, 4, 11))
                if state == "muffled":
                    # Dead bleached leafless palm ribs
                    pygame.draw.line(s, p["tree1"], (12, 10), (4, 5), 2)
                    pygame.draw.line(s, p["tree1"], (12, 10), (20, 6), 2)
                    pygame.draw.line(s, p["tree1"], (12, 10), (12, 3), 2)
                else:
                    pygame.draw.ellipse(s, p["tree1"], (3, 3, 18, 10))
                    pygame.draw.ellipse(s, p["tree2"], (6, 6, 12, 7))
            else:
                if state == "muffled":
                    # Haunting dead leafless gnarled tree silhouette!
                    pygame.draw.rect(s, (14, 14, 18), (10, 11, 4, 11))
                    pygame.draw.line(s, (14, 14, 18), (11, 13), (5, 7), 2)
                    pygame.draw.line(s, (14, 14, 18), (13, 12), (19, 6), 2)
                    pygame.draw.line(s, (14, 14, 18), (11, 11), (9, 3), 2)
                    pygame.draw.line(s, (28, 30, 36), (5, 7), (3, 4), 1)
                    pygame.draw.line(s, (28, 30, 36), (19, 6), (21, 3), 1)
                else:
                    pygame.draw.rect(s, p["trunk"], (9, 14, 6, 8))
                    pygame.draw.circle(s, p["tree2"], (12, 11), 9)
                    pygame.draw.circle(s, p["tree1"], (11, 9), 8)
                    pygame.draw.circle(s, p["grass_hi"], (9, 6), 3)
        elif kind == "~":
            s.fill(p["water1"])
            for wy in (5, 13, 19):
                wx = (wy * 3) % 10
                pygame.draw.line(s, p["water2"], (wx, wy), (wx + 8, wy))
                pygame.draw.line(s, p["water2"], (wx + 12, wy + 2), (min(T - 1, wx + 18), wy + 2))
        elif kind == "i":
            s.fill(p["water2"])
            pygame.draw.rect(s, p["water1"], (0, 0, T, T), 1)
            pygame.draw.line(s, (190, 210, 228), (4, 5), (10, 11))
            pygame.draw.line(s, (190, 210, 228), (14, 12), (20, 18))
        elif kind == "H":
            s.fill(p["roof1"])
            for ry in range(0, T, 6):
                pygame.draw.line(s, p["roof2"], (0, ry + 5), (T, ry + 5))
                off = 4 if (ry // 6) % 2 else 0
                for rx in range(off, T, 8):
                    pygame.draw.line(s, p["roof2"], (rx, ry), (rx, ry + 5))
            pygame.draw.rect(s, p["roof2"], (0, T - 3, T, 3))
        elif kind == "H_wall":
            s.fill(p["wall1"])
            pygame.draw.rect(s, p["wall2"], (0, 0, T, 2))
            pygame.draw.rect(s, p["wall2"], (0, T - 3, T, 3))
            pygame.draw.line(s, p["wall2"], (0, 0), (0, T))
            win_col = (224, 178, 86) if state == "restored" else (12, 12, 16)
            pygame.draw.rect(s, p["wall2"], (6, 6, 12, 11))
            pygame.draw.rect(s, win_col, (7, 7, 10, 9))
            pygame.draw.line(s, p["wall2"], (12, 7), (12, 16))
            pygame.draw.line(s, p["wall2"], (7, 11), (17, 11))
            if state == "muffled":
                # Cracked window pane in dead town
                pygame.draw.line(s, (62, 62, 70), (8, 8), (15, 14))
        elif kind == "H_door":
            s.fill(p["wall1"])
            pygame.draw.rect(s, p["wall2"], (0, T - 3, T, 3))
            pygame.draw.rect(s, p["trunk"], (5, 5, 14, 19))
            inner = tuple(max(0, c - 20) for c in p["trunk"])
            pygame.draw.rect(s, inner, (7, 7, 10, 17))
            knob = (224, 186, 94) if state == "restored" else (86, 86, 94)
            pygame.draw.rect(s, knob, (14, 14, 2, 2))
        elif kind == "R":
            base_ground()
            for y in range(2, T, 6):
                pygame.draw.rect(s, p["trunk"], (4, y, 16, 2))
            pygame.draw.line(s, (108, 112, 124), (7, 0), (7, T), 2)
            pygame.draw.line(s, (108, 112, 124), (16, 0), (16, T), 2)
        elif kind == "S":
            base_ground()
            pygame.draw.lines(s, (8, 8, 10), False, [(3, 4), (10, 9), (8, 16), (19, 20)], 3)
            pygame.draw.lines(s, (220, 220, 230), False, [(4, 4), (11, 9), (9, 16), (19, 19)], 1)
            for _ in range(10):
                px, py = rng.randint(4, 19), rng.randint(4, 19)
                s.set_at((px, py), (235, 235, 240) if rng.random() > 0.5 else (14, 14, 18))
        elif kind == "f":
            s.fill(p["path2"])
            pygame.draw.rect(s, p["path1"], (2, 2, T - 4, T - 4))
            pygame.draw.rect(s, p["path_edge"], (0, 0, T, T), 1)
        elif kind == "c":
            base_ground()
            pygame.draw.ellipse(s, (0, 0, 0, 90), (4, 17, 16, 5))
            pygame.draw.rect(s, p["wall2"], (5, 11, 14, 9))
            pygame.draw.rect(s, p["wall1"], (6, 6, 12, 7))
            pygame.draw.rect(s, p["wall_top"], (8, 3, 8, 5))
        elif kind == "D":
            s.fill((14, 14, 18))
            for bx in range(3, T, 5):
                pygame.draw.rect(s, (150, 150, 162), (bx, 0, 2, T))
            pygame.draw.rect(s, (218, 218, 228), (0, 10, T, 4))
        elif kind == "G":
            s.fill(p["path1"])
            pygame.draw.rect(s, p["accent"], (0, 0, T, 2))
            pygame.draw.rect(s, p["accent"], (0, T - 2, T, 2))
            pygame.draw.rect(s, p["path2"], (4, 6, 16, 12), 1)
        elif kind == "P":  # Undertale-style carved stone pillar / Ruins column (solid)
            s.fill(p["path2"])
            pygame.draw.rect(s, p["wall2"], (4, 0, 16, T))
            pygame.draw.rect(s, p["wall1"], (5, 2, 14, T - 4))
            pygame.draw.rect(s, p["wall_top"], (3, 0, 18, 5))
            pygame.draw.rect(s, p["wall_top"], (3, T - 4, 18, 4))
            pygame.draw.line(s, p["wall2"], (9, 5), (9, T - 4))
            pygame.draw.line(s, p["wall2"], (14, 5), (14, T - 4))
        elif kind == "r":  # Cliff / bridge railing / low fence (solid, shows abyss or ground behind)
            s.fill((6, 6, 9))
            pygame.draw.rect(s, p["wall2"], (0, 6, T, 4))
            pygame.draw.rect(s, p["wall1"], (0, 7, T, 2))
            pygame.draw.rect(s, p["wall2"], (0, 14, T, 3))
            for rx in (3, 11, 19):
                pygame.draw.rect(s, p["wall_top"], (rx, 4, 3, 18))
                pygame.draw.rect(s, p["wall2"], (rx + 2, 4, 1, 18))
        elif kind == "C":  # Undertale interior runner carpet / weathered rug (walkable)
            c1 = (94, 34, 46) if state == "restored" else (38, 36, 42)
            c2 = (144, 108, 62) if state == "restored" else (64, 62, 70)
            s.fill(c1)
            pygame.draw.rect(s, c2, (0, 0, T, 2))
            pygame.draw.rect(s, c2, (0, T - 2, T, 2))
            pygame.draw.rect(s, tuple(max(0, c - 14) for c in c1), (4, 5, T - 8, T - 10), 1)
        elif kind == "w":  # Undertale 2.5D cliff drop / wall lip edge (solid)
            s.fill((6, 6, 9))
            pygame.draw.rect(s, p["wall_top"], (0, 0, T, 5))
            pygame.draw.rect(s, p["wall1"], (0, 5, T, 8))
            pygame.draw.rect(s, p["wall2"], (0, 13, T, 6))
            pygame.draw.line(s, p["wall2"], (6, 5), (6, 17))
            pygame.draw.line(s, p["wall2"], (17, 5), (17, 17))
        elif kind == "L":  # Unlit/dim walkway streetlamp post (solid decor!)
            base_ground()
            pygame.draw.ellipse(s, (0, 0, 0, 95), (7, 18, 10, 4))
            pygame.draw.rect(s, (14, 14, 18), (10, 4, 4, 16))
            pygame.draw.rect(s, (34, 34, 42), (8, 18, 8, 3))
            lamp_c = (218, 184, 102) if state == "restored" else (78, 78, 84)
            pygame.draw.rect(s, lamp_c, (9, 2, 6, 4))
        else:
            base_ground()
        return s

    def _build_tiles(self):
        kinds = [".", ",", "p", "b", "#", "T", "~", "i", "H", "H_wall", "H_door", "R", "S", "f", "c", "D", "G", "V", "P", "r", "C", "w", "L"]
        for reg in REGION_PALETTES:
            self.tiles[reg] = {"muffled": {}, "restored": {}}
            for st in ("muffled", "restored"):
                for k in kinds:
                    self.tiles[reg][st][k] = self._make_tile(reg, st, k)

    # ------------------------------------------------------------------
    # 4. MATURE NPCs & PORTRAITS (Sick/Bloodied/Black Before Revival!)
    # ------------------------------------------------------------------
    def _draw_npc_restored(self, coat, hair, skin, hat=None, small=False) -> pygame.Surface:
        """Grounded, taller, non-childish slender Deltarune-proportion NPC after revival."""
        s = pygame.Surface((24, 34), pygame.SRCALPHA)
        pygame.draw.ellipse(s, (0, 0, 0, 82), (7, 29, 10, 4))
        top_y = 10 if small else 5
        # Slender legs
        pygame.draw.rect(s, (36, 32, 42), (9, 24, 2, 7))
        pygame.draw.rect(s, (36, 32, 42), (13, 24, 2, 7))
        # Slender coat + hanging arms
        body_h = 10 if small else 13
        dark_coat = tuple(max(0, c - 30) for c in coat)
        pygame.draw.rect(s, dark_coat, (7, top_y + 7, 2, body_h - 1))
        pygame.draw.rect(s, dark_coat, (15, top_y + 7, 2, body_h - 1))
        pygame.draw.rect(s, coat, (9, top_y + 7, 6, body_h))
        # Neck & head
        pygame.draw.rect(s, skin, (11, top_y + 5, 2, 2))
        pygame.draw.rect(s, skin, (9, top_y, 6, 6))
        pygame.draw.rect(s, hair, (8, top_y - 2, 8, 3))
        pygame.draw.rect(s, hair, (8, top_y, 1, 5))
        pygame.draw.rect(s, hair, (15, top_y, 1, 5))
        # Mature eyes
        pygame.draw.rect(s, (22, 20, 30), (10, top_y + 2, 1, 2))
        pygame.draw.rect(s, (22, 20, 30), (13, top_y + 2, 1, 2))

        if hat == "apron":
            pygame.draw.rect(s, (214, 206, 194), (10, top_y + 9, 4, 9))
        elif hat == "helmet":
            pygame.draw.rect(s, (176, 138, 52), (8, top_y - 3, 8, 3))
            pygame.draw.rect(s, (242, 224, 152), (11, top_y - 2, 2, 2))
        elif hat == "hood":
            pygame.draw.rect(s, (132, 52, 62), (7, top_y - 3, 10, 4))
        elif hat == "turban":
            pygame.draw.rect(s, (84, 64, 134), (7, top_y - 4, 10, 5))
            pygame.draw.rect(s, (214, 178, 84), (11, top_y - 3, 2, 2))
        elif hat == "clock":
            pygame.draw.rect(s, (72, 52, 46), (8, top_y - 4, 8, 3))
            pygame.draw.rect(s, (194, 158, 72), (11, top_y + 10, 2, 3))
        return _outline_surface(s, (10, 10, 14))

    def _draw_npc_muffled_main(self, base_restored: pygame.Surface) -> pygame.Surface:
        """Main characters before revival: gaunt, pale, hunched, sick, almost dead, blood-stained!"""
        s = _desaturate_surface(base_restored, 0.0)
        # Shift posture downward 2px (slumped, barely standing!) and add dark crimson blood stain
        out = pygame.Surface((24, 34), pygame.SRCALPHA)
        out.blit(s, (0, 2))
        # Dark blood pool beneath feet & faint crimson smear on chest/mouth
        pygame.draw.ellipse(out, (96, 12, 18, 210), (5, 28, 13, 5))
        pygame.draw.rect(out, (138, 18, 24), (11, 16, 2, 4))
        pygame.draw.rect(out, (112, 14, 20), (12, 20, 1, 3))
        # Hollow black sunken eye pits
        pygame.draw.rect(out, (4, 4, 6), (9, 8, 2, 3))
        pygame.draw.rect(out, (4, 4, 6), (13, 8, 2, 3))
        return out

    def _draw_npc_muffled_black(self, slumped: bool = False) -> pygame.Surface:
        """Non-main characters before revival: COMPLETELY PITCH-BLACK gaunt sick/bloodied husks!"""
        s = pygame.Surface((24, 34), pygame.SRCALPHA)
        # Dark blood pool beneath the figure
        pygame.draw.ellipse(s, (118, 12, 18, 230), (4, 26, 16, 6))
        if slumped:
            # Hunched pitch-black figure curled nearly onto its knees, bleeding
            pygame.draw.polygon(s, (6, 6, 8), [(12, 10), (16, 14), (12, 18), (8, 14)])  # Pointed black head
            pygame.draw.polygon(s, (26, 26, 30), [(12, 11), (14, 14), (10, 14)])        # Dim crown facet
            pygame.draw.rect(s, (6, 6, 8), (9, 18, 6, 9))
            pygame.draw.line(s, (6, 6, 8), (9, 19), (6, 27), 2)
            pygame.draw.line(s, (6, 6, 8), (15, 19), (18, 27), 2)
            pygame.draw.line(s, (148, 16, 22), (11, 21), (12, 28), 2)  # Dark crimson blood drip
        else:
            # Tall spindly pitch-black figure trembling & hunched forward
            pygame.draw.polygon(s, (6, 6, 8), [(12, 4), (16, 9), (12, 13), (8, 9)])
            pygame.draw.polygon(s, (28, 28, 34), [(12, 6), (14, 9), (10, 9)])
            pygame.draw.rect(s, (6, 6, 8), (11, 13, 2, 2))  # Thin neck
            pygame.draw.rect(s, (6, 6, 8), (9, 15, 6, 10))  # Slender black torso
            pygame.draw.line(s, (6, 6, 8), (8, 16), (6, 26), 2)
            pygame.draw.line(s, (6, 6, 8), (16, 16), (18, 26), 2)
            pygame.draw.rect(s, (6, 6, 8), (9, 25, 2, 6))
            pygame.draw.rect(s, (6, 6, 8), (13, 25, 2, 6))
            # Stark blood fractures across pitch-black chest
            pygame.draw.line(s, (152, 18, 24), (10, 18), (14, 21), 1)
            pygame.draw.line(s, (132, 14, 20), (12, 21), (11, 26), 1)
        return _outline_surface(s, (32, 30, 36))

    def _draw_portrait(self, coat, hair, skin, hat, restored: bool, is_main: bool = True) -> pygame.Surface:
        s = pygame.Surface((44, 44), pygame.SRCALPHA)
        if not restored and not is_main:
            # Completely pitch-black shadowed figure with stark blood drip & void face
            s.fill((6, 6, 8))
            pygame.draw.polygon(s, (14, 14, 18), [(22, 6), (33, 18), (29, 32), (15, 32), (11, 18)])
            pygame.draw.rect(s, (10, 10, 14), (8, 32, 28, 12))
            pygame.draw.line(s, (138, 16, 24), (21, 24), (20, 38), 2)
            pygame.draw.line(s, (96, 12, 18), (24, 26), (25, 35), 1)
            pygame.draw.rect(s, (78, 76, 84), (0, 0, 44, 44), 2)
            return s

        bg = (22, 20, 30) if restored else (10, 10, 14)
        s.fill(bg)
        # Shoulders & slender neck
        pygame.draw.rect(s, coat, (8, 32, 28, 12))
        pygame.draw.rect(s, skin, (19, 26, 6, 7))
        # More mature elongated face shape (NOT round chibi box!)
        pygame.draw.polygon(s, skin, [(14, 10), (30, 10), (29, 24), (22, 28), (15, 24)])
        # Hair
        pygame.draw.rect(s, hair, (12, 5, 20, 7))
        pygame.draw.rect(s, hair, (12, 11, 3, 13))
        pygame.draw.rect(s, hair, (29, 11, 3, 13))

        if restored:
            # Grounded, mature, slightly weary-but-relieved eyes & calm subtle expression
            pygame.draw.rect(s, (24, 22, 32), (16, 16, 3, 3))
            pygame.draw.rect(s, (24, 22, 32), (25, 16, 3, 3))
            s.set_at((16, 16), (235, 232, 226))
            s.set_at((25, 16), (235, 232, 226))
            # Subtle brow & gentle weary mouth (no cartoon blush!)
            pygame.draw.line(s, tuple(max(0, c - 40) for c in skin), (15, 14), (19, 14))
            pygame.draw.line(s, tuple(max(0, c - 40) for c in skin), (25, 14), (29, 14))
            pygame.draw.line(s, (118, 66, 68), (19, 23), (24, 23))
            s.set_at((25, 22), (118, 66, 68))
        else:
            # Sick, almost dead: deep bruised hollows, gaunt cheekbones, dark crimson trickle!
            pygame.draw.rect(s, (16, 16, 20), (15, 15, 5, 5))
            pygame.draw.rect(s, (16, 16, 20), (24, 15, 5, 5))
            s.set_at((17, 17), (140, 140, 148))
            s.set_at((26, 17), (140, 140, 148))
            # Hollow gaunt cheek lines
            pygame.draw.line(s, (68, 68, 74), (15, 21), (17, 24))
            pygame.draw.line(s, (68, 68, 74), (28, 21), (26, 24))
            # Parted exhausted mouth + faint dark blood trickle
            pygame.draw.rect(s, (24, 18, 22), (19, 23, 6, 2))
            pygame.draw.line(s, (146, 18, 26), (24, 24), (24, 29))

        if hat == "helmet":
            pygame.draw.rect(s, (176, 138, 52), (12, 3, 20, 7))
            pygame.draw.rect(s, (242, 224, 152), (20, 4, 4, 4))
        elif hat == "hood":
            pygame.draw.rect(s, (132, 52, 62), (11, 3, 22, 7))
        elif hat == "turban":
            pygame.draw.rect(s, (84, 64, 134), (11, 2, 22, 8))
            pygame.draw.rect(s, (214, 178, 84), (20, 4, 4, 4))

        if not restored:
            # Desaturate skin/clothes ONLY while preserving dark crimson blood stain!
            blood_mask = []
            for y in range(44):
                for x in range(44):
                    r, g, b, a = s.get_at((x, y))
                    if r > 110 and g < 40 and b < 45:
                        blood_mask.append((x, y, (r, g, b, a)))
            s = _desaturate_surface(s, 0.0)
            for x, y, col in blood_mask:
                s.set_at((x, y), col)
        pygame.draw.rect(s, (218, 214, 206) if restored else (96, 94, 102), (0, 0, 44, 44), 2)
        return s

    def _build_npcs_and_portraits(self):
        # (coat, hair, skin, hat, small, is_main_character)
        specs = {
            "mara": ((148, 74, 62), (76, 52, 44), (218, 184, 160), "apron", False, True),
            "pip": ((56, 114, 86), (154, 112, 58), (222, 190, 166), None, True, True),
            "ellis": ((68, 74, 108), (144, 146, 156), (212, 178, 156), "clock", False, True),
            "bram": ((104, 70, 52), (54, 40, 36), (198, 160, 134), "helmet", False, True),
            "soren": ((58, 84, 122), (176, 182, 196), (214, 184, 166), "hood", False, True),
            "nadia": ((98, 62, 136), (34, 28, 46), (178, 134, 102), "turban", False, True),
            "milo": ((52, 92, 108), (38, 36, 48), (212, 182, 158), None, False, True),
            "otis": ((132, 92, 54), (92, 56, 38), (218, 184, 162), "helmet", True, True),
            # Non-main NPCs -> COMPLETELY PITCH BLACK sick/bloodied husks before revival!
            "miner": ((76, 68, 96), (44, 38, 48), (202, 166, 142), "helmet", False, False),
            "climber": ((118, 62, 72), (68, 48, 46), (210, 176, 156), "hood", False, False),
            "nomad": ((142, 96, 58), (42, 34, 34), (174, 130, 98), "turban", False, False),
            "villager": ((76, 98, 118), (68, 50, 40), (214, 180, 156), None, False, False),
            "villager_slumped": ((86, 72, 92), (56, 46, 44), (208, 174, 150), None, False, False),
        }
        for nid, (coat, hair, skin, hat, small, is_main) in specs.items():
            rest = self._draw_npc_restored(coat, hair, skin, hat, small)
            if is_main:
                muff = self._draw_npc_muffled_main(rest)
            else:
                muff = self._draw_npc_muffled_black(slumped=(nid == "villager_slumped"))
            self.npcs[nid] = {"restored": rest, "muffled": muff}
            self.portraits[nid] = {
                "restored": self._draw_portrait(coat, hair, skin, hat, True, is_main),
                "muffled": self._draw_portrait(coat, hair, skin, hat, False, is_main),
            }

        # Custom deadpan wry grin detail on restored Milo & panicked wide eyes on restored Otis
        mp = self.portraits["milo"]["restored"]
        pygame.draw.line(mp, (38, 36, 48), (15, 15), (20, 16), 1)
        pygame.draw.line(mp, (38, 36, 48), (24, 16), (29, 15), 1)
        pygame.draw.line(mp, (118, 66, 68), (19, 23), (26, 21), 1)

        op = self.portraits["otis"]["restored"]
        pygame.draw.rect(op, (242, 240, 236), (15, 15, 4, 4))
        pygame.draw.rect(op, (242, 240, 236), (24, 15, 4, 4))
        pygame.draw.rect(op, (18, 18, 24), (17, 17, 1, 1))
        pygame.draw.rect(op, (18, 18, 24), (26, 17, 1, 1))
        pygame.draw.ellipse(op, (96, 162, 236), (30, 12, 3, 5))

        # Patch — uncanny, oddly upright, cracked-grin stitched stray (heya.mp3 / Your Best Friend vibe!)
        def make_patch_sprite(restored: bool) -> pygame.Surface:
            s = pygame.Surface((24, 34), pygame.SRCALPHA)
            pygame.draw.ellipse(s, (0, 0, 0, 88), (7, 29, 10, 4))
            coat = (138, 104, 52) if restored else (36, 36, 42)
            patch_c = (182, 74, 78) if restored else (84, 84, 92)
            scarf = (196, 166, 74) if restored else (124, 124, 134)
            mask = (232, 226, 212) if restored else (206, 206, 212)
            pygame.draw.rect(s, (24, 24, 30), (9, 24, 2, 7))
            pygame.draw.rect(s, (24, 24, 30), (13, 24, 2, 7))
            pygame.draw.rect(s, coat, (8, 15, 8, 10))
            pygame.draw.rect(s, patch_c, (9, 18, 3, 4))
            pygame.draw.rect(s, scarf, (8, 14, 8, 2))
            pygame.draw.rect(s, mask, (8, 7, 8, 7))
            # Wide stark unsettlingly cheerful eyes & grin
            pygame.draw.rect(s, (10, 10, 14), (10, 9, 1, 2))
            pygame.draw.rect(s, (10, 10, 14), (13, 9, 1, 2))
            pygame.draw.line(s, (10, 10, 14), (9, 12), (14, 12), 1)
            return _outline_surface(s, (12, 12, 16))

        def make_patch_portrait(restored: bool) -> pygame.Surface:
            p = pygame.Surface((44, 44))
            p.fill((22, 18, 28) if restored else (8, 8, 12))
            coat = (138, 104, 52) if restored else (32, 32, 38)
            scarf = (196, 166, 74) if restored else (112, 112, 122)
            mask = (232, 226, 212) if restored else (208, 208, 214)
            pygame.draw.rect(p, coat, (8, 32, 28, 12))
            pygame.draw.rect(p, scarf, (11, 28, 22, 5))
            pygame.draw.polygon(p, mask, [(13, 8), (31, 8), (30, 26), (22, 30), (14, 26)])
            # Hairline crack across forehead of mask
            pygame.draw.lines(p, (54, 52, 60), False, [(26, 8), (24, 13), (26, 16)], 1)
            # Cheerful wide crescent eyes & big Undertale-style grin!
            pygame.draw.rect(p, (10, 10, 14), (16, 14, 3, 4))
            pygame.draw.rect(p, (10, 10, 14), (25, 14, 3, 4))
            pygame.draw.lines(p, (10, 10, 14), False, [(15, 22), (18, 25), (26, 25), (29, 22)], 2)
            pygame.draw.rect(p, (218, 214, 206) if restored else (106, 106, 116), (0, 0, 44, 44), 2)
            return p

        self.npcs["patch"] = {"muffled": make_patch_sprite(False), "restored": make_patch_sprite(True)}
        self.portraits["patch"] = {"muffled": make_patch_portrait(False), "restored": make_patch_portrait(True)}

        # Static / Lamppost-Man portrait
        sp = pygame.Surface((44, 44))
        sp.fill((6, 6, 8))
        pygame.draw.polygon(sp, (18, 18, 22), [(16, 14), (23, 21), (16, 28), (9, 21)])
        pygame.draw.polygon(sp, (48, 48, 54), [(16, 16), (20, 21), (12, 21)])
        pygame.draw.rect(sp, (14, 14, 18), (11, 28, 10, 16))
        pygame.draw.lines(sp, (22, 22, 28), False, [(36, 44), (36, 18), (30, 11), (24, 11)], 4)
        pygame.draw.rect(sp, (112, 110, 104), (23, 13, 5, 3))
        for rx in (21, 25, 29):
            pygame.draw.line(sp, (74, 72, 68), (25, 16), (rx, 24), 1)
        pygame.draw.rect(sp, (96, 94, 102), (0, 0, 44, 44), 2)
        self.portraits["lamppost"] = {"muffled": sp, "restored": sp}

        # Pixelated Carrier Scourer NPC (directly from user's carrier.png! NPC, NOT a combat enemy!)
        c_muff = pygame.Surface((34, 36), pygame.SRCALPHA)
        pygame.draw.ellipse(c_muff, (96, 12, 18, 195), (6, 29, 18, 5))
        pygame.draw.polygon(c_muff, (6, 6, 8), [(13, 4), (18, 9), (13, 14), (8, 9)])
        pygame.draw.polygon(c_muff, (48, 48, 54), [(13, 6), (16, 9), (10, 9)])
        pygame.draw.rect(c_muff, (6, 6, 8), (12, 14, 3, 12))
        pygame.draw.line(c_muff, (6, 6, 8), (12, 26), (9, 33), 2)
        pygame.draw.line(c_muff, (6, 6, 8), (14, 26), (17, 33), 2)
        pygame.draw.line(c_muff, (12, 12, 16), (3, 16), (26, 14), 2)
        pygame.draw.lines(c_muff, (6, 6, 8), False, [(12, 16), (8, 20), (5, 17)], 2)
        pygame.draw.line(c_muff, (38, 38, 44), (24, 14), (20, 20), 1)
        pygame.draw.line(c_muff, (38, 38, 44), (24, 14), (29, 20), 1)
        pygame.draw.polygon(c_muff, (8, 8, 10), [(19, 20), (30, 20), (28, 27), (21, 27)])
        pygame.draw.line(c_muff, (64, 64, 72), (20, 21), (29, 21), 1)
        pygame.draw.line(c_muff, (148, 16, 22), (13, 17), (13, 24), 1)
        c_muff = _outline_surface(c_muff, (34, 34, 42))

        c_rest = pygame.Surface((34, 36), pygame.SRCALPHA)
        pygame.draw.ellipse(c_rest, (0, 0, 0, 80), (6, 29, 18, 5))
        pygame.draw.rect(c_rest, (196, 162, 136), (10, 6, 6, 6))
        pygame.draw.rect(c_rest, (62, 46, 38), (9, 4, 8, 3))
        pygame.draw.rect(c_rest, (96, 76, 64), (10, 13, 6, 13))
        pygame.draw.rect(c_rest, (42, 38, 46), (10, 26, 2, 7))
        pygame.draw.rect(c_rest, (42, 38, 46), (14, 26, 2, 7))
        pygame.draw.line(c_rest, (112, 82, 54), (3, 15), (26, 14), 2)
        pygame.draw.polygon(c_rest, (132, 92, 56), [(19, 20), (30, 20), (28, 27), (21, 27)])
        c_rest = _outline_surface(c_rest, (14, 12, 18))
        self.npcs["carrier"] = {"muffled": c_muff, "restored": c_rest}
        self.portraits["carrier"] = self.portraits["villager"]

    # ------------------------------------------------------------------
    # 5. 10 PURE MANIFESTATIONS OF THE STATIC (Combat Enemies — NOT Scourer textures!)
    # ------------------------------------------------------------------
    def _build_enemies(self):
        def fill_static_poly(surf, pts, seed):
            rng = random.Random(seed)
            min_x = max(0, min(p[0] for p in pts))
            max_x = min(surf.get_width() - 1, max(p[0] for p in pts))
            min_y = max(0, min(p[1] for p in pts))
            max_y = min(surf.get_height() - 1, max(p[1] for p in pts))
            mask = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
            pygame.draw.polygon(mask, (255, 255, 255, 255), pts)
            for y in range(min_y, max_y + 1, 2):
                for x in range(min_x, max_x + 1, 2):
                    if mask.get_at((x, y)).a > 0:
                        v = rng.choice([8, 28, 72, 168, 232, 252])
                        pygame.draw.rect(surf, (v, v, min(255, v + 4), 255), (x, y, 2, 2))
            pygame.draw.polygon(surf, (238, 238, 246), pts, 1)

        def make_static_entity(kind: str, frame: int) -> pygame.Surface:
            s = pygame.Surface((34, 38), pygame.SRCALPHA)
            seed = (hash(kind) & 0xFFFF) + frame * 97
            rng = random.Random(seed)
            jit = (-1, 1, 0)[frame % 3]
            pygame.draw.ellipse(s, (0, 0, 0, 85), (9, 32, 16, 4))

            if kind == "hollow_scourer":
                # Static Tear: hovering vertical jagged rift of live TV snow with a horizontal black slit
                pts = [(17 + jit, 4), (24, 15), (21 - jit, 29), (17, 34), (13 + jit, 29), (10, 15)]
                fill_static_poly(s, pts, seed)
                pygame.draw.rect(s, (6, 6, 8), (12, 16, 10, 3))
                pygame.draw.rect(s, (255, 255, 255), (16 + jit, 17, 2, 1))

            elif kind == "lamppost_stalker":
                # Signal Spire: tall oscillating monochrome broadcast obelisk with detached glitch rings
                fill_static_poly(s, [(17, 2), (21, 11), (19, 33), (15, 33), (13, 11)], seed)
                pygame.draw.ellipse(s, (236, 236, 245), (7 + jit, 10, 20, 5), 1)
                pygame.draw.ellipse(s, (186, 186, 198), (9 - jit, 20, 16, 5), 1)
                pygame.draw.circle(s, (8, 8, 12), (17, 13), 3)
                pygame.draw.circle(s, (255, 255, 255), (17, 13), 1)

            elif kind == "lantern_carrier":
                # Noise Cluster: 3 orbiting fractured glitch blocks snapping around a void core
                ang = frame * 1.05
                for k in range(3):
                    a = ang + k * (math.tau / 3)
                    bx = int(17 + math.cos(a) * 8)
                    by = int(18 + math.sin(a) * 7)
                    pts = [(bx - 4, by - 4), (bx + 4, by - 4), (bx + 4, by + 4), (bx - 4, by + 4)]
                    fill_static_poly(s, pts, seed + k * 13)
                pygame.draw.circle(s, (6, 6, 10), (17, 18), 5)
                pygame.draw.circle(s, (245, 245, 252), (17, 18), 5, 1)

            elif kind == "static_crawler":
                # Waveform Rift: low jagged audio-static spike tearing across the ground
                pts = [(4, 24), (9, 15 + jit), (13, 25), (17, 12 - jit), (21, 25), (25, 16 + jit), (30, 24), (24, 30), (10, 30)]
                fill_static_poly(s, pts, seed)
                pygame.draw.line(s, (255, 255, 255), (5, 23), (29, 23), 1)

            elif kind == "frost_phantom":
                # Frost Fracture: tall hovering crystalline diamond of raw white noise
                pts = [(17, 3), (26, 17 + jit), (17, 33), (8, 17 - jit)]
                fill_static_poly(s, pts, seed)
                pygame.draw.polygon(s, (6, 6, 10), [(17, 10), (21, 17), (17, 24), (13, 17)])
                pygame.draw.rect(s, (255, 255, 255), (16, 15, 2, 4))

            elif kind == "wind_wraith":
                # Scanline Gale: sliced horizontal bars of TV noise drifting apart & snapping back
                for i in range(6):
                    ry = 7 + i * 4
                    rw = 18 - abs(i - 2) * 3
                    rx = 17 - rw // 2 + (jit * 3 if i % 2 == 0 else -jit * 3)
                    fill_static_poly(s, [(rx, ry), (rx + rw, ry), (rx + rw, ry + 3), (rx, ry + 3)], seed + i * 7)

            elif kind == "dune_lurker":
                # Mirage Monolith: floating split static obelisk parted by a blinding white crack
                fill_static_poly(s, [(8, 8), (15, 6), (15, 31), (9, 29)], seed)
                fill_static_poly(s, [(19, 6), (26, 8), (25, 29), (19, 31)], seed + 5)
                pygame.draw.line(s, (255, 255, 255), (17, 5), (17, 32), 2 if frame == 1 else 1)

            elif kind == "mirage_mimic":
                # Dead Reticle: hovering CRT target ring packed with flickering noise & unblinking iris
                pygame.draw.circle(s, (230, 230, 240), (17, 17), 11, 1)
                fill_static_poly(s, [(17, 8), (25, 17), (17, 26), (9, 17)], seed)
                pygame.draw.circle(s, (6, 6, 10), (17, 17), 5)
                pygame.draw.circle(s, (255, 255, 255), (17 + jit, 17), 2)
                pygame.draw.line(s, (220, 220, 230), (3, 17), (31, 17), 1)

            elif kind == "echo_hound":
                # Sawtooth Static: low darting triad of tearing monochrome shards
                pts = [(5, 24), (13, 13), (18, 19), (26, 12), (29, 22), (21, 29), (10, 28)]
                fill_static_poly(s, pts, seed)
                pygame.draw.rect(s, (6, 6, 8), (21, 16, 4, 4))
                pygame.draw.rect(s, (255, 255, 255), (23, 17, 2, 2))

            else:  # static_sentinel -> Static Warden (towering miniature echo of THE STATIC!)
                pts = [(17, 2), (28, 11), (26, 28), (17, 35), (8, 28), (6, 11)]
                fill_static_poly(s, pts, seed)
                pygame.draw.ellipse(s, (6, 6, 10), (10, 10, 14, 16))
                pygame.draw.ellipse(s, (245, 245, 252), (10, 10, 14, 16), 1)
                pygame.draw.circle(s, (255, 255, 255), (14, 17), 2)
                pygame.draw.circle(s, (255, 255, 255), (20, 17), 2)

            # Random crisp stray static pixels flickering around every manifestation!
            for _ in range(4):
                sx = rng.randint(3, 30)
                sy = rng.randint(3, 32)
                s.fill((245, 245, 252, 220), (sx, sy, 2, 1))
            return _outline_surface(s, (10, 10, 16))

        kinds = [
            "hollow_scourer", "lamppost_stalker", "lantern_carrier", "static_crawler",
            "frost_phantom", "wind_wraith", "dune_lurker", "mirage_mimic",
            "echo_hound", "static_sentinel",
        ]
        for k in kinds:
            self.enemies[k] = [make_static_entity(k, 0), make_static_entity(k, 1), make_static_entity(k, 2)]

    # ------------------------------------------------------------------
    # 6. FIVE TOWERING 3-FRAME ANIMATED BOSS SPRITES (High-Craft Pixel Art!)
    # ------------------------------------------------------------------
    def _build_bosses(self):
        def static_fill_poly(surf, pts, seed=1, dark_bias=0.0, border_col=(206, 206, 220), border_w=1, tint=(0, 0, 4)):
            """Fast crisp pixel-shaded static polygon with subtle vertical shading + live CRT grain."""
            w, h = surf.get_size()
            mask_s = pygame.Surface((w, h), pygame.SRCALPHA)
            pygame.draw.polygon(mask_s, (255, 255, 255, 255), pts)
            alpha_arr = pygame.surfarray.array_alpha(mask_s)
            ys, xs = np.where(alpha_arr.T > 0)
            if len(xs) == 0:
                return
            min_y = int(ys.min())
            max_y = max(min_y + 1, int(ys.max()))
            rng = np.random.default_rng(seed)
            # Coarse 2x2 static blocks mixed with fine vertical shading
            grid_w = (w + 1) // 2
            grid_h = (h + 1) // 2
            raw_noise = rng.choice(np.array([10, 26, 54, 96, 152, 212, 246], dtype=np.int16), size=(grid_h, grid_w))
            # Subtle horizontal CRT tear bands inside the static
            for _ in range(3):
                by = int(rng.integers(0, grid_h))
                raw_noise[by, :] = np.clip(raw_noise[by, :] + int(rng.choice([-45, 45])), 8, 250)
            vals = raw_noise[ys // 2, xs // 2].astype(np.float32)
            # Architectural top-lit shading gradient
            shade = 1.12 - 0.42 * ((ys - min_y) / float(max_y - min_y)) - dark_bias
            vals = np.clip(vals * shade, 6, 252).astype(np.uint8)
            rgb = pygame.surfarray.pixels3d(surf)
            alp = pygame.surfarray.pixels_alpha(surf)
            rgb[xs, ys, 0] = np.clip(vals.astype(np.int16) + tint[0], 0, 255).astype(np.uint8)
            rgb[xs, ys, 1] = np.clip(vals.astype(np.int16) + tint[1], 0, 255).astype(np.uint8)
            rgb[xs, ys, 2] = np.clip(vals.astype(np.int16) + tint[2], 0, 255).astype(np.uint8)
            alp[xs, ys] = 255
            del rgb, alp
            if border_w > 0:
                pygame.draw.polygon(surf, border_col, pts, border_w)

        def draw_crisp_iron_poly(surf, pts, fill=(32, 32, 40), hi=(118, 118, 134), lo=(14, 14, 18)):
            pygame.draw.polygon(surf, fill, pts)
            pygame.draw.polygon(surf, lo, pts, 2)
            if len(pts) >= 2:
                pygame.draw.line(surf, hi, pts[0], pts[1], 1)

        # --------------------------------------------------------------
        # BOSS 1: THE HOLLOW HEARTH (Inanimate Village Belfry Clock-Furnace + Hanging Streetlamps — NO face/eyes!)
        # --------------------------------------------------------------
        b1_frames = []
        for f in range(3):
            s = pygame.Surface((180, 108), pygame.SRCALPHA)
            cx = 90
            sway = (-2, 0, 2)[f]
            # Cracked brick-and-static belfry tower hull with twin stone chimney stacks
            for side in (-1, 1):
                pygame.draw.rect(s, (26, 26, 32), (cx + side * 28 - 6, 12, 12, 22))
                pygame.draw.rect(s, (108, 108, 122), (cx + side * 28 - 7, 10, 14, 4))
                pygame.draw.rect(s, (14, 14, 18), (cx + side * 28 - 6, 12, 12, 22), 1)
            static_fill_poly(
                s,
                [(cx, 4), (cx + 24, 22), (cx + 46, 28), (cx + 50, 96), (cx + 34, 102),
                 (cx - 34, 102), (cx - 50, 96), (cx - 46, 28), (cx - 24, 22)],
                seed=110 + f * 17, dark_bias=0.20, border_col=(182, 182, 196), border_w=1,
            )
            # Pitched slate belfry roof cap + dark bell-arch niche holding a still cracked bronze bell
            draw_crisp_iron_poly(s, [(cx, 2), (cx + 22, 22), (cx - 22, 22)], (24, 24, 30), (146, 146, 160))
            pygame.draw.rect(s, (8, 8, 12), (cx - 9, 12, 18, 11))
            pygame.draw.polygon(s, (132, 118, 86), [(cx - 5, 22), (cx - 3, 14), (cx + 3, 14), (cx + 5, 22)])
            pygame.draw.line(s, (18, 18, 22), (cx, 15), (cx + 2, 21), 1)  # Bell crack

            for side in (-1, 1):
                # Wrought-iron streetlamp brackets bolted to the brickwork
                br_pts = [
                    (cx + side * 42, 30), (cx + side * 68, 28),
                    (cx + side * 70, 33), (cx + side * 44, 39),
                ]
                draw_crisp_iron_poly(s, br_pts, (26, 26, 34), (128, 128, 144))
                pygame.draw.rect(s, (22, 22, 28), (cx + side * 34 - (4 if side < 0 else 0), 34, 8, 62))
                pygame.draw.line(s, (92, 92, 106), (cx + side * 34, 34), (cx + side * 34, 96), 1)
                # Hanging streetlamp swaying lifelessly on chain links
                anchor_x = cx + side * 66
                anchor_y = 33
                lamp_x = anchor_x + sway * side
                lamp_y = 58
                for ci in range(4):
                    t_c = ci / 3.0
                    lx_c = int(anchor_x + (lamp_x - anchor_x) * t_c)
                    ly_c = int(anchor_y + (lamp_y - anchor_y) * t_c)
                    pygame.draw.ellipse(s, (144, 144, 158), (lx_c - 2, ly_c - 3, 5, 6), 1)
                pygame.draw.polygon(s, (20, 20, 26), [(lamp_x - 8, lamp_y + 4), (lamp_x, lamp_y - 3), (lamp_x + 8, lamp_y + 4)])
                pygame.draw.rect(s, (18, 18, 24), (lamp_x - 7, lamp_y + 4, 14, 18))
                glow_c = (232, 226, 206) if f != 1 else (168, 166, 178)
                pygame.draw.rect(s, glow_c, (lamp_x - 4, lamp_y + 7, 8, 11))
                pygame.draw.line(s, (36, 36, 44), (lamp_x, lamp_y + 5), (lamp_x, lamp_y + 21), 1)
                pygame.draw.rect(s, (162, 162, 178), (lamp_x - 7, lamp_y + 4, 14, 18), 1)
                pygame.draw.polygon(s, (24, 24, 32), [(lamp_x - 5, lamp_y + 22), (lamp_x + 5, lamp_y + 22), (lamp_x, lamp_y + 27)])

            # Pure mechanical Roman-numeral clockface (NO eyes, NO crying face!)
            pygame.draw.circle(s, (18, 18, 24), (cx, 48), 23)
            pygame.draw.circle(s, (10, 10, 14), (cx, 48), 19)
            pygame.draw.circle(s, (214, 214, 226), (cx, 48), 22, 2)
            pygame.draw.circle(s, (104, 104, 118), (cx, 48), 18, 1)
            for ti in range(12):
                a = ti * (math.tau / 12)
                r0 = 13 if ti % 3 == 0 else 15
                pygame.draw.line(
                    s, (186, 186, 200),
                    (int(cx + math.cos(a) * r0), int(48 + math.sin(a) * r0)),
                    (int(cx + math.cos(a) * 18), int(48 + math.sin(a) * 18)), 1,
                )
            # Cracked glass across clock dial + stiff jerky iron clock hands
            pygame.draw.lines(s, (82, 82, 96), False, [(cx - 17, 37), (cx - 5, 45), (cx + 7, 42), (cx + 16, 56)], 1)
            pygame.draw.line(s, (74, 74, 88), (cx - 5, 45), (cx - 10, 61), 1)
            h_ang = -math.pi * 0.5 + (0.0, 0.12, -0.05)[f]
            m_ang = 0.65 + (0.0, -0.15, 0.08)[f]
            pygame.draw.line(s, (242, 242, 250), (cx, 48), (int(cx + math.cos(h_ang) * 14), int(48 + math.sin(h_ang) * 14)), 2)
            pygame.draw.line(s, (206, 206, 220), (cx, 48), (int(cx + math.cos(m_ang) * 11), int(48 + math.sin(m_ang) * 11)), 2)
            pygame.draw.circle(s, (240, 240, 248), (cx, 48), 2)

            # Lower cast-iron hearth furnace grate (dead coal ash + faint cold ember)
            hearth_r = pygame.Rect(cx - 22, 74, 44, 22)
            pygame.draw.rect(s, (8, 8, 12), hearth_r)
            ember_c = (112, 26, 28) if f != 2 else (72, 16, 20)
            pygame.draw.ellipse(s, ember_c, (cx - 12, 87, 24, 7))
            for gx in range(cx - 18, cx + 20, 6):
                pygame.draw.line(s, (124, 124, 138), (gx, 74), (gx, 96), 2)
            pygame.draw.rect(s, (186, 186, 200), hearth_r, 2)
            b1_frames.append(_outline_surface(s, (10, 10, 14)))
        self.bosses["village"] = b1_frames

        # --------------------------------------------------------------
        # SECRET BOSS: BROKEN HEARTH (Count Down–inspired constantly moving mechanical parts!)
        # --------------------------------------------------------------
        bh_hull_frames = []
        for f in range(3):
            s = pygame.Surface((144, 104), pygame.SRCALPHA)
            cx = 72
            # Shattered, fractured iron-and-brick clocktower hull with roaring crimson-static furnace core
            for side in (-1, 1):
                # Exhaust smokestacks rattling on top
                pygame.draw.rect(s, (28, 24, 30), (cx + side * 26 - 6, 8 + (f % 2), 12, 22))
                pygame.draw.rect(s, (132, 92, 62), (cx + side * 26 - 8, 6 + (f % 2), 16, 4))
            static_fill_poly(
                s,
                [(cx, 4), (cx + 22, 20), (cx + 46, 26), (cx + 50, 82), (cx + 34, 92),
                 (cx - 34, 92), (cx - 50, 82), (cx - 46, 26), (cx - 22, 20)],
                seed=777 + f * 29, dark_bias=0.12, border_col=(216, 178, 132), border_w=2, tint=(18, -2, -2),
            )
            # Jagged mechanical cracks across the masonry showing glowing crimson-orange furnace heat
            pygame.draw.lines(s, (226, 46, 50), False, [(cx - 38, 34), (cx - 24, 44), (cx - 30, 64)], 2)
            pygame.draw.lines(s, (226, 46, 50), False, [(cx + 38, 34), (cx + 26, 48), (cx + 34, 68)], 2)
            # Cracked brass & iron belfry spire cap
            draw_crisp_iron_poly(s, [(cx, 2), (cx + 20, 22), (cx - 20, 22)], (34, 24, 28), (196, 152, 96))
            # Oversized cracked clockface dial (hands rendered live every frame in battle.py!)
            pygame.draw.circle(s, (28, 20, 22), (cx, 48), 25)
            pygame.draw.circle(s, (8, 6, 10), (cx, 48), 21)
            pygame.draw.circle(s, (232, 188, 112), (cx, 48), 24, 2)
            pygame.draw.circle(s, (176, 42, 46), (cx, 48), 19, 1)
            for ti in range(12):
                a = ti * (math.tau / 12)
                r0 = 14 if ti % 3 == 0 else 16
                pygame.draw.line(
                    s, (242, 222, 186),
                    (int(cx + math.cos(a) * r0), int(48 + math.sin(a) * r0)),
                    (int(cx + math.cos(a) * 19), int(48 + math.sin(a) * 19)), 1,
                )
            # Open blazing furnace recess behind the chattering grate jaw!
            pygame.draw.rect(s, (196, 36, 38), (cx - 22, 74, 44, 16))
            pygame.draw.rect(s, (248, 156, 68), (cx - 14, 78, 28, 10))
            bh_hull_frames.append(_outline_surface(s, (10, 8, 12)))

        # Rotating toothed brass/iron cogwheel part (28x28)
        gear_s = pygame.Surface((28, 28), pygame.SRCALPHA)
        for ti in range(8):
            a = ti * (math.tau / 8)
            gx = int(14 + math.cos(a) * 11)
            gy = int(14 + math.sin(a) * 11)
            pygame.draw.rect(gear_s, (186, 146, 82), (gx - 2, gy - 2, 5, 5))
        pygame.draw.circle(gear_s, (148, 112, 64), (14, 14), 9)
        pygame.draw.circle(gear_s, (226, 192, 128), (14, 14), 9, 2)
        pygame.draw.circle(gear_s, (18, 16, 22), (14, 14), 4)
        gear_s = _outline_surface(gear_s, (10, 10, 14))

        # Swinging Ding-A-Ling brass/iron belfry bell part (26x28)
        bell_s = pygame.Surface((26, 28), pygame.SRCALPHA)
        pygame.draw.circle(bell_s, (168, 134, 74), (13, 5), 3)
        pygame.draw.polygon(bell_s, (176, 138, 76), [(8, 8), (18, 8), (22, 21), (4, 21)])
        pygame.draw.polygon(bell_s, (232, 202, 138), [(9, 9), (13, 9), (10, 20), (6, 20)])
        pygame.draw.rect(bell_s, (218, 182, 112), (3, 20, 20, 3))
        pygame.draw.circle(bell_s, (226, 52, 56), (13, 24), 3)  # Red-hot iron clapper
        pygame.draw.line(bell_s, (28, 18, 20), (15, 10), (18, 19), 1)  # Bell fracture crack
        bell_s = _outline_surface(bell_s, (10, 10, 14))

        # Chattering cast-iron hearth grate jaw part (48x18)
        jaw_s = pygame.Surface((48, 18), pygame.SRCALPHA)
        pygame.draw.rect(jaw_s, (24, 22, 28), (2, 2, 44, 14))
        for gx in range(6, 44, 6):
            pygame.draw.rect(jaw_s, (162, 158, 168), (gx, 2, 2, 14))
        pygame.draw.rect(jaw_s, (218, 182, 128), (2, 2, 44, 14), 2)
        jaw_s = _outline_surface(jaw_s, (10, 10, 14))

        self.bosses["broken_hearth"] = bh_hull_frames
        self.broken_hearth_parts = {
            "hull": bh_hull_frames,
            "gear": gear_s,
            "bell": bell_s,
            "jaw": jaw_s,
        }

        # --------------------------------------------------------------
        # BOSS 2: THE SUNKEN CHORUS (Inanimate Abandoned Iron Mine-Lift Cage + 6 Bolted Floodlamps — NO face/eyes!)
        # --------------------------------------------------------------
        b2_frames = []
        for f in range(3):
            s = pygame.Surface((188, 110), pygame.SRCALPHA)
            cx = 94
            chain_sh = (-2, 0, 2)[f]
            # Jagged mineral & static crystal clusters burst straight through the steel cage roof
            crystals = [
                [(cx - 50, 34), (cx - 56, 12), (cx - 32, 26)],
                [(cx - 32, 28), (cx - 28, 5), (cx - 12, 24)],
                [(cx - 12, 24), (cx + 2, 3), (cx + 16, 24)],
                [(cx + 16, 24), (cx + 34, 7), (cx + 38, 28)],
                [(cx + 36, 26), (cx + 58, 14), (cx + 50, 34)],
            ]
            for idx_c, cpts in enumerate(crystals):
                static_fill_poly(s, cpts, seed=210 + f * 11 + idx_c, dark_bias=0.08, border_col=(196, 188, 224), border_w=1, tint=(8, 0, 18))
                pygame.draw.line(s, (238, 234, 252), cpts[1], ((cpts[0][0] + cpts[2][0]) // 2, cpts[0][1]), 1)

            # Rectangular riveted steel elevator cage + cross-bracing (inanimate industrial relic!)
            static_fill_poly(
                s,
                [(cx - 54, 28), (cx + 54, 28), (cx + 58, 96), (cx - 58, 96)],
                seed=240 + f * 19, dark_bias=0.25, border_col=(176, 176, 190), border_w=2,
            )
            # Heavy top hoist beam & bottom steel platform deck
            pygame.draw.rect(s, (28, 28, 36), (cx - 62, 25, 124, 8))
            pygame.draw.rect(s, (152, 152, 168), (cx - 62, 25, 124, 8), 1)
            pygame.draw.rect(s, (24, 24, 30), (cx - 60, 91, 120, 7))
            pygame.draw.rect(s, (144, 144, 160), (cx - 60, 91, 120, 7), 1)
            for rx in range(cx - 54, cx + 56, 18):
                pygame.draw.rect(s, (206, 206, 220), (rx, 28, 2, 2))
                pygame.draw.rect(s, (186, 186, 200), (rx, 94, 2, 2))

            # Recessed dark iron lift cage interior + vertical steel grating bars
            cage_r = pygame.Rect(cx - 42, 35, 84, 54)
            pygame.draw.rect(s, (6, 6, 10), cage_r)
            for gx in range(cx - 32, cx + 36, 12):
                pygame.draw.line(s, (48, 48, 58), (gx, 35), (gx, 89), 2)
            pygame.draw.line(s, (78, 78, 92), (cx - 42, 62), (cx + 42, 62), 2)  # Horizontal crossbeam
            pygame.draw.rect(s, (164, 164, 178), cage_r, 2)

            # SIX industrial bolted brass floodlamps (pure glass domes & faint cones — NO pupils/eyes!)
            lamps = [
                (cx - 28, 46), (cx - 2, 43), (cx + 26, 48),
                (cx - 22, 72), (cx + 4, 70), (cx + 28, 74),
            ]
            for li, (lx, ly) in enumerate(lamps):
                lit = (li + f) % 3 != 0
                if lit:
                    r_cone = pygame.Surface((26, 24), pygame.SRCALPHA)
                    pygame.draw.polygon(r_cone, (220, 226, 246, 30), [(13, 3), (2, 22), (24, 22)])
                    s.blit(r_cone, (lx - 13, ly))
                pygame.draw.rect(s, (64, 62, 72), (lx - 6, ly - 5, 12, 10))
                pygame.draw.rect(s, (132, 126, 114), (lx - 6, ly - 5, 12, 10), 1)
                lens_c = (244, 246, 255) if lit else (66, 68, 78)
                pygame.draw.rect(s, lens_c, (lx - 4, ly - 3, 8, 6))
                pygame.draw.line(s, (148, 152, 166), (lx - 4, ly), (lx + 3, ly), 1)  # Lamp wire guard

            # Heavy hoist chains & coupling hooks hanging from the outer winch arms
            for side in (-1, 1):
                base_x = cx + side * 66
                for ci in range(7):
                    cy_l = 32 + ci * 9
                    ox = int(math.sin(ci * 0.55 + f * 1.1) * 2) + chain_sh * side
                    pygame.draw.ellipse(s, (24, 24, 30), (base_x + ox - 5, cy_l, 10, 8))
                    pygame.draw.ellipse(s, (172, 172, 186), (base_x + ox - 5, cy_l, 10, 8), 2)
                hx = base_x + chain_sh * side
                pygame.draw.lines(s, (204, 204, 218), False, [(hx, 96), (hx + side * 5, 101), (hx + side * 2, 105)], 2)

            b2_frames.append(_outline_surface(s, (10, 10, 14)))
        self.bosses["mines"] = b2_frames

        # --------------------------------------------------------------
        # BOSS 3: THE SHIVERING PEAK (Inanimate Frozen Summit Weather-Vane & Memorial Obelisk — NO wings/eye!)
        # --------------------------------------------------------------
        b3_frames = []
        for f in range(3):
            s = pygame.Surface((196, 112), pygame.SRCALPHA)
            cx = 98
            rattle = (-2, 0, 2)[f]
            # Three tiers of crooked frozen metal weather-vane / anemometer crossbars & ice-sheets!
            for side in (-1, 1):
                # Upper metal vane spar + jagged rime-ice sail
                v1 = [(cx + side * 12, 30), (cx + side * 86, 22 + rattle), (cx + side * 78, 36 + rattle), (cx + side * 14, 42)]
                static_fill_poly(s, v1, seed=310 + f * 13 + (side + 2), dark_bias=0.06, border_col=(214, 226, 242), border_w=1, tint=(0, 4, 14))
                pygame.draw.line(s, (168, 176, 192), (cx + side * 12, 34), (cx + side * 88, 25 + rattle), 2)
                # Mid frozen wind-chime spar
                v2 = [(cx + side * 12, 50), (cx + side * 68, 48 - rattle), (cx + side * 62, 60 - rattle), (cx + side * 14, 60)]
                static_fill_poly(s, v2, seed=320 + f * 13 + (side + 2), dark_bias=0.14, border_col=(186, 198, 218), border_w=1, tint=(0, 2, 10))
                pygame.draw.line(s, (148, 156, 174), (cx + side * 12, 54), (cx + side * 70, 52 - rattle), 2)
                # Lower metal strut
                pygame.draw.line(s, (132, 140, 156), (cx + side * 12, 74), (cx + side * 46, 72 + rattle), 2)
                pygame.draw.polygon(s, (206, 220, 238), [(cx + side * 46, 66 + rattle), (cx + side * 52, 72 + rattle), (cx + side * 46, 78 + rattle)])
                # Frozen dark-red cloth trail-markers knotted to the outer vane spikes!
                rx0, ry0 = cx + side * 76, 30 + rattle
                rib_pts = [
                    (rx0, ry0),
                    (rx0 + side * 8, ry0 + 13 + (f - 1) * 3),
                    (rx0 + side * 3, ry0 + 27 - (f - 1) * 3),
                    (rx0 + side * 11, ry0 + 42 + (f - 1) * 3),
                ]
                pygame.draw.lines(s, (158, 22, 30), False, rib_pts, 3)
                pygame.draw.lines(s, (212, 40, 50), False, rib_pts, 1)

            # Tall fractured stone memorial obelisk bound by iron snow-bands
            body_pts = [(cx, 4), (cx + 15, 22), (cx + 18, 96), (cx + 24, 106), (cx - 24, 106), (cx - 18, 96), (cx - 15, 22)]
            static_fill_poly(s, body_pts, seed=350 + f * 23, dark_bias=0.12, border_col=(224, 234, 248), border_w=2, tint=(0, 6, 16))
            for by in (24, 70, 92):
                pygame.draw.rect(s, (36, 40, 50), (cx - 17, by, 34, 4))
                pygame.draw.line(s, (176, 188, 208), (cx - 17, by), (cx + 17, by), 1)
            # Inanimate embedded octagonal brass compass & fractured ice-prism dial (NO eye!)
            pygame.draw.polygon(s, (18, 20, 28), [(cx - 10, 36), (cx + 10, 36), (cx + 14, 48), (cx + 10, 60), (cx - 10, 60), (cx - 14, 48)])
            pygame.draw.polygon(s, (226, 238, 252), [(cx - 10, 36), (cx + 10, 36), (cx + 14, 48), (cx + 10, 60), (cx - 10, 60), (cx - 14, 48)], 2)
            # Spinning frozen compass needle
            na = -math.pi * 0.5 + (0.0, 0.35, -0.25)[f]
            pygame.draw.line(s, (242, 62, 68), (cx, 48), (int(cx + math.cos(na) * 10), int(48 + math.sin(na) * 10)), 2)
            pygame.draw.line(s, (218, 228, 244), (cx, 48), (int(cx - math.cos(na) * 10), int(48 - math.sin(na) * 10)), 2)
            pygame.draw.circle(s, (248, 250, 255), (cx, 48), 2)

            b3_frames.append(_outline_surface(s, (10, 12, 18)))
        self.bosses["mountains"] = b3_frames

        # --------------------------------------------------------------
        # BOSS 4: THE BLINDING MIRAGE (Inanimate Brass Observatory Armillary & Black Sundial Mirror — NO eyeball!)
        # --------------------------------------------------------------
        b4_frames = []
        for f in range(3):
            s = pygame.Surface((188, 114), pygame.SRCALPHA)
            cx, cy = 94, 57
            rot = f * 0.24

            # 4 Detached sandstone sundial marker tablets hovering at corners
            for qi, (ox, oy) in enumerate(((26, 26), (162, 26), (26, 88), (162, 88))):
                bob = (-2, 2, 0)[(f + qi) % 3]
                opts = [(ox - 7, oy - 13 + bob), (ox + 7, oy - 13 + bob), (ox + 5, oy + 13 + bob), (ox - 5, oy + 13 + bob)]
                static_fill_poly(s, opts, seed=410 + f * 7 + qi, dark_bias=0.18, border_col=(214, 206, 188), border_w=1)
                pygame.draw.line(s, (240, 232, 212), (ox - 3, oy - 4 + bob), (ox + 3, oy - 4 + bob), 1)
                pygame.draw.line(s, (240, 232, 212), (ox - 3, oy + 3 + bob), (ox + 3, oy + 3 + bob), 1)

            # Metallic sundial gnomon spikes around outer meridian ring
            for ai in range(12):
                a = ai * (math.tau / 12) + rot * 0.4
                r_in = 32
                r_out = 51 if ai % 2 == 0 else 42
                p_tip = (int(cx + math.cos(a) * r_out), int(cy + math.sin(a) * r_out))
                p_l = (int(cx + math.cos(a - 0.08) * r_in), int(cy + math.sin(a - 0.08) * r_in))
                p_r = (int(cx + math.cos(a + 0.08) * r_in), int(cy + math.sin(a + 0.08) * r_in))
                pygame.draw.polygon(s, (218, 212, 196) if ai % 2 == 0 else (152, 148, 146), [p_l, p_tip, p_r])

            # Concentric engraved brass/stone armillary rings + orbiting degree pins
            pygame.draw.ellipse(s, (186, 178, 162), (cx - 56, cy - 20, 112, 40), 2)
            pygame.draw.ellipse(s, (132, 128, 136), (cx - 42, cy - 42, 84, 84), 2)
            pygame.draw.circle(s, (222, 218, 208), (cx, cy), 34, 2)
            for bi in range(4):
                ba = rot + bi * (math.pi * 0.5)
                bx_n = int(cx + math.cos(ba) * 56)
                by_n = int(cy + math.sin(ba) * 20)
                pygame.draw.rect(s, (246, 242, 230), (bx_n - 3, by_n - 3, 6, 6))
                pygame.draw.rect(s, (18, 18, 22), (bx_n - 1, by_n - 1, 2, 2))

            # Static octagonal observatory casing + pure inanimate cracked black-glass mirror disk (NO eyeball!)
            static_fill_poly(
                s,
                [(cx - 14, cy - 30), (cx + 14, cy - 30), (cx + 30, cy - 14), (cx + 30, cy + 14),
                 (cx + 14, cy + 30), (cx - 14, cy + 30), (cx - 30, cy + 14), (cx - 30, cy - 14)],
                seed=450 + f * 19, dark_bias=0.08, border_col=(238, 234, 224), border_w=2,
            )
            pygame.draw.circle(s, (6, 6, 9), (cx, cy), 22)
            pygame.draw.circle(s, (246, 244, 238), (cx, cy), 22, 2)
            # Cracked obsidian telescope mirror sheen + brass crosshair reticle (strictly optical instrument!)
            pygame.draw.line(s, (248, 248, 255), (cx - 13, cy - 12), (cx + 11, cy + 12), 2)
            pygame.draw.line(s, (156, 152, 146), (cx - 10, cy - 15), (cx + 14, cy + 9), 1)
            pygame.draw.line(s, (92, 88, 96), (cx - 20, cy), (cx + 20, cy), 1)
            pygame.draw.line(s, (92, 88, 96), (cx, cy - 20), (cx, cy + 20), 1)
            pygame.draw.circle(s, (206, 198, 178), (cx, cy), 11, 1)

            b4_frames.append(_outline_surface(s, (10, 10, 14)))
        self.bosses["desert"] = b4_frames

        # --------------------------------------------------------------
        # FINAL BOSS: THE STATIC (Inanimate Shattered Dead-Channel Broadcast Monolith / CRT Void — NO eyes/smile!)
        # --------------------------------------------------------------
        bf_frames = []
        for f in range(3):
            s = pygame.Surface((204, 114), pygame.SRCALPHA)
            cx, cy = 102, 57
            jit = (-2, 2, 0)[f]
            # Jagged warped broadcast fracture + bent aerial rods jutting out
            pygame.draw.line(s, (196, 196, 208), (cx - 22, 16), (cx - 46 + jit, 2), 2)
            pygame.draw.line(s, (196, 196, 208), (cx + 22, 16), (cx + 48 - jit, 2), 2)
            outer_rift = [
                (cx + jit, 6), (cx + 42, 12), (cx + 76, 10), (cx + 92, 36),
                (cx + 96 - jit, 58), (cx + 82, 88), (cx + 48, 104), (cx, 102),
                (cx - 48, 104), (cx - 82, 88), (cx - 96 + jit, 58), (cx - 92, 36),
                (cx - 76, 10), (cx - 42, 12),
            ]
            static_fill_poly(s, outer_rift, seed=990 + f * 31, dark_bias=0.02, border_col=(242, 242, 250), border_w=2, tint=(0, 0, 2))

            # Horizontal CRT sync-tear bars slicing across the static field
            for ty_g in (20 + f * 6, 56 - f * 4, 84 + f * 3):
                pygame.draw.rect(s, (8, 8, 12), (cx - 86, ty_g, 172, 2))
                pygame.draw.rect(s, (248, 248, 255), (cx - 74 + f * 8, ty_g + 2, 130, 1))

            # Sunken inanimate curved dark-glass dead CRT screen aperture (NO eyes, NO mouth!)
            crt_r = pygame.Rect(cx - 46, 20, 92, 72)
            pygame.draw.rect(s, (24, 24, 30), crt_r.inflate(8, 8), border_radius=8)
            pygame.draw.rect(s, (214, 214, 226), crt_r.inflate(8, 8), 2, border_radius=8)
            pygame.draw.rect(s, (4, 4, 6), crt_r, border_radius=6)
            pygame.draw.rect(s, (112, 112, 126), crt_r, 1, border_radius=6)

            # Dead-channel vertical monochrome calibration bars faintly ghosted at top of glass
            for ci, shade in enumerate((26, 48, 18, 64, 22, 42, 16)):
                pygame.draw.rect(s, (shade, shade, shade + 2), (crt_r.x + 4 + ci * 12, crt_r.y + 4, 12, 12))

            # Cold flatline / oscillating white static waveform needle across the dead screen!
            wave_pts = []
            for wx in range(crt_r.x + 5, crt_r.right - 5, 4):
                rel = (wx - cx) / 42.0
                if abs(rel) < 0.45:
                    amp = (1.0 - abs(rel) / 0.45) * 16.0
                    wy = cy + int(math.sin(wx * 0.42 + f * 2.1) * amp)
                else:
                    wy = cy + ((-1, 1, 0)[(wx + f) % 3])
                wave_pts.append((wx, wy))
            pygame.draw.lines(s, (246, 246, 254), False, wave_pts, 2)
            # Faint concentric signal interference rings inside screen glass
            pygame.draw.circle(s, (68, 68, 78), (cx, cy), 18 + f * 3, 1)
            pygame.draw.circle(s, (42, 42, 50), (cx, cy), 28 - f * 2, 1)

            # Detached glitch pixel fragments hovering off the outer rift
            rng_g = random.Random(77 + f * 19)
            for _ in range(10):
                gx = rng_g.randint(6, 194)
                gy = rng_g.randint(4, 108)
                s.fill((246, 246, 254), (gx, gy, rng_g.choice([2, 4]), 2))

            bf_frames.append(_outline_surface(s, (8, 8, 12)))
        self.bosses["final"] = bf_frames

    # ------------------------------------------------------------------
    # 7. PROPS (INCLUDING ATTACHED LAMPPOST-MAN & BLOODIED FALLEN HUSKS!)
    # ------------------------------------------------------------------
    def _build_props_and_items(self):
        # 7A. THE ICONIC ATTACHED LAMPPOST-MAN FIGURE (48x48 crisp pixel art!)
        # Pitch-black hunched hooded figure sitting on a cold grey stone slab beneath a drooping black streetlamp!
        lp_frames = []
        for f in range(2):
            s = pygame.Surface((48, 48), pygame.SRCALPHA)
            # Cold dark-grey stone slab bench
            pygame.draw.polygon(s, (56, 56, 62), [(4, 34), (31, 34), (33, 44), (3, 44)])
            pygame.draw.line(s, (82, 82, 90), (5, 34), (30, 34), 1)
            pygame.draw.line(s, (34, 34, 40), (4, 43), (32, 43), 1)

            # Slumped pitch-black hooded figure sitting on the slab (matching sketch silhouette!)
            # Pointed hooded head tilted slightly toward the dim lamp
            pygame.draw.polygon(s, (4, 4, 6), [(17, 13), (23, 18), (17, 24), (11, 18)])
            pygame.draw.polygon(s, (42, 42, 48), [(17, 15), (20, 18), (14, 18)])  # Dim top hood facet
            # Gaunt hunched torso & curved spindly arms hanging down
            pygame.draw.rect(s, (4, 4, 6), (15, 24, 4, 11))
            pygame.draw.lines(s, (4, 4, 6), False, [(15, 24), (10, 29), (11, 36)], 3)
            pygame.draw.lines(s, (4, 4, 6), False, [(19, 24), (24, 29), (23, 36)], 3)
            # Seated knees & legs resting over the slab edge
            pygame.draw.lines(s, (4, 4, 6), False, [(15, 35), (10, 36), (10, 42)], 3)
            pygame.draw.lines(s, (4, 4, 6), False, [(19, 35), (24, 36), (24, 42)], 3)

            # Drooping curved black streetlamp to the right (matching attached sketch!)
            pygame.draw.rect(s, (10, 10, 14), (35, 42, 10, 3))  # Lamp base
            pygame.draw.lines(s, (8, 8, 12), False, [
                (40, 42), (41, 24), (39, 14), (34, 10), (26, 10),
            ], 4)
            pygame.draw.ellipse(s, (10, 10, 14), (23, 8, 10, 6))  # Lamp hood
            # Very dim flickering bulb & sparse downward light rays
            bulb_col = (146, 142, 126) if f == 0 else (98, 96, 86)
            ray_col = (88, 86, 78, 175) if f == 0 else (56, 56, 52, 130)
            pygame.draw.rect(s, bulb_col, (26, 13, 4, 2))
            pygame.draw.line(s, ray_col, (25, 16), (22, 21), 1)
            pygame.draw.line(s, ray_col, (28, 16), (28, 23), 1)
            pygame.draw.line(s, ray_col, (31, 16), (34, 21), 1)
            lp_frames.append(_outline_surface(s, (26, 26, 32)))
        self.props["lamppost_bench"] = lp_frames

        # Chopped-up bleeding Lamppost-Man corpse (lamppost kept arching right over the dead body!)
        lp_dead = []
        for f in range(2):
            s = pygame.Surface((48, 48), pygame.SRCALPHA)
            # Cold dark-grey stone slab bench
            pygame.draw.polygon(s, (56, 56, 62), [(4, 34), (31, 34), (33, 44), (3, 44)])
            pygame.draw.line(s, (82, 82, 90), (5, 34), (30, 34), 1)
            pygame.draw.line(s, (34, 34, 40), (4, 43), (32, 43), 1)

            # Vivid crimson blood pool soaking the stone slab & dripping down the front edge!
            pygame.draw.ellipse(s, (124, 12, 18), (4, 32, 26, 11))
            pygame.draw.ellipse(s, (194, 20, 26), (6, 33, 21, 8))
            pygame.draw.ellipse(s, (226, 34, 38), (9, 34, 12, 4))
            # Blood drips running down the front face of the slab
            pygame.draw.rect(s, (168, 16, 22), (9, 41, 2, 5))
            pygame.draw.rect(s, (186, 20, 26), (17, 42, 2, 4))
            pygame.draw.rect(s, (148, 14, 20), (23, 41, 1, 4))

            # Chopped-up pitch-black body sprawled across the slab beneath the lamppost (matching dead.png!)
            # Severed left arm & head chunk in the blood pool
            pygame.draw.rect(s, (6, 6, 8), (6, 30, 5, 2))
            pygame.draw.line(s, (224, 224, 232), (10, 30), (11, 31), 1)
            pygame.draw.rect(s, (6, 6, 8), (6, 34, 5, 4))
            pygame.draw.rect(s, (6, 6, 8), (7, 39, 5, 2))
            # Sliced torso chunks separated by stark red seams
            pygame.draw.rect(s, (6, 6, 8), (12, 33, 5, 6))
            pygame.draw.line(s, (224, 28, 32), (17, 33), (17, 39), 1)
            pygame.draw.rect(s, (6, 6, 8), (18, 33, 4, 6))
            pygame.draw.line(s, (224, 28, 32), (22, 33), (22, 39), 1)
            pygame.draw.rect(s, (6, 6, 8), (23, 34, 4, 5))
            # Splayed sliced legs hanging off the right side of the slab
            pygame.draw.line(s, (6, 6, 8), (27, 35), (30, 33), 2)
            pygame.draw.line(s, (224, 224, 232), (31, 32), (31, 34), 1)
            pygame.draw.line(s, (6, 6, 8), (32, 33), (36, 34), 2)
            pygame.draw.line(s, (6, 6, 8), (27, 38), (30, 40), 2)
            pygame.draw.line(s, (224, 224, 232), (31, 40), (31, 42), 1)
            pygame.draw.line(s, (6, 6, 8), (32, 41), (35, 43), 2)

            # Drooping curved black streetlamp kept standing overhead!
            pygame.draw.rect(s, (10, 10, 14), (35, 42, 10, 3))
            pygame.draw.lines(s, (8, 8, 12), False, [
                (40, 42), (41, 24), (39, 14), (34, 10), (26, 10),
            ], 4)
            pygame.draw.ellipse(s, (10, 10, 14), (23, 8, 10, 6))
            bulb_col = (146, 142, 126) if f == 0 else (98, 96, 86)
            ray_col = (88, 86, 78, 165) if f == 0 else (56, 56, 52, 120)
            pygame.draw.rect(s, bulb_col, (26, 13, 4, 2))
            pygame.draw.line(s, ray_col, (25, 16), (22, 22), 1)
            pygame.draw.line(s, ray_col, (28, 16), (28, 24), 1)
            pygame.draw.line(s, ray_col, (31, 16), (34, 22), 1)
            lp_dead.append(_outline_surface(s, (26, 26, 32)))
        self.props["lamppost_dead"] = lp_dead
        self.props["lamppost_empty"] = lp_dead

        # 7B. FALLEN BLOODIED HUSK (Chopped-up bleeding red corpse matching dead.png!)
        fh = pygame.Surface((40, 24), pygame.SRCALPHA)
        # Deep & vivid layered crimson pool spreading left/underneath
        pygame.draw.ellipse(fh, (124, 12, 18), (1, 7, 26, 14))
        pygame.draw.ellipse(fh, (194, 20, 26), (3, 8, 22, 11))
        pygame.draw.ellipse(fh, (226, 34, 38), (5, 10, 14, 6))
        pygame.draw.ellipse(fh, (148, 14, 20), (14, 15, 12, 5))
        # Severed left arm & head chunks resting in the blood pool
        pygame.draw.rect(fh, (6, 6, 8), (5, 5, 6, 2))
        pygame.draw.line(fh, (226, 226, 232), (10, 5), (11, 6), 1)
        pygame.draw.rect(fh, (6, 6, 8), (4, 9, 6, 4))
        pygame.draw.rect(fh, (6, 6, 8), (4, 15, 4, 3))
        pygame.draw.line(fh, (226, 28, 34), (8, 15), (8, 18), 1)
        pygame.draw.rect(fh, (6, 6, 8), (9, 15, 4, 3))
        # Torso cleanly chopped into 3 separated pitch-black chunks with crimson seams!
        pygame.draw.polygon(fh, (6, 6, 8), [(11, 8), (16, 8), (15, 16), (11, 16)])
        pygame.draw.line(fh, (226, 28, 34), (16, 8), (16, 16), 1)
        pygame.draw.rect(fh, (6, 6, 8), (17, 9, 4, 7))
        pygame.draw.line(fh, (226, 28, 34), (21, 9), (22, 16), 1)
        pygame.draw.rect(fh, (6, 6, 8), (23, 10, 4, 6))
        # Splayed legs extending right with clean pale bone-cut gaps (like dead.png!)
        pygame.draw.line(fh, (6, 6, 8), (27, 11), (31, 9), 3)
        pygame.draw.line(fh, (228, 228, 234), (31, 8), (32, 10), 1)
        pygame.draw.line(fh, (6, 6, 8), (33, 8), (38, 9), 3)
        pygame.draw.line(fh, (6, 6, 8), (27, 15), (31, 17), 3)
        pygame.draw.line(fh, (228, 228, 234), (31, 16), (32, 19), 1)
        pygame.draw.line(fh, (6, 6, 8), (33, 18), (37, 20), 3)
        self.props["fallen_husk"] = _outline_surface(fh, (24, 16, 20))

        # 7C. Save Lantern (tall weathered dark iron street-lantern with dim warm/pale flame)
        lantern_frames = []
        for f in range(2):
            s = pygame.Surface((24, 34), pygame.SRCALPHA)
            pygame.draw.ellipse(s, (0, 0, 0, 90), (6, 29, 12, 4))
            pygame.draw.rect(s, (26, 26, 32), (10, 11, 4, 19))
            pygame.draw.rect(s, (42, 42, 50), (7, 28, 10, 3))
            pygame.draw.rect(s, (18, 18, 24), (7, 4, 10, 10))
            glow = (224, 196, 126) if f == 0 else (178, 148, 88)
            pygame.draw.rect(s, glow, (9, 6, 6, 6))
            pygame.draw.rect(s, (248, 242, 222), (11, 8, 2, 2))
            lantern_frames.append(_outline_surface(s, (38, 38, 46)))
        self.props["save_lantern"] = lantern_frames

        # 7D. Memory Echo (floating pale cobalt-gold shard)
        mem_frames = []
        for f in range(2):
            s = pygame.Surface((24, 24), pygame.SRCALPHA)
            r = 8 if f == 0 else 9
            pygame.draw.circle(s, (108, 142, 238, 72), (12, 12), r)
            pygame.draw.polygon(s, (162, 188, 252), [(12, 4), (17, 12), (12, 20), (7, 12)])
            pygame.draw.polygon(s, (242, 246, 255), [(12, 7), (15, 12), (12, 17), (9, 12)])
            mem_frames.append(s)
        self.props["memory_echo"] = mem_frames

        # 7E. Weathered Supply Crate / Chest
        c_closed = pygame.Surface((24, 24), pygame.SRCALPHA)
        pygame.draw.rect(c_closed, (78, 52, 38), (4, 8, 16, 12))
        pygame.draw.rect(c_closed, (104, 72, 52), (4, 8, 16, 5))
        pygame.draw.rect(c_closed, (194, 162, 82), (10, 11, 4, 4))
        c_open = pygame.Surface((24, 24), pygame.SRCALPHA)
        pygame.draw.rect(c_open, (64, 42, 30), (4, 11, 16, 9))
        pygame.draw.rect(c_open, (24, 16, 14), (5, 7, 14, 5))
        self.props["chest_closed"] = _outline_surface(c_closed)
        self.props["chest_open"] = _outline_surface(c_open)

        # 7F. Puzzle Switch / Chime / Brazier / Lens
        sw_off = pygame.Surface((24, 24), pygame.SRCALPHA)
        pygame.draw.rect(sw_off, (58, 58, 66), (6, 6, 12, 14))
        pygame.draw.circle(sw_off, (22, 22, 28), (12, 11), 3)
        sw_on = pygame.Surface((24, 24), pygame.SRCALPHA)
        pygame.draw.rect(sw_on, (84, 86, 112), (6, 6, 12, 14))
        pygame.draw.circle(sw_on, (132, 164, 248), (12, 11), 4)
        pygame.draw.circle(sw_on, (238, 244, 255), (12, 11), 2)
        self.props["switch_off"] = _outline_surface(sw_off)
        self.props["switch_on"] = _outline_surface(sw_on)

        # 7G. Static Boss Rift Altar
        al = pygame.Surface((40, 46), pygame.SRCALPHA)
        pygame.draw.ellipse(al, (6, 6, 10), (4, 5, 32, 36))
        pygame.draw.ellipse(al, (226, 226, 236), (4, 5, 32, 36), 2)
        pygame.draw.ellipse(al, (96, 96, 108), (10, 12, 20, 22), 2)
        pygame.draw.circle(al, (248, 248, 255), (20, 23), 4)
        self.props["boss_altar"] = al

        # 7H. Weathered Signpost
        sg = pygame.Surface((24, 24), pygame.SRCALPHA)
        pygame.draw.rect(sg, (76, 54, 40), (10, 12, 4, 10))
        pygame.draw.rect(sg, (108, 82, 60), (4, 5, 16, 9))
        pygame.draw.line(sg, (56, 38, 28), (6, 8), (18, 8))
        pygame.draw.line(sg, (56, 38, 28), (6, 11), (15, 11))
        self.props["sign"] = {"restored": _outline_surface(sg), "muffled": _desaturate_surface(_outline_surface(sg), 0.0)}

        # 7I. Hand-crafted 16x16 pixel-art item icons (distinct silhouettes, rich shading & highlights!)
        def build_icon(grid, palette, outline=(10, 10, 14)):
            ic = pygame.Surface((16, 16), pygame.SRCALPHA)
            for y, row in enumerate(grid):
                for x, ch in enumerate(row):
                    if ch in palette:
                        ic.set_at((x, y), palette[ch])
            return _outline_surface(ic, outline)

        # 1. Stale Hearthbread (rustic golden-brown scored loaf with warm crumb slits)
        self.items["sweetroll"] = build_icon(
            [
                "................",
                "................",
                "................",
                "....HHHHHHHH....",
                "...HMMCCHMMCH...",
                "..HMMCMHMMCMMH..",
                "..MMCMHMMCMMMB..",
                ".HMMMMMMMMMMMMB.",
                ".MMMMMMMMMMMMMB.",
                ".BMMMMMMMMMMMMD.",
                "..BBBBBBBBBBBB..",
                "...DDDDDDDDDD...",
                "................",
                "................",
                "................",
                "................",
            ],
            {
                "H": (232, 192, 134),
                "C": (244, 224, 178),
                "M": (192, 136, 76),
                "B": (146, 94, 48),
                "D": (98, 60, 32),
            },
        )

        # 2. Bitter Cider (dark cellar glass bottle with cork, glowing amber-red cider & label)
        self.items["warm_cider"] = build_icon(
            [
                "................",
                "......KKKK......",
                "......kKKk......",
                ".....gGGGg......",
                "......gGGg......",
                ".....gSGGGg.....",
                "....gSARRRGg....",
                "...gSAARRRRGg...",
                "...gSLPPPPPGg...",
                "...gSLpPPpPGg...",
                "...gSARRRRRGg...",
                "...gSRRRRRDGg...",
                "....gDDDDDDg....",
                ".....gggggg.....",
                "................",
                "................",
            ],
            {
                "K": (184, 134, 82),
                "k": (132, 90, 52),
                "g": (64, 52, 54),
                "G": (106, 90, 92),
                "S": (240, 232, 224),
                "A": (228, 124, 58),
                "R": (176, 58, 36),
                "D": (112, 34, 26),
                "L": (236, 224, 198),
                "P": (214, 196, 162),
                "p": (142, 118, 92),
            },
        )

        # 3. Cave Broth (dented iron miner's bowl filled with luminous emerald-cyan broth & steam)
        self.items["glow_broth"] = build_icon(
            [
                "................",
                ".....s....s.....",
                "......s....s....",
                ".....s...s......",
                "................",
                "...iIIIIIIIIi...",
                "..iBGGGHHGGGBi..",
                "..iBGHGGGGhGBi..",
                "..iBBBBBBBBBBi..",
                "...mMMMMMMMMm...",
                "...mSMMMMMMDm...",
                "....mMMMMDDm....",
                ".....mDDDDm.....",
                "......mmmm......",
                "................",
                "................",
            ],
            {
                "s": (196, 232, 226, 175),
                "i": (76, 82, 92),
                "I": (136, 142, 154),
                "B": (52, 132, 118),
                "G": (84, 198, 174),
                "H": (166, 246, 224),
                "h": (226, 212, 154),
                "m": (58, 62, 72),
                "M": (96, 102, 114),
                "S": (152, 160, 174),
                "D": (66, 70, 82),
            },
        )

        # 4. Black Summit Coffee (steaming dark ceramic mountaineer mug with handle & crema)
        self.items["spiced_cocoa"] = build_icon(
            [
                "................",
                "....s....s......",
                ".....s....s.....",
                "....s...s.......",
                "................",
                "..cCCCCCCCCc....",
                "..cKEEEKKCCc....",
                "..cCCCCCCCCccc..",
                "..cSMMMMMMDc..c.",
                "..cSMMMMMMDc..c.",
                "..cSMMMMMMDc..c.",
                "..cSMMMMMMDccc..",
                "..cSMMMMMDDc....",
                "...cDDDDDDc.....",
                "................",
                "................",
            ],
            {
                "s": (226, 222, 218, 175),
                "c": (76, 62, 62),
                "C": (146, 126, 122),
                "E": (44, 24, 20),
                "K": (138, 86, 56),
                "S": (168, 146, 138),
                "M": (114, 88, 84),
                "D": (78, 56, 56),
            },
        )

        # 5. Withered Oasis Fig (teardrop violet-plum fig split open to ruby pulp & gold seeds)
        self.items["starlight_fig"] = build_icon(
            [
                "................",
                ".......tt.......",
                "......tTtlL.....",
                ".......pp.......",
                "......pPPp......",
                ".....pSPPPp.....",
                "....pSPPPFFp....",
                "...pSPPPFGYFp...",
                "...pPPPFFYFFp...",
                "...pPPPFGYFFp...",
                "...pPPPdFFFDp...",
                "....pPPddddp....",
                ".....pddddp.....",
                "......pppp......",
                "................",
                "................",
            ],
            {
                "t": (96, 72, 48),
                "T": (136, 104, 68),
                "l": (76, 108, 66),
                "L": (118, 152, 92),
                "p": (78, 36, 104),
                "P": (134, 68, 166),
                "S": (184, 126, 216),
                "d": (96, 46, 124),
                "F": (204, 58, 98),
                "G": (244, 136, 158),
                "Y": (248, 222, 132),
                "D": (142, 34, 68),
            },
        )

        # 6. Blood-Stained Petal (luminous cobalt-blue blossom petal stained wet crimson at the edge)
        self.items["memory_petal"] = build_icon(
            [
                "................",
                ".........bb.....",
                ".......bbLLb....",
                ".....bbLLWWLb...",
                "....bBLLLWLLb...",
                "...bBBLLWLLBBb..",
                "..bBBBLWLLBBBBb.",
                "..bBBBWLLBBRRRb.",
                "..bBBLWLBBRRRRb.",
                "...bBBBBBBRKKRb.",
                "....bBBBBBRRKRb.",
                ".....bbBBRRRRb..",
                ".......bbRRRb...",
                "..........Rr....",
                "..........r.....",
                "................",
            ],
            {
                "b": (42, 66, 156),
                "B": (68, 104, 218),
                "L": (124, 164, 252),
                "W": (222, 236, 255),
                "R": (196, 24, 34),
                "K": (132, 12, 20),
                "r": (168, 18, 26),
            },
        )

    def _build_souls(self):
        # Deep cobalt-blue SOUL heart (matching blue Loom!) draining to pale monochrome B&W!
        grid = [
            "  ###   ### ",
            " ##### #####",
            "############",
            "############",
            "############",
            " ########## ",
            "  ########  ",
            "   ######   ",
            "    ####    ",
            "     ##     ",
        ]
        base = pygame.Surface((12, 10), pygame.SRCALPHA)
        for y, row in enumerate(grid):
            for x, ch in enumerate(row):
                if ch == "#":
                    col = (68, 96, 224)
                    if y <= 2 and x in (2, 3, 8):
                        col = (158, 178, 255)
                    base.set_at((x, y), col)
        for sat in (1.0, 0.70, 0.44, 0.18, 0.0):
            self.souls.append(_desaturate_surface(base, sat))

    # ------------------------------------------------------------------
    # 8. HIGH-CRAFT DITHERED PIXEL-ART INTRO SLIDES (280x136!)
    # ------------------------------------------------------------------
    def _build_intro_slides(self):
        W, H = 280, 136

        def draw_village_silhouette(surf, sky_top, sky_bot, hill_far, hill_near, house_col, win_col, smoke=True):
            _dither_gradient(surf, 0, 92, sky_top, sky_bot)
            # Layered distant mountain range
            far_pts = [(0, 96), (0, 62), (38, 46), (78, 60), (124, 38), (174, 56), (222, 42), (264, 58), (W, 52), (W, 96)]
            pygame.draw.polygon(surf, hill_far, far_pts)
            # Rolling foreground hillside
            near_pts = [(0, H), (0, 84), (48, 74), (112, 82), (186, 72), (242, 78), (W, 74), (W, H)]
            pygame.draw.polygon(surf, hill_near, near_pts)
            # Detailed gabled cottages + belltower spire!
            # Central belltower silhouette
            pygame.draw.rect(surf, house_col, (128, 42, 24, 44))
            pygame.draw.polygon(surf, house_col, [(124, 42), (140, 22), (156, 42)])
            pygame.draw.circle(surf, win_col, (140, 52), 4)
            # Left & right cottages with chimneys
            for hx, hy, hw, hh in ((34, 68, 28, 20), (74, 72, 24, 18), (178, 70, 26, 20), (218, 66, 30, 22)):
                pygame.draw.rect(surf, house_col, (hx, hy, hw, hh))
                pygame.draw.polygon(surf, house_col, [(hx - 4, hy), (hx + hw // 2, hy - 11), (hx + hw + 4, hy)])
                pygame.draw.rect(surf, house_col, (hx + hw - 7, hy - 13, 4, 10))
                if smoke:
                    for si in range(3):
                        pygame.draw.circle(surf, sky_bot, (hx + hw - 5 + si * 3, hy - 16 - si * 4), 2 + si // 2)
                # Warm glowing cottage windows
                pygame.draw.rect(surf, win_col, (hx + 5, hy + 6, 5, 5))
                pygame.draw.rect(surf, win_col, (hx + hw - 10, hy + 6, 5, 5))
            # Pine tree silhouettes along ridge
            for tx, ty, th in ((14, 82, 18), (64, 84, 14), (108, 86, 16), (164, 84, 15), (258, 80, 18)):
                pygame.draw.polygon(surf, house_col, [(tx, ty - th), (tx - 6, ty), (tx + 6, ty)])

        def draw_skinny_person(surf, x, y, col, head_r=3, scale=1.0):
            r = max(2, int(head_r * scale))
            bh = int(11 * scale)
            lh = int(8 * scale)
            pygame.draw.circle(surf, col, (x, y - bh - lh - r), r)
            pygame.draw.rect(surf, col, (x - max(1, int(2 * scale)), y - bh - lh, max(2, int(4 * scale)), bh))
            pygame.draw.line(surf, col, (x - int(1.5 * scale), y - lh), (x - int(2 * scale), y), max(1, int(1.5 * scale)))
            pygame.draw.line(surf, col, (x + int(1.5 * scale), y - lh), (x + int(2 * scale), y), max(1, int(1.5 * scale)))

        # SLIDE 1: Warm amber dusk valley (Undertale/sepia painterly beauty!)
        s1 = pygame.Surface((W, H))
        draw_village_silhouette(
            s1,
            sky_top=(46, 26, 22), sky_bot=(186, 122, 62),
            hill_far=(94, 56, 36), hill_near=(42, 24, 18),
            house_col=(24, 14, 12), win_col=(248, 206, 112), smoke=True,
        )
        # Setting sun with dither halo
        pygame.draw.circle(s1, (238, 178, 92), (140, 62), 20)
        pygame.draw.circle(s1, (255, 224, 146), (140, 62), 12)
        # Re-draw belltower cleanly in front of the setting sun!
        pygame.draw.rect(s1, (24, 14, 12), (128, 42, 24, 44))
        pygame.draw.polygon(s1, (24, 14, 12), [(124, 42), (140, 22), (156, 42)])
        pygame.draw.circle(s1, (248, 206, 112), (140, 52), 4)
        # Foreground figures walking home along a glowing lantern path
        pygame.draw.polygon(s1, (76, 48, 30), [(122, 86), (158, 86), (192, H), (88, H)])
        draw_skinny_person(s1, 128, 122, (16, 10, 10), scale=1.3)
        draw_skinny_person(s1, 142, 124, (16, 10, 10), scale=1.0)
        pygame.draw.line(s1, (16, 10, 10), (130, 110), (140, 113), 1)  # Holding hands!

        # SLIDE 2: Joyful colorful memories — lantern-lit plaza under starry twilight
        s2 = pygame.Surface((W, H))
        _dither_gradient(s2, 0, 92, (16, 18, 44), (68, 44, 76))
        _dither_gradient(s2, 92, H, (32, 24, 40), (18, 14, 24))
        rng = random.Random(202)
        for _ in range(42):
            sx, sy = rng.randint(4, W - 4), rng.randint(4, 62)
            s2.set_at((sx, sy), rng.choice([(248, 242, 226), (188, 198, 246), (242, 196, 148)]))
        # Great sprawling oak tree framing the left side
        pygame.draw.rect(s2, (20, 14, 22), (16, 42, 18, 56))
        pygame.draw.circle(s2, (26, 20, 32), (26, 38), 34)
        pygame.draw.circle(s2, (22, 18, 30), (54, 42), 24)
        # String of glowing multi-colored lanterns arching across the sky!
        pygame.draw.lines(s2, (46, 36, 52), False, [(36, 34), (96, 50), (164, 54), (232, 46), (278, 32)], 1)
        lantern_cols = [
            (72, 46, (242, 184, 78)), (112, 53, (226, 98, 116)), (152, 56, (94, 198, 224)),
            (194, 52, (124, 198, 128)), (236, 46, (186, 118, 232)),
        ]
        for lx, ly, col in lantern_cols:
            glow = pygame.Surface((26, 26), pygame.SRCALPHA)
            pygame.draw.circle(glow, (*col, 55), (13, 13), 12)
            s2.blit(glow, (lx - 13, ly - 13))
            pygame.draw.rect(s2, col, (lx - 3, ly, 6, 8))
            pygame.draw.rect(s2, (255, 250, 236), (lx - 1, ly + 2, 2, 4))
            # Soft colored reflection on cobblestone ground
            pygame.draw.ellipse(s2, tuple(c // 3 for c in col), (lx - 8, 108, 16, 4))
        # People gathered warmly beneath the lanterns
        for px, sc in ((86, 1.15), (100, 1.1), (146, 1.25), (162, 0.9), (206, 1.15), (222, 1.15)):
            draw_skinny_person(s2, px, 118, (14, 10, 18), scale=sc)

        # SLIDE 3: Until . . . THE STATIC tears the sky in two!
        s3 = pygame.Surface((W, H))
        draw_village_silhouette(
            s3,
            sky_top=(14, 14, 18), sky_bot=(66, 64, 68),
            hill_far=(38, 38, 44), hill_near=(20, 20, 24),
            house_col=(10, 10, 14), win_col=(34, 34, 40), smoke=False,
        )
        # Towering jagged monolithic sky-tear of TV noise splitting the horizon!
        rng3 = random.Random(303)
        tear_pts = [(126, 0), (156, 0), (144, 34), (164, 48), (136, 86), (150, 96), (132, 136), (118, 136), (134, 92), (114, 72), (134, 36)]
        mask3 = pygame.Surface((W, H), pygame.SRCALPHA)
        pygame.draw.polygon(mask3, (255, 255, 255, 255), tear_pts)
        for y in range(0, H, 2):
            for x in range(108, 172, 2):
                if mask3.get_at((x, y)).a > 0:
                    v = rng3.choice([10, 42, 128, 224, 252])
                    s3.fill((v, v, v), (x, y, 2, 2))
        pygame.draw.polygon(s3, (248, 248, 255), tear_pts, 1)
        # Jagged arcs splintering into the town
        pygame.draw.lines(s3, (238, 238, 246), False, [(130, 52), (96, 64), (82, 82)], 1)
        pygame.draw.lines(s3, (238, 238, 246), False, [(154, 48), (192, 62), (206, 84)], 1)

        # SLIDE 4: Leaping from soul to soul — expressive slender human silhouettes collapsing into pitch-black!
        s4 = pygame.Surface((W, H))
        _dither_gradient(s4, 0, 96, (6, 6, 10), (24, 22, 30))
        _dither_gradient(s4, 96, H, (18, 16, 22), (8, 8, 12))
        # Distant ruined skyline silhouette
        for rx, rw, rh in ((8, 30, 42), (46, 26, 52), (196, 32, 48), (236, 36, 40)):
            pygame.draw.rect(s4, (12, 12, 16), (rx, 96 - rh, rw, rh))
        # Left figure: already hollowed pitch-black, collapsed face-down in stark crimson pool!
        pygame.draw.ellipse(s4, (118, 14, 20), (18, 102, 58, 16))
        pygame.draw.ellipse(s4, (148, 18, 26), (26, 105, 38, 10))
        pygame.draw.rect(s4, (4, 4, 6), (34, 102, 32, 8))
        pygame.draw.circle(s4, (4, 4, 6), (28, 105), 5)
        pygame.draw.line(s4, (4, 4, 6), (66, 106), (78, 111), 3)
        # Center figure: slender human collapsing onto knees, clutching cracked chest!
        pygame.draw.circle(s4, (5, 5, 8), (132, 54), 7)
        pygame.draw.rect(s4, (5, 5, 8), (130, 61, 4, 4))  # Slender neck
        pygame.draw.polygon(s4, (5, 5, 8), [(123, 65), (141, 65), (143, 94), (121, 94)])
        pygame.draw.lines(s4, (5, 5, 8), False, [(123, 67), (115, 79), (128, 82)], 3)  # Arm clutching chest
        pygame.draw.lines(s4, (5, 5, 8), False, [(141, 67), (148, 79), (136, 82)], 3)
        pygame.draw.lines(s4, (5, 5, 8), False, [(124, 94), (118, 108), (132, 110)], 3)  # Kneeling legs
        pygame.draw.lines(s4, (5, 5, 8), False, [(140, 94), (146, 108), (138, 110)], 3)
        pygame.draw.line(s4, (158, 18, 26), (132, 74), (131, 96), 2)
        # Right figure: slender warm-lit human staggering backward as blinding static hits their chest!
        halo4 = pygame.Surface((70, 90), pygame.SRCALPHA)
        pygame.draw.ellipse(halo4, (226, 174, 88, 48), (6, 6, 58, 78))
        s4.blit(halo4, (192, 26))
        pygame.draw.circle(s4, (186, 140, 92), (226, 44), 7)
        pygame.draw.rect(s4, (164, 118, 78), (224, 51, 4, 4))
        pygame.draw.polygon(s4, (116, 78, 54), [(218, 55), (234, 55), (236, 88), (216, 88)])
        pygame.draw.line(s4, (116, 78, 54), (219, 88), (214, 110), 3)
        pygame.draw.line(s4, (116, 78, 54), (233, 88), (238, 110), 3)
        pygame.draw.lines(s4, (116, 78, 54), False, [(218, 58), (206, 68), (212, 78)], 3)
        pygame.draw.lines(s4, (116, 78, 54), False, [(234, 58), (246, 70), (242, 82)], 3)
        # Jagged static lightning leaping between all three souls!
        pygame.draw.lines(s4, (238, 238, 248), False, [(46, 103), (78, 86), (102, 92), (132, 76)], 2)
        pygame.draw.lines(s4, (255, 255, 255), False, [(134, 76), (164, 56), (188, 78), (222, 66)], 3)
        pygame.draw.circle(s4, (255, 255, 255), (222, 66), 8, 1)
        pygame.draw.circle(s4, (255, 255, 255), (222, 66), 3)

        # SLIDE 5: A monotone society of lost souls — dead dark street with bent lampposts & slumped black silhouettes!
        s5 = pygame.Surface((W, H))
        _dither_gradient(s5, 0, 92, (8, 8, 12), (34, 34, 40))
        _dither_gradient(s5, 92, H, (28, 28, 32), (12, 12, 16))
        for bx, bh in ((6, 74), (58, 82), (178, 78), (232, 70)):
            pygame.draw.rect(s5, (16, 16, 20), (bx, 94 - bh, 46, bh))
            pygame.draw.rect(s5, (32, 32, 38), (bx, 94 - bh, 46, bh), 1)
            for wy in (94 - bh + 12, 94 - bh + 32):
                pygame.draw.rect(s5, (8, 8, 10), (bx + 8, wy, 10, 12))
                pygame.draw.rect(s5, (8, 8, 10), (bx + 26, wy, 10, 12))
        cone = pygame.Surface((W, H), pygame.SRCALPHA)
        pygame.draw.polygon(cone, (154, 154, 148, 42), [(136, 46), (96, 118), (174, 118)])
        s5.blit(cone, (0, 0))
        pygame.draw.lines(s5, (6, 6, 8), False, [(164, 116), (166, 60), (156, 42), (136, 42)], 4)
        pygame.draw.rect(s5, (192, 190, 182), (132, 44, 8, 3))
        pygame.draw.rect(s5, (42, 42, 48), (108, 104, 38, 12))
        pygame.draw.polygon(s5, (4, 4, 6), [(126, 74), (134, 82), (126, 90), (118, 82)])
        pygame.draw.rect(s5, (4, 4, 6), (120, 90, 12, 16))
        pygame.draw.line(s5, (4, 4, 6), (120, 92), (112, 108), 3)
        pygame.draw.line(s5, (4, 4, 6), (132, 92), (140, 108), 3)

        # SLIDE 6 (TRUE — revealed in Reprise): Slender dark-blue Loom kneeling beside a slumped pitch-black soul
        s6 = pygame.Surface((W, H))
        _dither_gradient(s6, 0, 96, (6, 8, 18), (22, 24, 38))
        _dither_gradient(s6, 96, H, (14, 14, 22), (8, 8, 12))
        # Slumped pitch-black kneeling soul on left with bowed head & hanging arms
        pygame.draw.circle(s6, (4, 4, 6), (88, 72), 8)
        pygame.draw.circle(s6, (42, 42, 50), (88, 72), 8, 1)
        pygame.draw.polygon(s6, (4, 4, 6), [(78, 82), (96, 82), (100, 108), (74, 108)])
        pygame.draw.lines(s6, (4, 4, 6), False, [(79, 85), (72, 98), (76, 110)], 3)
        pygame.draw.lines(s6, (4, 4, 6), False, [(95, 85), (102, 98), (98, 110)], 3)
        # Tall slender deep-indigo Loom kneeling on right, reaching a thin arm forward!
        pygame.draw.rect(s6, (20, 26, 102), (186, 48, 12, 12))
        pygame.draw.rect(s6, (72, 78, 162), (184, 44, 16, 6))
        pygame.draw.rect(s6, (156, 170, 255), (187, 52, 4, 3))  # Glowing cobalt eye looking at the fallen soul
        pygame.draw.rect(s6, (16, 20, 88), (190, 60, 4, 4))     # Skinny neck
        pygame.draw.polygon(s6, (22, 30, 116), [(184, 64), (200, 64), (204, 104), (180, 104)])
        pygame.draw.lines(s6, (16, 22, 92), False, [(184, 102), (174, 112), (198, 112)], 4)  # Kneeling posture
        pygame.draw.lines(s6, (34, 44, 146), False, [(185, 70), (164, 78), (144, 82)], 3)    # Reaching slender arm!
        # Luminous cobalt thread bridging from Loom's chest to the bowed hollow figure
        glow6 = pygame.Surface((W, H), pygame.SRCALPHA)
        pygame.draw.line(glow6, (108, 142, 248, 80), (96, 88), (184, 78), 7)
        s6.blit(glow6, (0, 0))
        pygame.draw.line(s6, (226, 232, 255), (96, 88), (184, 78), 2)

        # SLIDE 7 (TRUE — heartbreaking Reprise reveal!):
        # Expressive slender Loom on right fracturing & bleaching to bone-white as glowing ribbons pour into the revived human!
        s7 = pygame.Surface((W, H))
        _dither_gradient(s7, 0, 100, (8, 8, 16), (30, 22, 28))
        _dither_gradient(s7, 100, H, (22, 16, 22), (10, 8, 14))
        # Soft multi-ring dithered golden radiance blooming behind the revived figure on the left
        for rad, alpha in ((54, 24), (38, 34), (24, 48)):
            h7 = pygame.Surface((rad * 2, rad * 2), pygame.SRCALPHA)
            pygame.draw.circle(h7, (232, 182, 92, alpha), (rad, rad), rad)
            s7.blit(h7, (86 - rad, 78 - rad))
        # Revived human figure rising to their feet on the left, looking upward in relief
        pygame.draw.circle(s7, (226, 180, 118), (86, 56), 7)
        pygame.draw.rect(s7, (124, 74, 52), (79, 48, 14, 5))
        pygame.draw.rect(s7, (198, 152, 98), (84, 63, 4, 4))
        pygame.draw.polygon(s7, (148, 82, 62), [(77, 67), (95, 67), (98, 96), (74, 96)])
        pygame.draw.line(s7, (96, 54, 46), (80, 96), (78, 114), 3)
        pygame.draw.line(s7, (96, 54, 46), (92, 96), (94, 114), 3)
        pygame.draw.lines(s7, (148, 82, 62), False, [(95, 70), (108, 76), (114, 72)], 3)  # Hand lifted toward light!
        # Slender Loom on the right, head bowed, fracturing & unraveling into stark monochrome ash!
        pygame.draw.rect(s7, (206, 206, 216), (188, 46, 12, 12))
        pygame.draw.rect(s7, (152, 152, 162), (186, 42, 16, 5))
        pygame.draw.rect(s7, (164, 164, 174), (192, 58, 4, 4))
        pygame.draw.polygon(s7, (132, 132, 142), [(186, 62), (202, 62), (204, 96), (184, 96)])
        pygame.draw.line(s7, (92, 92, 102), (189, 96), (188, 114), 3)
        pygame.draw.line(s7, (92, 92, 102), (199, 96), (200, 114), 3)
        pygame.draw.lines(s7, (118, 118, 128), False, [(186, 66), (176, 78), (178, 92)], 3)  # Exhausted limp arms
        pygame.draw.lines(s7, (118, 118, 128), False, [(202, 66), (208, 80), (206, 94)], 3)
        # Jagged black hollowing cracks fracturing Loom's chest & face
        pygame.draw.lines(s7, (10, 10, 14), False, [(191, 47), (195, 54), (193, 58)], 2)
        pygame.draw.lines(s7, (10, 10, 14), False, [(190, 68), (197, 78), (192, 89)], 2)
        # Sweeping braided river of indigo, gold, crimson & teal memory-light pouring from Loom's hollow chest!
        stream_cols = [(98, 132, 244), (232, 186, 92), (198, 88, 112), (94, 198, 214), (242, 240, 248)]
        glow_arc = pygame.Surface((W, H), pygame.SRCALPHA)
        for i in range(44):
            t = i / 43.0
            px = int(190 * (1 - t) + 96 * t)
            py = int(76 - math.sin(t * math.pi) * 32 + math.sin(i * 0.9) * 4)
            col = stream_cols[i % len(stream_cols)]
            pygame.draw.circle(glow_arc, (*col, 52), (px, py), 5)
            pygame.draw.rect(s7, col, (px - 1, py - 1, 3, 3))
        s7.blit(glow_arc, (0, 0))

        # SLIDE 8 (OPENING): Brooding dark ridge under storm mist — tall skinny dark-blue Loom silhouetted!
        s8 = pygame.Surface((W, H))
        _dither_gradient(s8, 0, 92, (8, 10, 22), (32, 38, 62))
        # Pale moon halo veiled in dark mist
        moon_g = pygame.Surface((120, 120), pygame.SRCALPHA)
        pygame.draw.circle(moon_g, (118, 134, 186, 48), (60, 60), 48)
        pygame.draw.circle(moon_g, (164, 178, 224, 70), (60, 60), 26)
        s8.blit(moon_g, (80, 18))
        # Jagged pitch-dark foreground ridge
        ridge = [(0, H), (0, 92), (56, 86), (118, 78), (166, 80), (226, 90), (W, 84), (W, H)]
        pygame.draw.polygon(s8, (8, 8, 12), ridge)
        # Tall skinny midnight-blue Loom standing solitary on the crest!
        lx, ly = 140, 82
        pygame.draw.rect(s8, (18, 24, 96), (lx - 4, ly - 14, 3, 14))    # Slender legs
        pygame.draw.rect(s8, (18, 24, 96), (lx + 1, ly - 14, 3, 14))
        pygame.draw.rect(s8, (26, 34, 126), (lx - 5, ly - 32, 10, 19))  # Slender coat
        pygame.draw.rect(s8, (16, 20, 84), (lx - 7, ly - 31, 2, 16))
        pygame.draw.rect(s8, (16, 20, 84), (lx + 5, ly - 31, 2, 16))
        pygame.draw.rect(s8, (18, 22, 92), (lx - 2, ly - 35, 4, 3))     # Skinny neck
        pygame.draw.rect(s8, (24, 30, 114), (lx - 5, ly - 45, 10, 10))  # Head
        pygame.draw.rect(s8, (72, 78, 160), (lx - 7, ly - 45, 14, 5))   # Indigo hair silhouette
        # Faint glowing cobalt eyes peering into the dark!
        pygame.draw.rect(s8, (166, 178, 255), (lx - 3, ly - 41, 2, 3))
        pygame.draw.rect(s8, (166, 178, 255), (lx + 1, ly - 41, 2, 3))

        # SLIDE 8 (REPRISE): Same ridge overlooking the dawn-lit awakened valley — completely EMPTY!
        s8_rep = pygame.Surface((W, H))
        draw_village_silhouette(
            s8_rep,
            sky_top=(28, 42, 76), sky_bot=(218, 154, 96),
            hill_far=(64, 72, 102), hill_near=(34, 56, 48),
            house_col=(22, 26, 34), win_col=(248, 212, 122), smoke=True,
        )
        # Foreground ridge — empty except for a tiny dying pale thread of mist where Loom stood
        pygame.draw.polygon(s8_rep, (16, 22, 24), [(0, H), (0, 106), (92, 98), (188, 100), (W, 108), (W, H)])
        for mi in range(6):
            pygame.draw.rect(s8_rep, (216, 218, 226), (138 + mi * 4, 88 - mi * 2, 2, 2))

        self.slides = [s1, s2, s3, s4, s5, s6, s7, s8]
        self.slides_reprise = [s1, s2, s3, s4, s5, s6, s7, s8_rep]

    # ------------------------------------------------------------------
    # 9. SECRET HYPER-DETAILED SPRITE (96x96 Forgotten Weaver's Reliquary)
    # ------------------------------------------------------------------
    def _build_secret_relic(self):
        s = pygame.Surface((96, 96), pygame.SRCALPHA)
        cx = 48
        pygame.draw.polygon(s, (46, 44, 62), [(16, 86), (80, 86), (72, 72), (24, 72)])
        pygame.draw.rect(s, (68, 64, 88), (22, 68, 52, 6))
        pygame.draw.rect(s, (98, 94, 126), (26, 64, 44, 5))
        for rad, col in ((32, (62, 54, 108)), (27, (118, 98, 62)), (22, (104, 128, 218)), (15, (158, 184, 246))):
            pygame.draw.circle(s, col, (cx, 40), rad, 2)
        for a in range(0, 360, 15):
            r = math.radians(a)
            c = (152, 174, 244) if a % 30 == 0 else (112, 86, 168)
            pygame.draw.line(
                s, c,
                (int(cx + math.cos(r) * 14), int(40 + math.sin(r) * 14)),
                (int(cx + math.cos(r) * 31), int(40 + math.sin(r) * 31)),
                1,
            )
        pygame.draw.polygon(s, (168, 34, 52), [(cx, 22), (cx + 12, 40), (cx, 58), (cx - 12, 40)])
        pygame.draw.polygon(s, (108, 134, 242), [(cx, 27), (cx + 7, 40), (cx, 53), (cx - 7, 40)])
        pygame.draw.polygon(s, (238, 244, 255), [(cx, 33), (cx + 3, 40), (cx, 47), (cx - 3, 40)])
        for px, py, col in [
            (28, 78, (112, 144, 242)), (48, 78, (224, 182, 92)), (68, 78, (176, 44, 58)),
            (18, 40, (228, 232, 248)), (78, 40, (228, 232, 248)), (48, 8, (238, 242, 255)),
        ]:
            pygame.draw.rect(s, col, (px - 2, py - 2, 4, 4))
            s.set_at((px, py), (255, 255, 255))
        self.secret_relic = _outline_surface(s)

    def _build_title_logo(self):
        from muffled.pixel_font import get_font
        f = get_font()
        surf = pygame.Surface((320, 64), pygame.SRCALPHA)
        f.draw(surf, "MUFFLED", 160, 12, color=(236, 234, 232), scale=5, center_x=True, shadow=True)
        rng = random.Random(77)
        for x in range(44, 276, 3):
            if rng.random() < 0.42:
                y = 30 + rng.randint(-3, 3)
                surf.fill((6, 6, 10, 255), (x, y, 3, 2))
        self.title_logo = surf


def generate_tv_static_surface(w: int, h: int, pixel_size: int = 3) -> pygame.Surface:
    """Fast real-time CRT TV static snow surface."""
    gw = max(2, w // pixel_size)
    gh = max(2, h // pixel_size)
    noise = np.random.randint(10, 246, size=(gh, gw), dtype=np.uint8)
    if random.random() < 0.48:
        row = random.randint(0, gh - 1)
        noise[row, :] = random.choice([250, 8])
    rgb = np.stack((noise, noise, noise), axis=-1)
    small = pygame.surfarray.make_surface(np.transpose(rgb, (1, 0, 2)))
    return pygame.transform.scale(small, (w, h))
