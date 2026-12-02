"""MUFFLED — Menus, Sacrifice & Color Bloom Cutscene, Overworld HUD, Memory Ledger, and Game Over UI."""

import math
import random
import pygame

from muffled.config import (
    INTERNAL_W, INTERNAL_H, COL_BLACK, COL_WHITE, COL_GOLD, COL_GRAY,
    COL_DARK_GRAY, COL_RED, COL_DARK_RED, COL_CYAN, COL_GREEN,
    DUNGEON_REGIONS, REGION_TITLES, SACRIFICE_MEMORIES, ITEMS, WEAPONS,
    get_player_stats,
)
from muffled.pixel_font import get_font, strip_tags
from muffled.world_data import MEMORY_ECHOES


class SacrificeCutscene:
    """Quiet post-boss color-bloom cutscene: color floods the region while Loom silently dims (zero spoilers!)."""

    def __init__(self, region: str, old_stage: int, new_stage: int, audio, sprites):
        self.region = region
        self.old_stage = max(0, min(4, old_stage))
        self.new_stage = max(0, min(4, new_stage))
        self.audio = audio
        self.sprites = sprites
        self.data = SACRIFICE_MEMORIES.get(region, SACRIFICE_MEMORIES["village"])
        self.lines = list(self.data["lines"])

        self.line_idx = 0
        self.char_float = 0.0
        self.typing = True
        self.bloom_radius = 0.0
        self.blooming = False
        self.done = False
        self.t = 0.0
        self.petals = []

        self.audio.play_ost("07_sacrifice_ritual", fade_ms=700, force_restart=True)

        region_colors = {
            "village": (246, 198, 86),
            "mines": (152, 108, 232),
            "mountains": (118, 206, 242),
            "desert": (246, 158, 92),
            "broken_hearth": (212, 54, 62),
        }
        self.bloom_col = region_colors.get(region, COL_GOLD)

    def handle_event(self, event):
        if self.done or self.line_idx >= len(self.lines):
            return
        if event.type != pygame.KEYDOWN:
            return
        txt = self.lines[self.line_idx]
        if event.key in (pygame.K_RETURN, pygame.K_z, pygame.K_e, pygame.K_SPACE):
            if self.typing:
                self.char_float = float(len(txt))
                self.typing = False
            else:
                self.line_idx += 1
                if self.line_idx >= len(self.lines):
                    self.done = True
                else:
                    self.char_float = 0.0
                    self.typing = True
                    if self.line_idx == 1 and not self.blooming:
                        self.blooming = True
                        self.audio.play_sfx("color_bloom", 0.85)
                        for _ in range(42):
                            a = random.uniform(0, math.tau)
                            spd = random.uniform(22, 85)
                            self.petals.append([INTERNAL_W * 0.5, 96.0, math.cos(a) * spd, math.sin(a) * spd])

    def update(self, dt: float):
        if self.done or self.line_idx >= len(self.lines):
            self.done = True
            return
        self.t += dt
        if self.blooming:
            self.bloom_radius = min(320.0, self.bloom_radius + 145.0 * dt)
            for p in self.petals:
                p[0] += p[2] * dt
                p[1] += p[3] * dt
        txt = self.lines[self.line_idx]
        if self.typing:
            prev = int(self.char_float)
            self.char_float = min(float(len(txt)), self.char_float + 28.0 * dt)
            if int(self.char_float) > prev and txt[int(self.char_float) - 1] not in (" ", "\n"):
                if int(self.char_float) % 2 == 1:
                    self.audio.play_sfx("voice_loom_faded" if self.new_stage >= 3 else "voice_loom", 0.52)
            if int(self.char_float) >= len(txt):
                self.typing = False

    def draw(self, surf: pygame.Surface, time_ms: int):
        font = get_font()
        surf.fill(COL_BLACK)
        if self.done or self.line_idx >= len(self.lines):
            return

        # Expanding wave of restored region color!
        if self.bloom_radius > 2:
            ring_surf = pygame.Surface((INTERNAL_W, INTERNAL_H), pygame.SRCALPHA)
            pygame.draw.circle(ring_surf, (*self.bloom_col, 42), (INTERNAL_W // 2, 96), int(self.bloom_radius))
            pygame.draw.circle(ring_surf, (*self.bloom_col, 160), (INTERNAL_W // 2, 96), int(self.bloom_radius), 3)
            surf.blit(ring_surf, (0, 0))
            for px, py, _, _ in self.petals:
                pygame.draw.rect(surf, self.bloom_col, (int(px), int(py), 3, 3))

        # Quiet region title only (NO mention of sacrificing memories or losing stats!)
        font.draw(
            surf,
            self.data["title"],
            INTERNAL_W // 2,
            24,
            color=COL_GOLD if self.blooming else COL_GRAY,
            scale=1,
            center_x=True,
        )

        # Loom standing in center, quietly dimming from old_stage to new_stage without explanation!
        stage = self.new_stage if self.blooming else self.old_stage
        spr = pygame.transform.scale(self.sprites.loom[stage]["down"][0], (48, 68))
        surf.blit(spr, (INTERNAL_W // 2 - 24, 62))

        # Dialogue box
        box = pygame.Rect(28, 162, INTERNAL_W - 56, 82)
        pygame.draw.rect(surf, COL_BLACK, box)
        pygame.draw.rect(surf, COL_GOLD if self.blooming else COL_WHITE, box, 2)
        font.draw(
            surf,
            "* " + self.lines[self.line_idx],
            box.x + 14,
            box.y + 14,
            color=COL_WHITE,
            scale=1,
            max_width=box.width - 28,
            max_chars=int(self.char_float) + 2,
            time_ms=time_ms,
            line_spacing=4,
        )
        if not self.typing:
            ew = font.measure_plain("[ENTER]", 1)
            font.draw(surf, "[ENTER]", box.right - ew - 10, box.bottom - 14, color=COL_GRAY, scale=1)


def draw_overworld_hud(
    surf, save_data, room, sprites, time_ms,
    banner_text="", banner_alpha=0.0, dialogue_open=False,
    selected_slot=0, hotbar_label="", hotbar_label_alpha=0.0,
    dev_mode=False,
):
    """Minimal, quiet Undertale-style HUD with Minecraft-style hotbar selection & fading item label."""
    font = get_font()
    cleared = len(save_data["cleared_regions"])
    stats = get_player_stats(cleared, save_data["weapon"])
    fade_stage = stats["fade_stage"]

    # Compact, understated top-left HP / Stamina strip
    panel = pygame.Rect(8, 6, 122, 26)
    ov = pygame.Surface((panel.w, panel.h), pygame.SRCALPHA)
    ov.fill((6, 6, 10, 155))
    surf.blit(ov, panel.topleft)
    pygame.draw.rect(surf, (132, 130, 142) if fade_stage < 4 else (74, 74, 82), panel, 1)

    hp = int(save_data["hp"])
    max_hp = stats["max_hp"]
    font.draw(surf, "HP", 12, 9, color=COL_RED if fade_stage < 4 else COL_GRAY, scale=1, shadow=False)
    bx, by = 26, 10
    pygame.draw.rect(surf, (18, 16, 22), (bx, by, 100, 6))
    pygame.draw.rect(surf, COL_DARK_RED, (bx, by, max_hp, 6))
    hp_col = COL_RED if fade_stage < 3 else (186, 186, 196)
    pygame.draw.rect(surf, hp_col, (bx, by, max(0, min(max_hp, hp)), 6))
    if max_hp < 100:
        pygame.draw.rect(surf, (58, 56, 66), (bx + max_hp, by, 100 - max_hp, 6), 1)

    stam = int(save_data["stamina"])
    max_st = stats["max_stamina"]
    font.draw(surf, "ST", 12, 19, color=(94, 124, 218) if fade_stage < 4 else COL_GRAY, scale=1, shadow=False)
    sy = 20
    pygame.draw.rect(surf, (18, 18, 24), (bx, sy, 100, 5))
    st_col = (72, 104, 204) if fade_stage < 3 else (136, 138, 148)
    pygame.draw.rect(surf, st_col, (bx, sy, max(0, min(max_st, stam)), 5))

    # Subtle 4-site restoration diamonds alone in top-right (quiet, zero text box clutter!)
    for i, dreg in enumerate(DUNGEON_REGIONS):
        dx = INTERNAL_W - 50 + i * 11
        dy = 14
        lit = dreg in save_data["cleared_regions"]
        c = COL_GOLD if lit else (36, 36, 44)
        pygame.draw.polygon(surf, c, [(dx, dy - 3), (dx + 3, dy), (dx, dy + 3), (dx - 3, dy)])
        pygame.draw.polygon(surf, COL_WHITE if lit else (86, 86, 96), [(dx, dy - 3), (dx + 3, dy), (dx, dy + 3), (dx - 3, dy)], 1)
    if dev_mode:
        font.draw(surf, "DEV: GOD MODE", INTERNAL_W - 86, 25, color=COL_CYAN, scale=1, shadow=True)

    # Quiet minimal hotbar at bottom-left with active slot highlight + Minecraft-style fading item tooltip!
    if not dialogue_open:
        hx, hy = 8, INTERNAL_H - 26
        for i in range(5):
            r = pygame.Rect(hx + i * 23, hy, 20, 20)
            sel = (i == selected_slot)
            hov = pygame.Surface((20, 20), pygame.SRCALPHA)
            hov.fill((20, 20, 30, 205) if sel else (8, 8, 12, 165))
            surf.blit(hov, r.topleft)
            border_col = (COL_WHITE if fade_stage >= 4 else (228, 214, 168)) if sel else (68, 68, 80)
            pygame.draw.rect(surf, border_col, r, 1)
            if sel:
                pygame.draw.rect(surf, (132, 132, 146) if fade_stage >= 4 else (164, 146, 106), r.inflate(2, 2), 1)
            item_id = save_data["inventory"][i]
            if item_id and item_id in sprites.items:
                surf.blit(sprites.items[item_id], (r.x + 2, r.y + 2))

        # Minecraft-style fading held-item tooltip right above bottom-left hotbar!
        if hotbar_label and hotbar_label_alpha > 0.02:
            a = int(max(0.0, min(1.0, hotbar_label_alpha)) * 255)
            tw = font.measure_plain(hotbar_label, 1) + 6
            tsurf = pygame.Surface((tw, 12), pygame.SRCALPHA)
            lbl_col = COL_WHITE if fade_stage >= 4 else (240, 236, 224)
            font.draw(tsurf, hotbar_label, 1, 1, color=lbl_col, scale=1, shadow=True)
            tsurf.set_alpha(a)
            surf.blit(tsurf, (hx, hy - 14))

    # Quiet Area Entry Banner (only briefly when transitioning regions!)
    all_done = cleared >= 4
    if banner_text and banner_alpha > 0.02:
        a = int(min(1.0, banner_alpha) * 220)
        bw = font.measure_plain(banner_text, 2) + 34
        bsurf = pygame.Surface((bw, 32), pygame.SRCALPHA)
        bsurf.fill((6, 6, 10, int(a * 0.82)))
        pygame.draw.rect(bsurf, (224, 186, 104, a) if all_done else (220, 220, 228, a), (0, 0, bw, 32), 1)
        font.draw(bsurf, banner_text, bw // 2, 7, color=COL_GOLD if all_done else COL_WHITE, scale=2, center_x=True)
        surf.blit(bsurf, (INTERNAL_W // 2 - bw // 2, 36))


def draw_journal_overlay(surf, save_data, sprites, selected_item_idx: int, time_ms: int):
    """Memory Ledger & Inventory screen — shows Loom's fading sprite and scratched-out own memories!"""
    font = get_font()
    ov = pygame.Surface((INTERNAL_W, INTERNAL_H), pygame.SRCALPHA)
    ov.fill((6, 6, 12, 210))
    surf.blit(ov, (0, 0))

    win = pygame.Rect(22, 16, INTERNAL_W - 44, INTERNAL_H - 32)
    pygame.draw.rect(surf, COL_BLACK, win)
    pygame.draw.rect(surf, COL_WHITE, win, 2)

    cleared = len(save_data["cleared_regions"])
    stats = get_player_stats(cleared, save_data["weapon"])
    fade_stage = stats["fade_stage"]
    wpn = WEAPONS[save_data["weapon"]]

    font.draw(surf, "MEMORY LEDGER & PACK", win.x + 12, win.y + 8, color=COL_GOLD if fade_stage < 4 else COL_WHITE, scale=1)
    close_lbl = "[TAB / ESC] Close"
    cw = font.measure_plain(close_lbl, 1)
    font.draw(surf, close_lbl, win.right - cw - 10, win.y + 8, color=COL_GRAY, scale=1)
    pygame.draw.line(surf, COL_DARK_GRAY, (win.x + 8, win.y + 22), (win.right - 8, win.y + 22))

    # Left column: Loom status + Inventory items
    lx = win.x + 12
    ly = win.y + 28
    # Loom sprite preview
    spr = pygame.transform.scale(sprites.loom[fade_stage]["down"][0], (36, 51))
    pygame.draw.rect(surf, (14, 14, 20), (lx, ly, 44, 56))
    pygame.draw.rect(surf, COL_GRAY, (lx, ly, 44, 56), 1)
    surf.blit(spr, (lx + 4, ly + 2))

    title_name = "THE LOOM" if fade_stage < 4 else "..."
    font.draw(surf, title_name, lx + 52, ly + 2, color=COL_WHITE if fade_stage < 4 else COL_GRAY, scale=1)
    font.draw(surf, f"HP: {int(save_data['hp'])} / {stats['max_hp']}", lx + 52, ly + 14, color=COL_WHITE, scale=1)
    font.draw(surf, f"ST: {int(save_data['stamina'])} / {stats['max_stamina']}", lx + 52, ly + 26, color=COL_WHITE, scale=1)
    font.draw(surf, wpn["name"], lx + 52, ly + 39, color=COL_GOLD if fade_stage < 4 else COL_GRAY, scale=1, max_width=150)

    # Inventory slots (useable with Enter!)
    iy = ly + 62
    font.draw(surf, "ITEMS (ENTER to use):", lx, iy, color=COL_GRAY, scale=1)
    for i in range(5):
        ry = iy + 14 + i * 18
        it_id = save_data["inventory"][i]
        label = f"{ITEMS[it_id]['name']} (+{ITEMS[it_id]['heal']})" if it_id else "- empty -"
        sel = (i == selected_item_idx)
        if sel:
            surf.blit(sprites.souls[fade_stage], (lx, ry))
        if it_id and it_id in sprites.items:
            surf.blit(sprites.items[it_id], (lx + 15, ry - 4))
            tx_off = 35
        else:
            tx_off = 16
        col = COL_GOLD if (sel and it_id) else (COL_WHITE if it_id else (74, 74, 84))
        font.draw(surf, label, lx + tx_off, ry, color=col, scale=1, max_width=214 - tx_off)

    # Right column: Sites Awakened + World Memory Echoes (zero sacrifice spoilers!)
    rx = win.x + 236
    pygame.draw.line(surf, COL_DARK_GRAY, (rx - 10, win.y + 26), (rx - 10, win.bottom - 10))
    font.draw(surf, "SITES:", rx, ly, color=COL_GOLD if fade_stage < 4 else COL_GRAY, scale=1)

    site_list = [
        ("village", "Ashbrook"),
        ("mines", "Deepvein Hollow"),
        ("mountains", "Frostspire Ridge"),
        ("desert", "Glassdune Expanse"),
    ]
    for idx, (reg_id, label) in enumerate(site_list):
        oy = ly + 13 + idx * 14
        done = reg_id in save_data["cleared_regions"]
        if done:
            font.draw(surf, f"* {label} (Clear)", rx + 4, oy, color=COL_GOLD if fade_stage < 4 else COL_WHITE, scale=1)
        else:
            font.draw(surf, f"- {label}", rx + 4, oy, color=(102, 102, 114), scale=1)

    # World Memory Echoes discovered (shows discovered first so player sees all found titles cleanly!)
    ey = ly + 74
    found = save_data.get("memories_found", [])
    font.draw(surf, f"WORLD ECHOES ({len(found)}/{len(MEMORY_ECHOES)}):", rx, ey, color=COL_CYAN if fade_stage < 4 else COL_GRAY, scale=1)
    ordered_echoes = [
        (mid, mdata) for mid, mdata in MEMORY_ECHOES.items() if mid in found
    ] + [
        (mid, mdata) for mid, mdata in MEMORY_ECHOES.items() if mid not in found
    ]
    for idx, (mid, mdata) in enumerate(ordered_echoes):
        my = ey + 13 + idx * 11
        if my > win.bottom - 14:
            break
        if mid in found:
            font.draw(surf, "+ " + mdata["title"], rx + 4, my, color=COL_WHITE, scale=1)
        else:
            font.draw(surf, "  ? ? ?", rx + 4, my, color=(56, 56, 66), scale=1)


def draw_main_menu(surf, sprites, menu_idx: int, has_save: bool, save_summary: str, popup: str, popup_idx: int, time_ms: int, completed_once: bool):
    """Atmospheric dark pixelated MUFFLED title screen anchored around the Lamppost-Man & skinny blue Loom."""
    font = get_font()
    surf.fill((4, 4, 7))

    # Sparse cold ash motes drifting in pitch black
    for i in range(24):
        px = int((i * 53 + time_ms * 0.006 * (1 + i % 3)) % INTERNAL_W)
        py = int((i * 37 + math.sin(time_ms * 0.001 + i) * 12) % INTERNAL_H)
        col = (96, 124, 218) if (not completed_once and i % 5 == 0) else (48, 48, 56)
        surf.fill(col, (px, py, 2, 2))

    # Dim flickering light pool around the pixelated Lamppost-Man on the dark horizon line!
    pygame.draw.line(surf, (34, 34, 42), (56, 134), (424, 134), 1)
    dim_halo = pygame.Surface((130, 88), pygame.SRCALPHA)
    flicker = 28 if (time_ms // 520) % 5 != 0 else 18
    pygame.draw.ellipse(dim_halo, (150, 148, 136, flicker), (10, 8, 110, 74))
    pygame.draw.ellipse(dim_halo, (186, 182, 168, flicker), (34, 20, 62, 46))
    surf.blit(dim_halo, (194, 72))

    lp = sprites.props["lamppost_bench"][(time_ms // 520) % 2]
    surf.blit(lp, (232, 91))
    loom_stage = 4 if completed_once else 0
    surf.blit(sprites.loom[loom_stage]["right"][0], (192, 102))

    # Crisp MUFFLED title banner
    logo = sprites.title_logo
    surf.blit(logo, (INTERNAL_W // 2 - logo.get_width() // 2, 18))
    sub = "They remember everything now." if completed_once else "What is left when you give everything away?"
    font.draw(surf, sub, INTERNAL_W // 2, 78, color=COL_GRAY, scale=1, center_x=True)

    options = ["NEW GAME", "CONTINUE", "CONTROLS", "QUIT"]
    for i, opt in enumerate(options):
        y = 148 + i * 22
        disabled = (i == 1 and not has_save)
        sel = (i == menu_idx and popup is None)
        col = (64, 64, 74) if disabled else ((136, 162, 246) if (sel and not completed_once) else (COL_WHITE if sel else (186, 184, 192)))
        if sel:
            soul = sprites.souls[loom_stage]
            surf.blit(soul, (INTERNAL_W // 2 - 58, y - 1))
        font.draw(surf, opt, INTERNAL_W // 2, y, color=col, scale=1, center_x=True)

    if has_save and save_summary:
        font.draw(surf, save_summary, INTERNAL_W // 2, 246, color=COL_GRAY, scale=1, center_x=True)
    font.draw(surf, "[ENTER/Z] Select   [F11] Fullscreen", INTERNAL_W // 2, 258, color=(78, 78, 90), scale=1, center_x=True)

    # Popups (overwrite save warning / controls sheet)
    if popup == "OVERWRITE":
        r = pygame.Rect(68, 74, INTERNAL_W - 136, 118)
        pygame.draw.rect(surf, COL_BLACK, r)
        pygame.draw.rect(surf, COL_WHITE, r, 2)
        font.draw(surf, "Starting a New Game will erase\nyour existing save file.\nAre you sure?", r.centerx, r.y + 18, color=COL_WHITE, scale=1, center_x=True, line_spacing=4)
        for idx, lbl in enumerate(("YES, BEGIN ANEW", "NO, GO BACK")):
            oy = r.y + 74 + idx * 18
            if idx == popup_idx:
                surf.blit(sprites.souls[0], (r.centerx - 68, oy - 1))
            font.draw(surf, lbl, r.centerx, oy, color=COL_GOLD if idx == popup_idx else COL_WHITE, scale=1, center_x=True)
    elif popup == "CONTROLS":
        r = pygame.Rect(52, 46, INTERNAL_W - 104, 176)
        pygame.draw.rect(surf, COL_BLACK, r)
        pygame.draw.rect(surf, COL_WHITE, r, 2)
        font.draw(surf, "CONTROLS", r.centerx, r.y + 12, color=COL_GOLD, scale=1, center_x=True)
        lines = [
            "WASD / Arrows       Move Loom & Battle SOUL",
            "J / Space / Click   Overworld Blade Slash",
            "Shift / K           Quick Dash (uses Stamina)",
            "E / Z / Enter       Interact / Talk / Confirm",
            "X / Backspace       Skip text / Focus in Battle",
            "1 - 5 / Scroll      Select Item (F / R-Click Use)",
            "Tab / I             Open Memory Ledger & Pack",
            "Esc                 Pause Menu & Volume",
            "F11 / F10           Fullscreen / Window Scale",
        ]
        for idx, line in enumerate(lines):
            font.draw(surf, line, r.x + 16, r.y + 32 + idx * 13, color=COL_WHITE, scale=1)
        font.draw(surf, "Press [ENTER] or [ESC] to close", r.centerx, r.bottom - 18, color=COL_GRAY, scale=1, center_x=True)


def draw_pause_menu(surf, sprites, pause_idx: int, save_data: dict, dev_mode: bool = False):
    font = get_font()
    ov = pygame.Surface((INTERNAL_W, INTERNAL_H), pygame.SRCALPHA)
    ov.fill((0, 0, 0, 175))
    surf.blit(ov, (0, 0))

    r = pygame.Rect(80, 34, INTERNAL_W - 160, 202)
    pygame.draw.rect(surf, COL_BLACK, r)
    pygame.draw.rect(surf, COL_WHITE, r, 2)
    font.draw(surf, "PAUSED", r.centerx, r.y + 10, color=COL_WHITE, scale=2, center_x=True)

    rows = [
        ("RESUME", None),
        ("MASTER VOL", save_data.get("master_volume", 0.85)),
        ("MUSIC VOL", save_data.get("music_volume", 0.80)),
        ("SFX VOL", save_data.get("sfx_volume", 0.90)),
        ("TOGGLE FULLSCREEN", None),
        (f"DEV MODE (CAN'T DIE): {'ON' if dev_mode else 'OFF'}", None),
        ("SAVE & TITLE SCREEN", None),
    ]
    fade_stage = min(4, len(save_data.get("cleared_regions", [])))
    for i, (lbl, val) in enumerate(rows):
        y = r.y + 38 + i * 20
        sel = (i == pause_idx)
        if sel:
            surf.blit(sprites.souls[fade_stage], (r.x + 18, y - 1))
        col = COL_GOLD if sel else (COL_CYAN if (i == 5 and dev_mode) else COL_WHITE)
        font.draw(surf, lbl, r.x + 34, y, color=col, scale=1)
        if val is not None:
            bx = r.x + 148
            bw = 112
            pygame.draw.rect(surf, COL_DARK_GRAY, (bx, y + 2, bw, 6))
            pygame.draw.rect(surf, COL_GOLD if sel else COL_WHITE, (bx, y + 2, int(bw * val), 6))
            pygame.draw.rect(surf, COL_WHITE, (bx, y + 2, bw, 6), 1)
    font.draw(surf, "[LEFT/RIGHT] Vol   [F9] Dev Mode   [ESC] Resume", r.centerx, r.bottom - 14, color=COL_GRAY, scale=1, center_x=True)


def draw_game_over(surf, sprites, go_idx: int, fade_stage: int, time_ms: int):
    font = get_font()
    surf.fill(COL_BLACK)
    font.draw(surf, "SILENCED", INTERNAL_W // 2, 48, color=COL_WHITE, scale=3, center_x=True)
    soul = pygame.transform.scale(sprites.souls[fade_stage], (24, 20))
    # Subtle trembling cracked soul
    sx = INTERNAL_W // 2 - 12 + (1 if (time_ms // 120) % 2 else -1)
    surf.blit(soul, (sx, 94))
    pygame.draw.line(surf, COL_BLACK, (sx + 10, 96), (sx + 14, 112), 2)

    quote = (
        "Their colors are still waiting in the dark.\nStand back up."
        if fade_stage < 3
        else "You have come too far to stop now.\nRise once more."
    )
    font.draw(surf, quote, INTERNAL_W // 2, 128, color=COL_GRAY, scale=1, center_x=True, line_spacing=4)

    for i, lbl in enumerate(("RETRY FROM LAST LANTERN", "RETURN TO TITLE")):
        y = 182 + i * 22
        if i == go_idx:
            surf.blit(sprites.souls[fade_stage], (INTERNAL_W // 2 - 88, y - 1))
        font.draw(surf, lbl, INTERNAL_W // 2, y, color=COL_GOLD if i == go_idx else COL_WHITE, scale=1, center_x=True)
