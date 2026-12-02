#!/usr/bin/env python3
"""MUFFLED — Standalone Boss Rush & Ending Showcase.

Play every boss opening monologue, boss fight (with full OST), sacrifice cutscene,
THE STATIC finale, Final Monologue, and uninterrupted Ending Reprise sequentially
without touching main.py or your save_data.json!

Run with:
    python3 boss_rush.py
"""

import math
import os
import signal
import sys
import pygame

from muffled.config import (
    INTERNAL_W, INTERNAL_H, DEFAULT_SCALE, FPS,
    COL_BLACK, COL_WHITE, COL_GOLD, COL_GRAY, COL_DARK_GRAY, COL_CYAN,
    get_player_stats,
)
from muffled.pixel_font import get_font
from muffled.audio_manager import AudioManager
from muffled.sprites import SpriteBank
from muffled.save_system import default_save_data
from muffled.dialogue import DialogueSystem
from muffled.battle import BossBattle, BOSS_CONFIGS
from muffled.intro import IntroSequence, FinalMonologueSequence
from muffled.ui import SacrificeCutscene, draw_game_over
from main import BOSS_INTRO_MONOLOGUES


BOSS_SEQUENCE = [
    {
        "boss_id": "village",
        "label": "1. THE HOLLOW HEARTH (Ashbrook)",
        "cleared_before": [],
        "weapon": "rusty_dagger",
        "inventory": ["sweetroll", "warm_cider", "warm_cider", "glow_broth", "memory_petal"],
    },
    {
        "boss_id": "mines",
        "label": "2. THE SUNKEN CHORUS (Deepvein)",
        "cleared_before": ["village"],
        "weapon": "pickblade",
        "inventory": ["warm_cider", "glow_broth", "glow_broth", "spiced_cocoa", "memory_petal"],
    },
    {
        "boss_id": "mountains",
        "label": "3. THE SHIVERING PEAK (Frostspire)",
        "cleared_before": ["village", "mines"],
        "weapon": "frost_glaive",
        "inventory": ["glow_broth", "spiced_cocoa", "spiced_cocoa", "starlight_fig", "memory_petal"],
    },
    {
        "boss_id": "desert",
        "label": "4. THE BLINDING MIRAGE (Glassdune)",
        "cleared_before": ["village", "mines", "mountains"],
        "weapon": "sunstone_edge",
        "inventory": ["spiced_cocoa", "starlight_fig", "starlight_fig", "memory_petal", "memory_petal"],
    },
    {
        "boss_id": "final",
        "label": "5. THE STATIC (Final Boss + Ending)",
        "cleared_before": ["village", "mines", "mountains", "desert"],
        "weapon": "sunstone_edge",
        "inventory": ["starlight_fig", "starlight_fig", "memory_petal", "memory_petal", "memory_petal"],
    },
]

SECRET_BOSS_SPEC = {
    "boss_id": "broken_hearth",
    "label": "?. BROKEN HEARTH  [SECRET SUPERBOSS]",
    "cleared_before": [],
    "weapon": "sunstone_edge",
    "inventory": ["starlight_fig", "memory_petal", "memory_petal", "memory_petal", "memory_petal"],
}


class BossRushApp:
    def __init__(self, headless: bool = False):
        if headless:
            os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
            os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

        pygame.init()
        self.headless = headless
        self.running = True
        self._shut_down = False
        self.scale = DEFAULT_SCALE
        self.fullscreen = False
        self.screen = self._create_display()
        pygame.display.set_caption("MUFFLED — Boss Rush & Ending")
        self.canvas = pygame.Surface((INTERNAL_W, INTERNAL_H))
        self.clock = pygame.time.Clock()

        self.audio = AudioManager()
        self.sprites = SpriteBank()
        self.dialogue = DialogueSystem(self.audio, self.sprites)
        self.audio.set_volumes(0.85, 0.80, 0.90)
        self.audio.play_ost("02_main_menu", fade_ms=400)

        # States: "MENU", "BOSS_INTRO", "BOSS_BATTLE", "SACRIFICE", "FINAL_MONOLOGUE", "REPRISE", "GAME_OVER"
        self.state = "MENU"
        self.menu_idx = 0
        self.gameover_idx = 0

        self.stage_idx = 0
        self.active_boss_id = "village"
        self.playing_secret = False
        self.dev_mode = False
        self.boss_attempts = {}
        self.save_data = default_save_data()
        self.battle = None
        self.sacrifice = None
        self.monologue = None
        self.reprise = None

    def _create_display(self):
        if self.fullscreen:
            return pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        return pygame.display.set_mode((INTERNAL_W * self.scale, INTERNAL_H * self.scale))

    def _apply_loadout(self, spec: dict):
        d = default_save_data()
        d["cleared_regions"] = list(spec["cleared_before"])
        d["weapon"] = spec["weapon"]
        d["weapons_owned"] = [spec["weapon"]]
        d["inventory"] = list(spec["inventory"])
        stats = get_player_stats(len(d["cleared_regions"]), d["weapon"])
        d["hp"] = stats["max_hp"]
        d["stamina"] = stats["max_stamina"]
        self.save_data = d

    def _prepare_stage_loadout(self, idx: int):
        self._apply_loadout(BOSS_SEQUENCE[idx])

    def _begin_boss_spec(self, spec: dict):
        self._apply_loadout(spec)
        bid = spec["boss_id"]
        self.active_boss_id = bid
        prev_attempts = self.boss_attempts.get(bid, 0)
        can_skip = (prev_attempts >= 1)
        intro_spec = BOSS_INTRO_MONOLOGUES[bid]
        self.state = "BOSS_INTRO"
        self.dialogue.start(
            intro_spec["pages"],
            on_finish=lambda _r, b=bid, sk=can_skip: self._launch_boss_battle(b, allow_skip=sk),
            ost_override=intro_spec["ost"],
            restore_ost=False,
            chars_per_sec=32.0,
            allow_skip=can_skip,
        )

    def start_stage(self, idx: int):
        if idx >= len(BOSS_SEQUENCE):
            self._start_ending_monologue()
            return
        self.playing_secret = False
        self.stage_idx = idx
        self._begin_boss_spec(BOSS_SEQUENCE[idx])

    def start_secret_boss(self):
        self.playing_secret = True
        self._begin_boss_spec(SECRET_BOSS_SPEC)

    def _launch_boss_battle(self, boss_id: str, allow_skip: bool = False):
        self.boss_attempts[boss_id] = self.boss_attempts.get(boss_id, 0) + 1
        self.battle = BossBattle(
            boss_id, self.save_data, self.audio, self.sprites,
            allow_skip=allow_skip, dev_mode=self.dev_mode,
        )
        self.state = "BOSS_BATTLE"

    def _start_ending_monologue(self):
        self.save_data["cleared_regions"] = ["village", "mines", "mountains", "desert"]
        self.audio.stop_static_noise(150)
        self.monologue = FinalMonologueSequence(self.audio, self.sprites)
        self.state = "FINAL_MONOLOGUE"

    def _skip_to_next(self):
        """F8 convenience skip to jump cleanly to the next boss or ending."""
        self.audio.stop_static_noise(100)
        self.dialogue.active = False
        self.battle = None
        self.sacrifice = None
        if self.playing_secret:
            self.playing_secret = False
            self.state = "MENU"
            self.audio.play_ost("02_main_menu", fade_ms=400)
            return
        if self.state in ("BOSS_INTRO", "BOSS_BATTLE", "SACRIFICE", "GAME_OVER"):
            if self.stage_idx + 1 < len(BOSS_SEQUENCE):
                self.start_stage(self.stage_idx + 1)
            else:
                self._start_ending_monologue()
        elif self.state == "FINAL_MONOLOGUE":
            self.monologue = None
            self.reprise = IntroSequence(self.audio, self.sprites, reprise=True)
            self.state = "REPRISE"

    def handle_event(self, event) -> bool:
        if event.type == pygame.QUIT:
            self.running = False
            return False
        if hasattr(pygame, "WINDOWCLOSE") and event.type == pygame.WINDOWCLOSE:
            self.running = False
            return False

        if event.type == pygame.KEYDOWN:
            mods = event.mod | pygame.key.get_mods()
            if event.key == pygame.K_q and (mods & pygame.KMOD_META):
                self.running = False
                return False
            if event.key == pygame.K_F4 and (mods & pygame.KMOD_ALT):
                self.running = False
                return False
            if event.key == pygame.K_F11:
                self.fullscreen = not self.fullscreen
                self.screen = self._create_display()
                return True
            if event.key == pygame.K_F10:
                self.fullscreen = False
                self.scale = 3 if self.scale == 2 else 2
                self.screen = self._create_display()
                return True
            if event.key == pygame.K_F9:
                self.dev_mode = not self.dev_mode
                if self.battle is not None:
                    self.battle.dev_mode = self.dev_mode
                self.audio.play_sfx("blip_select", 0.75)
                return True
            if event.key == pygame.K_F8 and self.state != "MENU":
                self._skip_to_next()
                return True
            if event.key == pygame.K_ESCAPE and self.state in ("BOSS_INTRO", "BOSS_BATTLE", "SACRIFICE", "GAME_OVER"):
                self.audio.stop_static_noise(100)
                self.dialogue.active = False
                self.battle = None
                self.sacrifice = None
                self.playing_secret = False
                self.state = "MENU"
                self.audio.play_ost("02_main_menu", fade_ms=400)
                return True

        if self.state == "MENU":
            self._handle_menu_event(event)
        elif self.state == "BOSS_INTRO":
            self.dialogue.handle_event(event)
        elif self.state == "BOSS_BATTLE":
            self.battle.handle_event(event)
        elif self.state == "SACRIFICE":
            self.sacrifice.handle_event(event)
        elif self.state == "FINAL_MONOLOGUE":
            self.monologue.handle_event(event)
        elif self.state == "REPRISE":
            self.reprise.handle_event(event)
        elif self.state == "GAME_OVER":
            self._handle_gameover_event(event)
        return True

    def _menu_options(self):
        return (
            ["PLAY ALL SEQUENTIALLY (BOSS 1 -> ENDING)"]
            + [s["label"] for s in BOSS_SEQUENCE]
            + [
                SECRET_BOSS_SPEC["label"],
                "ENDING ONLY (MONOLOGUE + REPRISE)",
                f"DEV MODE (CAN'T DIE): {'ON' if self.dev_mode else 'OFF'}",
                "QUIT",
            ]
        )

    def _handle_menu_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        opts = self._menu_options()
        secret_idx = len(BOSS_SEQUENCE) + 1
        ending_idx = len(BOSS_SEQUENCE) + 2
        dev_idx = len(BOSS_SEQUENCE) + 3
        if event.key in (pygame.K_UP, pygame.K_w):
            self.menu_idx = (self.menu_idx - 1) % len(opts)
            self.audio.play_sfx("blip_move")
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.menu_idx = (self.menu_idx + 1) % len(opts)
            self.audio.play_sfx("blip_move")
        elif event.key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d) and self.menu_idx == dev_idx:
            self.dev_mode = not self.dev_mode
            self.audio.play_sfx("blip_select")
        elif event.key in (pygame.K_RETURN, pygame.K_z, pygame.K_e, pygame.K_SPACE):
            self.audio.play_sfx("blip_select")
            if self.menu_idx == 0:
                self.start_stage(0)
            elif 1 <= self.menu_idx <= len(BOSS_SEQUENCE):
                self.start_stage(self.menu_idx - 1)
            elif self.menu_idx == secret_idx:
                self.start_secret_boss()
            elif self.menu_idx == ending_idx:
                self.playing_secret = False
                self.audio.play_ost("27_final_boss_phase2", fade_ms=600, force_restart=True)
                self._start_ending_monologue()
            elif self.menu_idx == dev_idx:
                self.dev_mode = not self.dev_mode
            else:
                self.running = False

    def _handle_gameover_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
            self.gameover_idx = 1 - self.gameover_idx
            self.audio.play_sfx("blip_move")
        elif event.key in (pygame.K_RETURN, pygame.K_z, pygame.K_e, pygame.K_SPACE):
            self.audio.play_sfx("blip_select")
            if self.gameover_idx == 0:
                if self.playing_secret:
                    self.start_secret_boss()
                else:
                    self.start_stage(self.stage_idx)
            else:
                self.playing_secret = False
                self.state = "MENU"
                self.audio.play_ost("02_main_menu", fade_ms=400)

    def update(self, dt: float):
        if self.state == "BOSS_INTRO":
            self.dialogue.update(dt)
        elif self.state == "BOSS_BATTLE":
            self.battle.update(dt, pygame.key.get_pressed())
            if self.battle.result == "victory":
                bid = self.battle.boss_id
                self.battle = None
                old_stage = len(self.save_data["cleared_regions"])
                if bid != "broken_hearth" and bid not in self.save_data["cleared_regions"]:
                    self.save_data["cleared_regions"].append(bid)
                new_stage = len(self.save_data["cleared_regions"])
                self.sacrifice = SacrificeCutscene(bid, old_stage, new_stage, self.audio, self.sprites)
                self.state = "SACRIFICE"
            elif self.battle.result == "defeat":
                self.battle = None
                self.audio.stop_static_noise(150)
                self.audio.play_ost("29_game_over", fade_ms=500, force_restart=True)
                self.gameover_idx = 0
                self.state = "GAME_OVER"
            elif self.battle.result == "give_up":
                self.battle = None
                self._start_ending_monologue()
        elif self.state == "SACRIFICE":
            self.sacrifice.update(dt)
            if self.sacrifice.done:
                self.sacrifice = None
                if self.playing_secret:
                    self.playing_secret = False
                    self.state = "MENU"
                    self.audio.play_ost("02_main_menu", fade_ms=400)
                else:
                    self.start_stage(self.stage_idx + 1)
        elif self.state == "FINAL_MONOLOGUE":
            self.monologue.update(dt)
            if self.monologue.done:
                self.monologue = None
                self.reprise = IntroSequence(self.audio, self.sprites, reprise=True)
                self.state = "REPRISE"
        elif self.state == "REPRISE":
            self.reprise.update(dt)
            if self.reprise.force_quit:
                if not self.headless:
                    self.running = False

    def _draw_menu(self, surf: pygame.Surface, time_ms: int):
        font = get_font()
        surf.fill((6, 6, 10))
        font.draw(surf, "MUFFLED — BOSS RUSH", INTERNAL_W // 2, 12, color=COL_WHITE, scale=2, center_x=True)
        font.draw(surf, "Boss Intros, Battles & Ending Showcase (never touches your save)", INTERNAL_W // 2, 33, color=COL_GRAY, scale=1, center_x=True)
        pygame.draw.line(surf, COL_DARK_GRAY, (36, 45), (INTERNAL_W - 36, 45))

        opts = self._menu_options()
        secret_idx = len(BOSS_SEQUENCE) + 1
        dev_idx = len(BOSS_SEQUENCE) + 3
        for i, lbl in enumerate(opts):
            y = 54 + i * 19
            sel = (i == self.menu_idx)
            if sel:
                stage = min(4, max(0, i - 1)) if 1 <= i <= len(BOSS_SEQUENCE) else 0
                surf.blit(self.sprites.souls[stage], (50, y - 1))
            if sel:
                col = COL_GOLD
            elif i == secret_idx:
                col = (232, 76, 72)
            elif i == dev_idx and self.dev_mode:
                col = COL_CYAN
            elif i == 0:
                col = COL_WHITE
            else:
                col = (186, 184, 194)
            font.draw(surf, lbl, 68, y, color=col, scale=1)

        font.draw(surf, "[ENTER] Start  [F9] Dev Mode  [F8] Next  [ESC] Menu  [F11] Fullscreen", INTERNAL_W // 2, INTERNAL_H - 14, color=(92, 92, 106), scale=1, center_x=True)

    def _draw_broken_hearth_preview(self, surf: pygame.Surface, cx: int, cy: int, time_ms: int):
        """Render the live constantly moving multi-part Broken Hearth during its intro monologue."""
        parts = self.sprites.broken_hearth_parts
        t = time_ms * 0.001
        tick_kick = 2 if (int(t * 4.2) % 2 == 0) else 0
        j_x = int(math.sin(t * 20.0) * 1.5)
        j_y = int(math.sin(t * 3.6) * 3.0) - tick_kick

        g_l = pygame.transform.rotate(parts["gear"], (t * 145.0) % 360)
        g_r = pygame.transform.rotate(parts["gear"], (-t * 165.0) % 360)
        surf.blit(g_l, (cx - 48 + j_x - g_l.get_width() // 2, cy - 22 + j_y - g_l.get_height() // 2))
        surf.blit(g_r, (cx + 48 + j_x - g_r.get_width() // 2, cy - 22 + j_y - g_r.get_height() // 2))

        bell_base = parts["bell"]
        for side in (-1, 1):
            ax, ay = cx + side * 44 + j_x, cy - 22 + j_y
            swing = math.sin(t * 4.4 + (0.0 if side < 0 else 1.6)) * 0.55
            bx = int(cx + side * 74 + math.sin(swing) * 14 + j_x)
            by = int(cy + 4 + math.cos(t * 8.8 + side) * 5.0 + j_y)
            for ci in range(5):
                f_c = ci / 4.0
                pygame.draw.circle(surf, (186, 152, 92), (int(ax + (bx - ax) * f_c), int(ay + (by - 12 - ay) * f_c)), 2, 1)
            rb = pygame.transform.rotate(bell_base, math.degrees(-swing) * 0.75)
            surf.blit(rb, (bx - rb.get_width() // 2, by - rb.get_height() // 2))

        hull = parts["hull"][(time_ms // 180) % len(parts["hull"])]
        hx, hy = cx - hull.get_width() // 2 + j_x, cy - hull.get_height() // 2 + j_y
        surf.blit(hull, (hx, hy))

        dx, dy = hx + 72, hy + 48
        for ang, ln, col, w in (
            (-t * 0.85, 11, (238, 224, 186), 2),
            (int(t * 2.5) * 0.42 - math.pi * 0.5, 16, (250, 248, 242), 2),
            (t * 5.6 - math.pi * 0.5, 19, (242, 48, 54), 1),
        ):
            pygame.draw.line(surf, col, (dx, dy), (int(dx + math.cos(ang) * ln), int(dy + math.sin(ang) * ln)), w)
        pygame.draw.circle(surf, (255, 232, 168), (dx, dy), 3)

        jaw = parts["jaw"]
        surf.blit(jaw, (dx - jaw.get_width() // 2, hy + 74 + int(abs(math.sin(t * 9.5)) * 7)))

    def _draw_boss_intro_backdrop(self, surf: pygame.Surface, time_ms: int):
        font = get_font()
        bid = self.active_boss_id
        cfg = BOSS_CONFIGS[bid]
        fade_stage = min(4, len(self.save_data["cleared_regions"]))
        surf.fill((16, 6, 8) if bid == "broken_hearth" else COL_BLACK)

        if bid == "broken_hearth":
            self._draw_broken_hearth_preview(surf, INTERNAL_W // 2, 82, time_ms)
        else:
            bob = int(math.sin(time_ms * 0.003) * 4)
            b_entry = self.sprites.bosses[bid]
            raw_spr = b_entry[(time_ms // 340) % len(b_entry)] if isinstance(b_entry, list) else b_entry
            bspr = raw_spr.copy()
            bspr.set_alpha(215)
            surf.blit(bspr, (INTERNAL_W // 2 - bspr.get_width() // 2, 34 + bob))

        font.draw(surf, cfg["name"], INTERNAL_W // 2, 10, color=(248, 198, 134) if bid == "broken_hearth" else COL_WHITE, scale=1, center_x=True)
        font.draw(surf, cfg["subtitle"], INTERNAL_W // 2, 21, color=COL_GRAY, scale=1, center_x=True)
        font.draw(surf, "[F8] Skip  [ESC] Menu", INTERNAL_W - 134, 6, color=(68, 68, 80), scale=1)
        if self.dev_mode:
            font.draw(surf, "DEV: ON", INTERNAL_W - 50, 17, color=COL_CYAN, scale=1)

        self.dialogue.draw(surf, time_ms, fade_stage=fade_stage)

    def render_frame(self, time_ms: int):
        if self.state == "MENU":
            self._draw_menu(self.canvas, time_ms)
        elif self.state == "BOSS_INTRO":
            self._draw_boss_intro_backdrop(self.canvas, time_ms)
        elif self.state == "BOSS_BATTLE":
            self.battle.draw(self.canvas, time_ms)
            get_font().draw(self.canvas, "[F8] Next  [ESC] Menu", INTERNAL_W - 136, 4, color=(68, 68, 80), scale=1)
        elif self.state == "SACRIFICE":
            self.sacrifice.draw(self.canvas, time_ms)
        elif self.state == "FINAL_MONOLOGUE":
            self.monologue.draw(self.canvas, time_ms)
        elif self.state == "REPRISE":
            self.reprise.draw(self.canvas, time_ms)
        elif self.state == "GAME_OVER":
            draw_game_over(self.canvas, self.sprites, self.gameover_idx, min(4, len(self.save_data["cleared_regions"])), time_ms)

        sw, sh = self.screen.get_size()
        scale = min(sw / INTERNAL_W, sh / INTERNAL_H)
        dw = max(1, int(INTERNAL_W * scale))
        dh = max(1, int(INTERNAL_H * scale))
        self.screen.fill((0, 0, 0))
        scaled = pygame.transform.scale(self.canvas, (dw, dh))
        self.screen.blit(scaled, ((sw - dw) // 2, (sh - dh) // 2))
        pygame.display.flip()

    def shutdown(self):
        if self._shut_down:
            return
        self._shut_down = True
        try:
            self.audio.shutdown()
        except Exception:
            pass
        self.sprites = None
        self.canvas = None
        self.screen = None
        try:
            pygame.event.clear()
            pygame.display.quit()
            pygame.quit()
        except Exception:
            pass

    def run(self):
        self.running = True
        if not self.headless:
            def _sig(_s, _f):
                self.running = False
            for sig in (signal.SIGINT, signal.SIGTERM):
                try:
                    signal.signal(sig, _sig)
                except (ValueError, OSError):
                    pass
        try:
            while self.running:
                dt = min(0.05, self.clock.tick(FPS) / 1000.0)
                time_ms = pygame.time.get_ticks()
                for event in pygame.event.get():
                    if not self.handle_event(event):
                        self.running = False
                        break
                if not self.running:
                    break
                self.update(dt)
                if not self.running:
                    break
                self.render_frame(time_ms)
        except KeyboardInterrupt:
            pass
        finally:
            self.shutdown()
        if not self.headless:
            sys.stdout.flush()
            sys.stderr.flush()
            os._exit(0)


def main():
    app = BossRushApp(headless=False)
    app.run()


if __name__ == "__main__":
    main()
