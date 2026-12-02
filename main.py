#!/usr/bin/env python3
"""MUFFLED — Main Game Entry Point & Core State Machine.

Run with:
    python3 main.py
"""

import math
import os
import random
import signal
import sys
import pygame

from muffled.config import (
    INTERNAL_W, INTERNAL_H, DEFAULT_SCALE, FPS, TILE_SIZE,
    COL_BLACK, COL_WHITE, COL_GOLD, COL_GRAY, COL_RED, COL_CYAN,
    DUNGEON_REGIONS, REGION_TITLES, ITEMS, WEAPONS, get_player_stats,
)
from muffled.pixel_font import get_font
from muffled.audio_manager import AudioManager, write_default_ost_manifest
from muffled.sprites import SpriteBank, REGION_PALETTES, generate_tv_static_surface
from muffled.save_system import default_save_data, save_exists, save_game, load_game, delete_save
from muffled.dialogue import DialogueSystem
from muffled.entities import (
    Player, ScourerEnemy, OverworldProjectile, Particle, FloatingText,
    move_rect_with_collisions,
)
from muffled.world_data import build_world, MEMORY_ECHOES
from muffled.battle import BossBattle
from muffled.intro import IntroSequence, FinalMonologueSequence
from muffled.ui import (
    SacrificeCutscene, draw_overworld_hud, draw_journal_overlay,
    draw_main_menu, draw_pause_menu, draw_game_over,
)


SAVE_LANTERN_LINES = [
    "Still warm.",
    "Dimmer.",
    "Cold.",
    "...",
    "",
]

# Pre-boss opening monologues (each plays its assigned Boss Opening OST right before battle!)
# Edit any pre-boss dialogue lines directly here — used by BOTH main.py and boss_rush.py.
BOSS_INTRO_MONOLOGUES = {
    "village": {
        "ost": "31_boss_intro_village",
        "pages": [
            {"speaker": "THE HOLLOW HEARTH", "voice": "voice_boss",
             "text": "The bell swings once. No rope on it."},
            {"speaker": "THE HOLLOW HEARTH", "voice": "voice_boss",
             "text": "Every chimney below is cold. Every shutter bolted from inside."},
            {"speaker": "THE HOLLOW HEARTH", "voice": "voice_boss",
             "text": "Behind the grate, a gear clicks backward one tooth."},
            {"speaker": "THE HOLLOW HEARTH", "voice": "voice_boss",
             "text": "Then the furnace doors swing open."},
        ],
    },
    "broken_hearth": {
        "ost": "31_boss_intro_village",
        "pages": [
            {"speaker": "BROKEN HEARTH", "voice": "voice_boss",
             "text": "Something snaps inside the brick. Hard."},
            {"speaker": "BROKEN HEARTH", "voice": "voice_boss",
             "text": "Both bells slam out sideways on rusted chains, beating completely out of time."},
            {"speaker": "BROKEN HEARTH", "voice": "voice_boss",
             "text": "The clock hands spin past twelve until the face splits down the middle."},
            {"speaker": "BROKEN HEARTH", "voice": "voice_boss",
             "text": "It doesn't know how to stop anymore."},
        ],
    },
    "mines": {
        "ost": "32_boss_intro_mines",
        "pages": [
            {"speaker": "THE SUNKEN CHORUS", "voice": "voice_boss",
             "text": "Six dead lamps snap on down the shaft."},
            {"speaker": "THE SUNKEN CHORUS", "voice": "voice_boss",
             "text": "Wet cables haul an empty iron cage up out of black water."},
            {"speaker": "THE SUNKEN CHORUS", "voice": "voice_boss",
             "text": "Quartz inside the frame starts humming low enough to rattle your teeth."},
            {"speaker": "THE SUNKEN CHORUS", "voice": "voice_boss",
             "text": "The gate drops shut behind you."},
        ],
    },
    "mountains": {
        "ost": "33_boss_intro_mountains",
        "pages": [
            {"speaker": "THE SHIVERING PEAK", "voice": "voice_boss",
             "text": "The wind dies flat."},
            {"speaker": "THE SHIVERING PEAK", "voice": "voice_boss",
             "text": "Half-buried cloth knots rattle on the iron spikes behind you."},
            {"speaker": "THE SHIVERING PEAK", "voice": "voice_boss",
             "text": "A stone ridge marker stands at the crest, vanes caked solid with rime."},
            {"speaker": "THE SHIVERING PEAK", "voice": "voice_boss",
             "text": "The compass inside its chest spins once and locks north."},
        ],
    },
    "desert": {
        "ost": "34_boss_intro_desert",
        "pages": [
            {"speaker": "THE BLINDING MIRAGE", "voice": "voice_boss",
             "text": "The horizon washes out completely."},
            {"speaker": "THE BLINDING MIRAGE", "voice": "voice_boss",
             "text": "Brass rings grind into place overhead. Your shadow drops straight under your boots."},
            {"speaker": "THE BLINDING MIRAGE", "voice": "voice_boss",
             "text": "In the center sits a cracked black mirror, tilted down at the sand."},
            {"speaker": "THE BLINDING MIRAGE", "voice": "voice_boss",
             "text": "The shutter clicks open."},
        ],
    },
    "final": {
        "ost": "25_static_threshold",
        "pages": [
            {"speaker": "THE STATIC", "voice": "voice_boss",
             "text": "Behind you, every town is loud again."},
            {"speaker": "THE STATIC", "voice": "voice_boss",
             "text": "Ovens lit. Lanterns moving. People shouting names they forgot they knew."},
            {"speaker": "THE STATIC", "voice": "voice_boss",
             "text": "And here you are. Black and white."},
            {"speaker": "THE STATIC", "voice": "voice_boss",
             "text": "Go on. Show me what's left."},
        ],
    },
}

FIGHTER_NPC_SPRITES = {"bram", "soren", "ellis", "miner", "climber", "nomad"}
NPC_DEATH_LINES = (
    "ghk...", "please—", "stop...", "why...", "no—", "kghk...", "wait...", "ahh—",
)


class MuffledGame:
    def __init__(self, headless: bool = False):
        if headless:
            os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
            os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

        pygame.init()
        write_default_ost_manifest()

        self.headless = headless
        self.running = True
        self._shut_down = False
        self.scale = DEFAULT_SCALE
        self.fullscreen = False
        self.screen = self._create_display()
        pygame.display.set_caption("MUFFLED")
        self.canvas = pygame.Surface((INTERNAL_W, INTERNAL_H))
        self.clock = pygame.time.Clock()

        self.audio = AudioManager()
        self.sprites = SpriteBank()
        self.dialogue = DialogueSystem(self.audio, self.sprites)
        self.world = build_world()

        # High-level game state:
        # "MAIN_MENU", "INTRO", "OVERWORLD", "BOSS_BATTLE", "SACRIFICE",
        # "FINAL_MONOLOGUE", "REPRISE", "PAUSE", "JOURNAL", "GAME_OVER"
        self.state = "MAIN_MENU"
        self.save_data = load_game() if save_exists() else default_save_data()
        self.audio.set_volumes(
            self.save_data.get("master_volume", 0.85),
            self.save_data.get("music_volume", 0.80),
            self.save_data.get("sfx_volume", 0.90),
        )
        self.audio.play_ost("02_main_menu", fade_ms=500)

        # Menu cursors
        self.menu_idx = 0
        self.menu_popup = None
        self.menu_popup_idx = 1
        self.pause_idx = 0
        self.journal_idx = 0
        self.gameover_idx = 0

        # Active sequences
        self.intro_seq = None
        self.battle = None
        self.sacrifice = None
        self.monologue = None

        # Overworld state
        self.room_id = "out_01_horizon"
        self.room = self.world[self.room_id]
        self.player = Player(96, 192)
        self.cam_x = 0.0
        self.cam_y = 0.0
        self.enemies = []
        self.projectiles = []
        self.particles = []
        self.float_texts = []
        self.ambient_parts = []
        self.npc_hp = {}
        self.npc_max_hp = {}
        self.npc_flash = {}
        self.npc_state = {}
        self.lp_aggro = {}
        self.dev_mode = False
        self.selected_slot = 0
        self.hotbar_label = ""
        self.hotbar_label_timer = 0.0
        self.spawn_lp_seen = False
        self.puzzle_seq = []
        self.puzzle_lit = set()
        self.ambush_active = False
        self.hitstop = 0.0
        self.screen_shake = 0.0
        self.portal_cooldown = 0.0
        self.transition_alpha = 0.0
        self.transition_target = None  # (room_id, tx, ty)
        self.banner_text = ""
        self.banner_timer = 0.0
        self.last_region = None
        self.wind_timer = 0.0
        self.wind_active = False
        self.boss_spawned_in_room = False

    def _create_display(self):
        if self.fullscreen:
            return pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        return pygame.display.set_mode((INTERNAL_W * self.scale, INTERNAL_H * self.scale))

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        self.screen = self._create_display()

    def cycle_scale(self):
        if self.fullscreen:
            self.fullscreen = False
        self.scale = 3 if self.scale == 2 else 2
        self.screen = self._create_display()

    def _is_room_restored(self, room) -> bool:
        if room.get("force_muffled"):
            return False
        reg = room["region"]
        if reg == "outskirts":
            return len(self.save_data["cleared_regions"]) >= 4
        return reg in self.save_data["cleared_regions"]

    def _save_summary_text(self) -> str:
        if not save_exists():
            return ""
        d = load_game()
        mins = int(d.get("playtime_sec", 0) // 60)
        secs = int(d.get("playtime_sec", 0) % 60)
        cleared = len(d.get("cleared_regions", []))
        rm = self.world.get(d.get("room_id", "out_01_horizon"), self.world["out_01_horizon"])
        reg_name = "THE BEGINNING" if (rm["region"] == "outskirts" and cleared >= 4) else rm["name"]
        return f"Save: {reg_name}  |  Sites Restored: {cleared}/4  |  {mins:02d}:{secs:02d}"

    def _is_npc_dead(self, npc: dict) -> bool:
        if npc.get("id") == "lp_spawn" and self.save_data.get("flags", {}).get("first_lamppost_crunched"):
            return True
        killed = self.save_data.get("killed_npcs", [])
        if npc.get("id") in killed:
            return True
        ck = npc.get("character_key")
        if ck and ck in killed:
            return True
        return False

    def _total_kills(self) -> int:
        """Total entities killed (Static Manifestations + unique NPCs/Lamppost-Men)."""
        scourers = int(self.save_data.get("scourers_cleared", 0))
        killed_list = self.save_data.get("killed_npcs", [])
        unique_npc_ids = sum(1 for k in killed_list if "_" in k)
        npc_kills = max(int(self.save_data.get("npc_kills", 0)), unique_npc_ids)
        return scourers + npc_kills

    def _npc_pos(self, npc: dict):
        nid = npc["id"]
        if self._is_npc_dead(npc):
            saved = self.save_data.get("killed_npc_pos", {}).get(nid)
            if saved:
                return float(saved[0]), float(saved[1])
            return float(npc["pos"][0]), float(npc["pos"][1])
        st = self.npc_state.get(nid)
        if st:
            return st["x"], st["y"]
        return float(npc["pos"][0]), float(npc["pos"][1])

    def _damage_player(self, amount: int, src_x: float, src_y: float) -> bool:
        """Unified overworld damage handler respecting Dev Mode (can't die!)."""
        if self.player.invuln > 0:
            return False
        if self.dev_mode:
            self.player.invuln = 0.55
            self.player.hurt_flash = 0.14
            self.screen_shake = 0.08
            self.audio.play_sfx("graze", 0.55)
            self.float_texts.append(FloatingText(self.player.x, self.player.y - 16, "DEV", COL_CYAN, 0.55))
            return False
        if self.player.take_damage(amount, src_x, src_y, self.save_data, self.audio):
            self.screen_shake = 0.16
            self.float_texts.append(FloatingText(self.player.x, self.player.y - 16, f"-{int(amount)}", COL_RED))
            if self.save_data["hp"] <= 0:
                self._trigger_game_over()
                return True
        return False

    def _get_npc_lines(self, npc: dict, restored: bool):
        # At 15+ total kills, people become wary and refuse to speak to you!
        if self._total_kills() >= 15 and not npc.get("unkillable"):
            return [{"text": "...", "voice": "voice_hollow"}]
        if restored:
            alt = npc.get("restored_lines_if_killed")
            if alt:
                killed = self.save_data.get("killed_npcs", [])
                for req_k, lines in alt.items():
                    if req_k in killed:
                        return lines
            return npc.get("restored_lines", [])
        if npc.get("muffled_lines_if_any_killed") and self.save_data.get("killed_npcs"):
            return npc["muffled_lines_if_any_killed"]
        return npc.get("muffled_lines", [])

    def _get_npc_ost(self, npc: dict, restored: bool):
        # Never play friendly/playful character themes once people fear you!
        if self._total_kills() >= 15:
            return None
        if restored:
            alt = npc.get("restored_lines_if_killed")
            if alt:
                killed = self.save_data.get("killed_npcs", [])
                for req_k in alt:
                    if req_k in killed:
                        return None  # Never play cheerful theme over bereaved dialogue!
            return npc.get("ost_restored")
        return npc.get("ost_muffled")

    def _can_kill_npc(self, npc: dict, restored: bool) -> bool:
        """Rule A & B: ONLY living, killable NPCs that talk can be killed!"""
        if npc.get("unkillable") or self._is_npc_dead(npc):
            return False
        return bool(self._get_npc_lines(npc, restored))

    def _hit_talking_npc(self, npc: dict, restored: bool, is_lamppost: bool = False):
        nid = npc["id"]
        stats = get_player_stats(len(self.save_data["cleared_regions"]), self.save_data["weapon"])
        dmg = stats["attack"]  # 17 at start -> 50 HP is an exact 3-shot!
        if nid not in self.npc_hp:
            max_hp = 50
            self.npc_max_hp[nid] = max_hp
            self.npc_hp[nid] = max_hp
        self.npc_hp[nid] = max(0, self.npc_hp[nid] - dmg)
        self.npc_flash[nid] = 0.16
        nx, ny = (float(npc["pos"][0]), float(npc["pos"][1])) if is_lamppost else self._npc_pos(npc)
        self.hitstop = 0.05
        self.screen_shake = 0.14

        # Trigger NPC self-defense / flee AI on hit!
        if is_lamppost:
            self.lp_aggro[nid] = {"aggro": True, "attack_cd": 0.45, "telegraph": 0.0}
        elif nid in self.npc_state:
            st = self.npc_state[nid]
            st["aggro"] = True
            ang = math.atan2(ny - self.player.y, nx - self.player.x)
            st["kb_vx"] = math.cos(ang) * 145.0
            st["kb_vy"] = math.sin(ang) * 145.0

        # Dark crimson blood burst
        for _ in range(14 if self.npc_hp[nid] > 0 else 24):
            a = random.uniform(0, math.tau)
            spd = random.uniform(28, 112)
            col = random.choice([(168, 16, 22), (118, 10, 16), (214, 24, 30), (20, 16, 20)])
            self.particles.append(Particle(nx, ny, math.cos(a) * spd, math.sin(a) * spd, col, random.uniform(0.28, 0.65), random.choice([2, 3])))

        if self.npc_hp[nid] <= 0:
            self.audio.play_sfx("player_hit", 0.92)
            self.npc_hp.pop(nid, None)
            self.npc_max_hp.pop(nid, None)
            self.lp_aggro.pop(nid, None)
            killed = self.save_data.setdefault("killed_npcs", [])
            if nid not in killed:
                killed.append(nid)
                self.save_data["npc_kills"] = int(self.save_data.get("npc_kills", 0)) + 1
            ck = npc.get("character_key")
            if ck and ck not in killed:
                killed.append(ck)
            if not is_lamppost:
                self.save_data.setdefault("killed_npc_pos", {})[nid] = [int(nx), int(ny)]
            save_game(self.save_data)
            # Small ~1-in-15 chance for a final death grunt / line!
            if random.random() < (1.0 / 15.0):
                self.audio.play_sfx("voice_hollow", 0.72)
                self.float_texts.append(FloatingText(nx, ny - 24, random.choice(NPC_DEATH_LINES), (226, 66, 72), 1.25))
        else:
            self.audio.play_sfx("slash_hit", 0.85)
            self.float_texts.append(FloatingText(nx, ny - 22, f"-{dmg}", (230, 62, 68), 0.7))

    def _move_npc_away(self, st: dict, speed: float, dt: float, grid, gates_open: bool):
        """Run away from Loom, steering perpendicularly around obstacles if blocked against a wall."""
        dx = st["x"] - self.player.x
        dy = st["y"] - self.player.y
        dist = max(1.0, math.hypot(dx, dy))
        ux, uy = dx / dist, dy / dist
        ox, oy = st["x"], st["y"]
        nx, ny = move_rect_with_collisions(ox, oy, ux * speed * dt, uy * speed * dt, 7.0, 7.0, grid, gates_open)
        if math.hypot(nx - ox, ny - oy) < speed * dt * 0.25:
            # Blocked against wall/corner: slide along perpendicular escape axis!
            side = st.get("strafe_dir", 1)
            px, py = -uy * side, ux * side
            nx2, ny2 = move_rect_with_collisions(ox, oy, px * speed * dt, py * speed * dt, 7.0, 7.0, grid, gates_open)
            if math.hypot(nx2 - ox, ny2 - oy) < speed * dt * 0.20:
                st["strafe_dir"] = -side
                nx2, ny2 = move_rect_with_collisions(ox, oy, -px * speed * dt, -py * speed * dt, 7.0, 7.0, grid, gates_open)
            nx, ny = nx2, ny2
        st["x"], st["y"] = nx, ny

    def _update_npc_ai(self, dt: float, gates_open: bool) -> bool:
        """Update living NPC survival AI (flee / fight back on hit + wariness at 15 & fleeing on sight at 25 kills)."""
        total_kills = self._total_kills()
        grid = self.room["grid"]

        for npc in self.room.get("npcs", []):
            nid = npc["id"]
            if self._is_npc_dead(npc) or nid not in self.npc_state:
                continue
            st = self.npc_state[nid]

            # Decay knockback velocity smoothly
            if abs(st["kb_vx"]) > 2.0 or abs(st["kb_vy"]) > 2.0:
                st["x"], st["y"] = move_rect_with_collisions(
                    st["x"], st["y"], st["kb_vx"] * dt, st["kb_vy"] * dt, 7.0, 7.0, grid, gates_open,
                )
                st["kb_vx"] *= max(0.0, 1.0 - 11.0 * dt)
                st["kb_vy"] *= max(0.0, 1.0 - 11.0 * dt)

            if st["attack_cd"] > 0:
                st["attack_cd"] = max(0.0, st["attack_cd"] - dt)

            dist = math.hypot(self.player.x - st["x"], self.player.y - st["y"])

            if st["aggro"]:
                if st["role"] == "fight":
                    # Fighters rush back and counter-attack with a crisp telegraphed strike!
                    if st["telegraph"] > 0:
                        st["telegraph"] = max(0.0, st["telegraph"] - dt)
                        if st["telegraph"] <= 0:
                            st["attack_cd"] = 1.05
                            if dist <= 30.0:
                                if self._damage_player(12, st["x"], st["y"]):
                                    return True
                    elif dist <= 24.0 and st["attack_cd"] <= 0:
                        st["telegraph"] = 0.26
                        self.audio.play_sfx("blip_cancel", 0.45)
                    elif dist > 18.0 and dist < 240.0:
                        ux = (self.player.x - st["x"]) / max(1.0, dist)
                        uy = (self.player.y - st["y"]) / max(1.0, dist)
                        st["x"], st["y"] = move_rect_with_collisions(
                            st["x"], st["y"], ux * 72.0 * dt, uy * 72.0 * dt, 7.0, 7.0, grid, gates_open,
                        )
                else:
                    # Panicked runners actively flee away from you!
                    if dist < 210.0:
                        self._move_npc_away(st, 86.0, dt, grid, gates_open)
            else:
                # Kill-count reputation reactions!
                if total_kills >= 25 and dist < 145.0:
                    # 25+ kills: NPCs actively run away from you on sight!
                    self._move_npc_away(st, 80.0, dt, grid, gates_open)
                elif total_kills >= 15 and dist < 64.0:
                    # 15–24 kills: NPCs grow visibly wary and edge back when you approach!
                    self._move_npc_away(st, 44.0, dt, grid, gates_open)

        # Lamppost-Men (stationary under streetlamps): if hit, defensively lash out if you stay in melee range!
        for lp in self.room.get("lamppost_men", []):
            lid = lp["id"]
            if self._is_npc_dead(lp) or lid not in self.lp_aggro:
                continue
            lst = self.lp_aggro[lid]
            if lst["attack_cd"] > 0:
                lst["attack_cd"] = max(0.0, lst["attack_cd"] - dt)
            lx, ly = lp["pos"]
            dist = math.hypot(self.player.x - lx, self.player.y - ly)
            if lst["telegraph"] > 0:
                lst["telegraph"] = max(0.0, lst["telegraph"] - dt)
                if lst["telegraph"] <= 0:
                    lst["attack_cd"] = 1.25
                    if dist <= 34.0:
                        if self._damage_player(10, lx, ly):
                            return True
            elif dist <= 28.0 and lst["attack_cd"] <= 0:
                lst["telegraph"] = 0.28
                self.audio.play_sfx("blip_cancel", 0.42)
        return False

    def enter_room(self, room_id: str, tx: float, ty: float, play_music: bool = True):
        self.room_id = room_id
        self.room = self.world[room_id]
        self.save_data["room_id"] = room_id
        self.save_data["spawn_x"] = int(tx)
        self.save_data["spawn_y"] = int(ty)

        self.player.x = float(tx)
        self.player.y = float(ty)
        self.player.slashing = False
        self.player.dashing = False
        self.player.ice_vx = 0.0
        self.player.ice_vy = 0.0
        self.portal_cooldown = 0.35

        self.projectiles = []
        self.particles = []
        self.float_texts = []
        self.npc_hp = {}
        self.npc_max_hp = {}
        self.npc_flash = {}
        self.npc_state = {}
        self.lp_aggro = {}
        for idx_n, npc in enumerate(self.room.get("npcs", [])):
            nx, ny = npc["pos"]
            role = "fight" if npc.get("sprite") in FIGHTER_NPC_SPRITES else "flee"
            self.npc_state[npc["id"]] = {
                "x": float(nx),
                "y": float(ny),
                "role": role,
                "aggro": False,
                "attack_cd": 0.0,
                "telegraph": 0.0,
                "kb_vx": 0.0,
                "kb_vy": 0.0,
                "strafe_dir": 1 if idx_n % 2 == 0 else -1,
            }
        self.spawn_lp_seen = False
        self.puzzle_seq = []
        self.puzzle_lit = set()
        self.ambush_active = False

        restored = self._is_room_restored(self.room)

        # Spawn roaming enemies ONLY if region is still muffled!
        self.enemies = []
        if not restored:
            for espec in self.room.get("enemies", []):
                ex, ey = espec["pos"]
                self.enemies.append(ScourerEnemy(espec["kind"], ex, ey))

        # Restore lit puzzle switches if already solved
        puz = self.room.get("puzzle")
        if puz and self.save_data["flags"].get(puz["flag"]):
            for sw in puz["switches"]:
                self.puzzle_lit.add(sw["id"])

        # Seed ambient particles across room
        rw = len(self.room["grid"][0]) * TILE_SIZE
        rh = len(self.room["grid"]) * TILE_SIZE
        self.ambient_parts = [
            [random.uniform(0, rw), random.uniform(0, rh), random.uniform(0.5, 1.5)]
            for _ in range(28)
        ]

        # Snap camera cleanly
        self.cam_x = max(0.0, min(max(0.0, rw - INTERNAL_W), self.player.x - INTERNAL_W * 0.5))
        self.cam_y = max(0.0, min(max(0.0, rh - INTERNAL_H), self.player.y - INTERNAL_H * 0.5))

        # Region transition banner & OST!
        reg = self.room["region"]
        all_done = len(self.save_data["cleared_regions"]) >= 4
        if reg != self.last_region or (reg == "outskirts" and all_done and self.last_region != "the_beginning"):
            self.last_region = "the_beginning" if (reg == "outskirts" and all_done) else reg
            if reg == "outskirts" and all_done:
                self.banner_text = "THE BEGINNING"
            else:
                self.banner_text = REGION_TITLES[reg][1 if restored else 0]
            self.banner_timer = 3.2

        if play_music:
            ost = self.room["ost_restored"] if restored else self.room["ost_muffled"]
            self.audio.play_ost(ost, fade_ms=650)

    def _begin_new_game(self):
        delete_save()
        self.save_data = default_save_data()
        save_game(self.save_data)
        self.intro_seq = IntroSequence(self.audio, self.sprites, reprise=False)
        self.state = "INTRO"

    def _continue_game(self):
        self.save_data = load_game()
        self.last_region = None
        self.enter_room(
            self.save_data["room_id"],
            self.save_data["spawn_x"],
            self.save_data["spawn_y"],
            play_music=True,
        )
        self.state = "OVERWORLD"

    def _select_hotbar_slot(self, slot_idx: int, allow_use_if_same: bool = False):
        """Minecraft-style hotbar slot switch with fading item tooltip at bottom-left."""
        slot_idx = slot_idx % 5
        if allow_use_if_same and slot_idx == self.selected_slot and self.hotbar_label_timer > 0.0:
            self._use_inventory_slot(slot_idx)
            return
        changed = (slot_idx != self.selected_slot)
        self.selected_slot = slot_idx
        if changed:
            self.audio.play_sfx("blip_move", 0.25)
        item_id = self.save_data["inventory"][slot_idx]
        if item_id and item_id in ITEMS:
            it = ITEMS[item_id]
            self.hotbar_label = f"{it['name']} (+{it['heal']} HP)"
            self.hotbar_label_timer = 2.6
        else:
            self.hotbar_label = ""
            self.hotbar_label_timer = 0.0

    def _use_inventory_slot(self, slot_idx: int):
        if slot_idx < 0 or slot_idx >= 5:
            return
        item_id = self.save_data["inventory"][slot_idx]
        if not item_id or item_id not in ITEMS:
            return
        stats = get_player_stats(len(self.save_data["cleared_regions"]), self.save_data["weapon"])
        if self.save_data["hp"] >= stats["max_hp"]:
            self.float_texts.append(FloatingText(self.player.x, self.player.y - 18, "HP FULL", COL_GRAY))
            return
        item = ITEMS[item_id]
        self.save_data["inventory"][slot_idx] = None
        if slot_idx == self.selected_slot:
            self.hotbar_label = ""
            self.hotbar_label_timer = 0.0
        self.save_data["hp"] = min(stats["max_hp"], int(self.save_data["hp"]) + item["heal"])
        self.audio.play_sfx("heal", 0.85)
        self.float_texts.append(FloatingText(self.player.x, self.player.y - 18, f"+{item['heal']} HP", (118, 226, 138)))

    def _give_item_to_player(self, item_id: str) -> bool:
        for i in range(5):
            if self.save_data["inventory"][i] is None:
                self.save_data["inventory"][i] = item_id
                if i == self.selected_slot and item_id in ITEMS:
                    it = ITEMS[item_id]
                    self.hotbar_label = f"{it['name']} (+{it['heal']} HP)"
                    self.hotbar_label_timer = 2.6
                return True
        return False

    def _try_interact(self):
        ix, iy = self.player.get_interact_point()
        px, py = self.player.x, self.player.y
        restored = self._is_room_restored(self.room)
        fade_stage = min(4, len(self.save_data["cleared_regions"]))

        def near(pos, r=28):
            return min(math.hypot(ix - pos[0], iy - pos[1]), math.hypot(px - pos[0], py - pos[1])) <= r

        # 1. Save Lanterns
        for lpos in self.room.get("save_lanterns", []):
            if near(lpos, 28):
                stats = get_player_stats(len(self.save_data["cleared_regions"]), self.save_data["weapon"])
                self.save_data["hp"] = stats["max_hp"]
                self.save_data["stamina"] = stats["max_stamina"]
                self.save_data["checkpoint_room"] = self.room_id
                self.save_data["checkpoint_x"] = int(self.player.x)
                self.save_data["checkpoint_y"] = int(self.player.y)
                save_game(self.save_data)
                self.audio.play_sfx("save_chime", 0.85)
                self.dialogue.start([{"text": SAVE_LANTERN_LINES[fade_stage], "voice": "voice_loom_faded" if fade_stage >= 3 else "voice_loom"}])
                return

        # 1B. Lamppost-Men (only living Lamppost-Men can be interacted with; dead/crunched corpses stay silent!)
        for lp in self.room.get("lamppost_men", []):
            if self._is_npc_dead(lp):
                continue
            if near(lp["pos"], 38):
                if lp.get("is_checkpoint"):
                    stats = get_player_stats(len(self.save_data["cleared_regions"]), self.save_data["weapon"])
                    self.save_data["hp"] = stats["max_hp"]
                    self.save_data["stamina"] = stats["max_stamina"]
                    self.save_data["checkpoint_room"] = self.room_id
                    self.save_data["checkpoint_x"] = int(self.player.x)
                    self.save_data["checkpoint_y"] = int(self.player.y)
                    save_game(self.save_data)
                    self.audio.play_sfx("save_chime", 0.65)
                lines = self._get_npc_lines(lp, restored)
                if lines:
                    self.dialogue.start(lines, ost_override=self._get_npc_ost(lp, restored))
                return

        # 2. Boss Altar / Manifestation of Static (plays Boss Opening Monologue + Boss Opening OST!)
        bt = self.room.get("boss_trigger")
        if bt:
            bid = bt["boss_id"]
            already_cleared = (bid in self.save_data["cleared_regions"])
            if not already_cleared and near(bt["pos"], 38):
                pages = [
                    {"text": "Step into the static?" if bid == "final" else "Face it?", "choices": ["YES", "NO"]},
                ]

                def _on_boss_choice(ch):
                    if ch == "YES":
                        attempts = self.save_data.setdefault("boss_attempts", {}).get(bid, 0)
                        can_skip = (attempts >= 1)
                        intro_spec = BOSS_INTRO_MONOLOGUES.get(bid)
                        if intro_spec:
                            self.dialogue.start(
                                intro_spec["pages"],
                                on_finish=lambda _r: self._start_boss_battle(bid, allow_skip=can_skip),
                                ost_override=intro_spec["ost"],
                                restore_ost=False,
                                chars_per_sec=32.0,
                                allow_skip=can_skip,
                            )
                        else:
                            self._start_boss_battle(bid, allow_skip=can_skip)

                self.dialogue.start(pages, on_finish=_on_boss_choice)
                return

        # 3. Memory Echoes
        for mem in self.room.get("memories", []):
            if near(mem["pos"], 26):
                mid = mem["id"]
                mdata = MEMORY_ECHOES[mid]
                if mid not in self.save_data["memories_found"]:
                    self.save_data["memories_found"].append(mid)
                self.dialogue.start(mdata["pages"], is_memory=True, memory_title=mdata["title"])
                return

        # 4. Puzzle Switches
        puz = self.room.get("puzzle")
        if puz:
            for sw in puz["switches"]:
                if near(sw["pos"], 26):
                    self._activate_switch(puz, sw)
                    return

        # 5. Treasure Chests
        for ch in self.room.get("chests", []):
            if near(ch["pos"], 26):
                cid = ch["id"]
                if self.save_data["flags"].get(cid):
                    self.dialogue.start(["Empty."])
                    return
                if "weapon" in ch:
                    wid = ch["weapon"]
                    self.save_data["weapon"] = wid
                    if wid not in self.save_data["weapons_owned"]:
                        self.save_data["weapons_owned"].append(wid)
                    self.save_data["flags"][cid] = True
                    self.audio.play_sfx("puzzle_solve", 0.85)
                    self.dialogue.start([ch["msg"]])
                elif "item" in ch:
                    iid = ch["item"]
                    if self._give_item_to_player(iid):
                        self.save_data["flags"][cid] = True
                        self.audio.play_sfx("save_chime", 0.8)
                        self.dialogue.start([ch["msg"]])
                    else:
                        self.dialogue.start(["Pack full."])
                return

        # 6. NPCs (only living NPCs can talk; dead ones stay silent!)
        for npc in self.room.get("npcs", []):
            if not self._is_npc_dead(npc) and near(self._npc_pos(npc), 30):
                lines = self._get_npc_lines(npc, restored)
                if lines:
                    self.dialogue.start(lines, ost_override=self._get_npc_ost(npc, restored))
                return

        # 7. Signs & Inspectables
        for obj in self.room.get("interactables", []):
            if near(obj["pos"], 28):
                lines = obj["text_restored"] if restored else obj["text_muffled"]
                if lines:
                    self.dialogue.start(lines)
                return

    def _activate_switch(self, puz, sw):
        if self.save_data["flags"].get(puz["flag"]):
            return
        sid = sw["id"]
        if puz["mode"] == "order":
            expected = puz["order"][len(self.puzzle_seq)]
            if sid == expected:
                self.puzzle_seq.append(sid)
                self.puzzle_lit.add(sid)
                self.audio.play_sfx("puzzle_chime", 0.85)
                if len(self.puzzle_seq) == len(puz["order"]):
                    self.save_data["flags"][puz["flag"]] = True
                    self.audio.play_sfx("puzzle_solve", 0.9)
                    self.dialogue.start([puz["solve_msg"]])
                else:
                    self.dialogue.start([f"Chime. ({len(self.puzzle_seq)}/{len(puz['order'])})"])
            else:
                self.puzzle_seq = []
                self.puzzle_lit = set()
                self.audio.play_sfx("blip_cancel", 0.85)
                self.dialogue.start(["Wrong tone."])
        else:
            if sid not in self.puzzle_lit:
                self.puzzle_lit.add(sid)
                self.audio.play_sfx("puzzle_chime", 0.85)
                if len(self.puzzle_lit) >= len(puz["switches"]):
                    self.save_data["flags"][puz["flag"]] = True
                    self.audio.play_sfx("puzzle_solve", 0.9)
                    self.dialogue.start([puz["solve_msg"]])
                else:
                    self.dialogue.start([f"Click. ({len(self.puzzle_lit)}/{len(puz['switches'])})"])

    def _start_boss_battle(self, boss_id: str, allow_skip=None):
        # Track boss attempt count so 1st attempt dialogue is unskippable, retries are skippable!
        attempts_map = self.save_data.setdefault("boss_attempts", {})
        prev_attempts = attempts_map.get(boss_id, 0)
        if allow_skip is None:
            allow_skip = (prev_attempts >= 1)
        attempts_map[boss_id] = prev_attempts + 1
        # Auto-save checkpoint cleanly before entering boss!
        self.save_data["checkpoint_room"] = self.room_id
        self.save_data["checkpoint_x"] = int(self.player.x)
        self.save_data["checkpoint_y"] = int(self.player.y)
        save_game(self.save_data)
        self.battle = BossBattle(
            boss_id, self.save_data, self.audio, self.sprites,
            allow_skip=allow_skip, dev_mode=self.dev_mode,
        )
        self.state = "BOSS_BATTLE"

    def _on_boss_victory(self, boss_id: str):
        old_stage = len(self.save_data["cleared_regions"])
        if boss_id not in self.save_data["cleared_regions"]:
            self.save_data["cleared_regions"].append(boss_id)
        new_stage = len(self.save_data["cleared_regions"])
        stats = get_player_stats(new_stage, self.save_data["weapon"])
        self.save_data["hp"] = stats["max_hp"]
        self.save_data["stamina"] = stats["max_stamina"]
        save_game(self.save_data)

        self.sacrifice = SacrificeCutscene(boss_id, old_stage, new_stage, self.audio, self.sprites)
        self.state = "SACRIFICE"

    def _trigger_game_over(self):
        self.save_data["deaths"] = self.save_data.get("deaths", 0) + 1
        self.audio.stop_static_noise(150)
        self.audio.play_ost("29_game_over", fade_ms=500, force_restart=True)
        self.gameover_idx = 0
        self.state = "GAME_OVER"

    # ------------------------------------------------------------------
    # EVENT HANDLING
    # ------------------------------------------------------------------
    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
            return False
        if hasattr(pygame, "WINDOWCLOSE") and event.type == pygame.WINDOWCLOSE:
            self.running = False
            return False

        if event.type == pygame.KEYDOWN:
            mods = event.mod | pygame.key.get_mods()
            # Clean macOS Cmd+Q & Alt+F4 shutdown without crashing or hanging!
            if event.key == pygame.K_q and (mods & pygame.KMOD_META):
                self.running = False
                return False
            if event.key == pygame.K_F4 and (mods & pygame.KMOD_ALT):
                self.running = False
                return False
            if event.key == pygame.K_F11:
                self.toggle_fullscreen()
                return True
            if event.key == pygame.K_F10:
                self.cycle_scale()
                return True
            if event.key == pygame.K_F9:
                self.dev_mode = not self.dev_mode
                if self.battle is not None:
                    self.battle.dev_mode = self.dev_mode
                self.audio.play_sfx("blip_select", 0.75)
                if self.state == "OVERWORLD":
                    self.float_texts.append(FloatingText(
                        self.player.x, self.player.y - 22,
                        "DEV MODE: ON" if self.dev_mode else "DEV MODE: OFF",
                        COL_CYAN, 1.0,
                    ))
                return True

        if self.state == "MAIN_MENU":
            self._handle_main_menu_event(event)
        elif self.state == "INTRO":
            self.intro_seq.handle_event(event)
        elif self.state == "REPRISE":
            self.intro_seq.handle_event(event)
        elif self.state == "FINAL_MONOLOGUE":
            self.monologue.handle_event(event)
        elif self.state == "BOSS_BATTLE":
            self.battle.handle_event(event)
        elif self.state == "SACRIFICE":
            self.sacrifice.handle_event(event)
        elif self.state == "PAUSE":
            self._handle_pause_event(event)
        elif self.state == "JOURNAL":
            self._handle_journal_event(event)
        elif self.state == "GAME_OVER":
            self._handle_gameover_event(event)
        elif self.state == "OVERWORLD":
            if self.dialogue.active:
                self.dialogue.handle_event(event)
            else:
                self._handle_overworld_event(event)
        return True

    def _handle_main_menu_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if self.menu_popup == "CONTROLS":
            if event.key in (pygame.K_RETURN, pygame.K_ESCAPE, pygame.K_z, pygame.K_x):
                self.audio.play_sfx("blip_cancel")
                self.menu_popup = None
            return
        if self.menu_popup == "OVERWRITE":
            if event.key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
                self.menu_popup_idx = 1 - self.menu_popup_idx
                self.audio.play_sfx("blip_move")
            elif event.key in (pygame.K_ESCAPE, pygame.K_x):
                self.audio.play_sfx("blip_cancel")
                self.menu_popup = None
            elif event.key in (pygame.K_RETURN, pygame.K_z, pygame.K_e):
                self.audio.play_sfx("blip_select")
                if self.menu_popup_idx == 0:
                    self.menu_popup = None
                    self._begin_new_game()
                else:
                    self.menu_popup = None
            return

        if event.key in (pygame.K_UP, pygame.K_w):
            self.menu_idx = (self.menu_idx - 1) % 4
            self.audio.play_sfx("blip_move")
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.menu_idx = (self.menu_idx + 1) % 4
            self.audio.play_sfx("blip_move")
        elif event.key in (pygame.K_RETURN, pygame.K_z, pygame.K_e, pygame.K_SPACE):
            if self.menu_idx == 0:  # NEW GAME
                self.audio.play_sfx("blip_select")
                if save_exists():
                    self.menu_popup = "OVERWRITE"
                    self.menu_popup_idx = 1
                else:
                    self._begin_new_game()
            elif self.menu_idx == 1:  # CONTINUE
                if save_exists():
                    self.audio.play_sfx("blip_select")
                    self._continue_game()
                else:
                    self.audio.play_sfx("blip_cancel")
            elif self.menu_idx == 2:  # CONTROLS
                self.audio.play_sfx("blip_select")
                self.menu_popup = "CONTROLS"
            elif self.menu_idx == 3:  # QUIT
                self.running = False

    def _handle_overworld_event(self, event):
        if event.type == pygame.MOUSEWHEEL and event.y != 0:
            delta = -1 if event.y > 0 else 1
            self._select_hotbar_slot((self.selected_slot + delta) % 5)
            return
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                self.player.start_slash(self.audio, self.save_data)
            elif event.button == 3:
                self._use_inventory_slot(self.selected_slot)
            return
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_ESCAPE:
            self.pause_idx = 0
            self.state = "PAUSE"
            self.audio.play_sfx("blip_select")
        elif event.key in (pygame.K_TAB, pygame.K_i):
            self.journal_idx = 0
            self.state = "JOURNAL"
            self.audio.play_sfx("blip_select")
        elif event.key in (pygame.K_j, pygame.K_SPACE):
            self.player.start_slash(self.audio, self.save_data)
        elif event.key in (pygame.K_LSHIFT, pygame.K_RSHIFT, pygame.K_k):
            self.player.start_dash(pygame.key.get_pressed(), self.audio, self.save_data)
        elif event.key in (pygame.K_e, pygame.K_z, pygame.K_RETURN):
            self._try_interact()
        elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5):
            self._select_hotbar_slot(event.key - pygame.K_1, allow_use_if_same=True)
        elif event.key == pygame.K_LEFTBRACKET:
            self._select_hotbar_slot((self.selected_slot - 1) % 5)
        elif event.key == pygame.K_RIGHTBRACKET:
            self._select_hotbar_slot((self.selected_slot + 1) % 5)
        elif event.key == pygame.K_f:
            self._use_inventory_slot(self.selected_slot)

    def _handle_journal_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key in (pygame.K_TAB, pygame.K_i, pygame.K_ESCAPE, pygame.K_x):
            self.audio.play_sfx("blip_cancel")
            self.state = "OVERWORLD"
        elif event.key in (pygame.K_UP, pygame.K_w):
            self.journal_idx = (self.journal_idx - 1) % 5
            self.audio.play_sfx("blip_move")
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.journal_idx = (self.journal_idx + 1) % 5
            self.audio.play_sfx("blip_move")
        elif event.key in (pygame.K_RETURN, pygame.K_z, pygame.K_e):
            self._use_inventory_slot(self.journal_idx)

    def _handle_pause_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_ESCAPE:
            self.audio.play_sfx("blip_cancel")
            self.state = "OVERWORLD"
            return
        if event.key in (pygame.K_UP, pygame.K_w):
            self.pause_idx = (self.pause_idx - 1) % 7
            self.audio.play_sfx("blip_move")
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.pause_idx = (self.pause_idx + 1) % 7
            self.audio.play_sfx("blip_move")
        elif event.key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
            if self.pause_idx == 5:
                self.dev_mode = not self.dev_mode
                self.audio.play_sfx("blip_select", 0.7)
                return
            delta = -0.05 if event.key in (pygame.K_LEFT, pygame.K_a) else 0.05
            if self.pause_idx == 1:
                self.save_data["master_volume"] = max(0.0, min(1.0, self.save_data.get("master_volume", 0.85) + delta))
            elif self.pause_idx == 2:
                self.save_data["music_volume"] = max(0.0, min(1.0, self.save_data.get("music_volume", 0.80) + delta))
            elif self.pause_idx == 3:
                self.save_data["sfx_volume"] = max(0.0, min(1.0, self.save_data.get("sfx_volume", 0.90) + delta))
            self.audio.set_volumes(self.save_data["master_volume"], self.save_data["music_volume"], self.save_data["sfx_volume"])
            self.audio.play_sfx("blip_move", 0.5)
        elif event.key in (pygame.K_RETURN, pygame.K_z, pygame.K_e):
            self.audio.play_sfx("blip_select")
            if self.pause_idx == 0:
                self.state = "OVERWORLD"
            elif self.pause_idx == 4:
                self.toggle_fullscreen()
            elif self.pause_idx == 5:
                self.dev_mode = not self.dev_mode
            elif self.pause_idx == 6:
                save_game(self.save_data)
                self.state = "MAIN_MENU"
                self.audio.play_ost("02_main_menu", fade_ms=500)

    def _handle_gameover_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
            self.gameover_idx = 1 - self.gameover_idx
            self.audio.play_sfx("blip_move")
        elif event.key in (pygame.K_RETURN, pygame.K_z, pygame.K_e, pygame.K_SPACE):
            self.audio.play_sfx("blip_select")
            if self.gameover_idx == 0:
                # Respawn cleanly at last Save Lantern with full current Max HP!
                stats = get_player_stats(len(self.save_data["cleared_regions"]), self.save_data["weapon"])
                self.save_data["hp"] = stats["max_hp"]
                self.save_data["stamina"] = stats["max_stamina"]
                self.enter_room(
                    self.save_data["checkpoint_room"],
                    self.save_data["checkpoint_x"],
                    self.save_data["checkpoint_y"],
                    play_music=True,
                )
                self.state = "OVERWORLD"
            else:
                self.state = "MAIN_MENU"
                self.audio.play_ost("02_main_menu", fade_ms=500)

    # ------------------------------------------------------------------
    # UPDATE LOOP
    # ------------------------------------------------------------------
    def update(self, dt: float):
        if self.state == "INTRO":
            self.intro_seq.update(dt)
            if self.intro_seq.done:
                self.last_region = None
                # Rule C: NO text box at spawn! Drop directly into the pitch-black path in total quiet.
                self.enter_room("out_01_horizon", 96, 192, play_music=True)
                self.banner_timer = 0.0
                self.state = "OVERWORLD"
            return

        if self.state == "BOSS_BATTLE":
            self.battle.update(dt, pygame.key.get_pressed())
            if self.battle.result == "victory":
                bid = self.battle.boss_id
                self.battle = None
                self._on_boss_victory(bid)
            elif self.battle.result == "defeat":
                self.battle = None
                self._trigger_game_over()
            elif self.battle.result == "give_up":
                self.battle = None
                self.save_data["ending_reached"] = True
                save_game(self.save_data)
                self.monologue = FinalMonologueSequence(self.audio, self.sprites)
                self.state = "FINAL_MONOLOGUE"
            return

        if self.state == "SACRIFICE":
            self.sacrifice.update(dt)
            if self.sacrifice.done:
                self.sacrifice = None
                self.last_region = None
                # Silently return to the now-awakened chamber — let color & music speak alone!
                self.enter_room(self.room_id, self.player.x, self.player.y, play_music=True)
                self.state = "OVERWORLD"
            return

        if self.state == "FINAL_MONOLOGUE":
            self.monologue.update(dt)
            if self.monologue.done:
                self.monologue = None
                self.intro_seq = IntroSequence(self.audio, self.sprites, reprise=True)
                self.state = "REPRISE"
            return

        if self.state == "REPRISE":
            self.intro_seq.update(dt)
            if self.intro_seq.force_quit:
                # Exact user requirement: force quit cleanly after 3-second black screen following uninterrupted reprise!
                if not self.headless:
                    self.running = False
            return

        if self.state != "OVERWORLD":
            return

        # Playtime clock
        self.save_data["playtime_sec"] = self.save_data.get("playtime_sec", 0.0) + dt

        if self.banner_timer > 0:
            self.banner_timer = max(0.0, self.banner_timer - dt)
        if self.hotbar_label_timer > 0:
            self.hotbar_label_timer = max(0.0, self.hotbar_label_timer - dt)
            if self.hotbar_label_timer <= 0:
                self.hotbar_label = ""
        if self.screen_shake > 0:
            self.screen_shake = max(0.0, self.screen_shake - dt)
        if self.portal_cooldown > 0:
            self.portal_cooldown = max(0.0, self.portal_cooldown - dt)

        # Room fade transition
        if self.transition_target is not None:
            self.transition_alpha += dt * 4.5
            if self.transition_alpha >= 1.0:
                rid, tx, ty = self.transition_target
                self.transition_target = None
                self.enter_room(rid, tx, ty)
            return
        elif self.transition_alpha > 0:
            self.transition_alpha = max(0.0, self.transition_alpha - dt * 4.5)

        if self.dialogue.active:
            self.dialogue.update(dt)
            return

        # Hitstop freeze frames for ultra-crisp Stardew/Hollow-Knight slash impact feel!
        if self.hitstop > 0:
            self.hitstop = max(0.0, self.hitstop - dt)
            return

        # Update Mountain wind gusts
        wind_force = 0.0
        restored = self._is_room_restored(self.room)
        if self.room.get("wind_gusts") and not restored:
            self.wind_timer += dt
            cycle = self.wind_timer % 5.5
            self.wind_active = (2.6 <= cycle <= 4.7)
            if self.wind_active:
                wind_force = 68.0
        else:
            self.wind_active = False

        # Player update
        gates_open = not self.ambush_active
        slow_mult = self.room.get("slow_walk", 1.0)
        floor_event = self.player.update(
            dt, pygame.key.get_pressed(), self.room["grid"], gates_open, self.save_data,
            wind_force=wind_force, slow_walk_mult=slow_mult,
        )
        if floor_event == "static_floor_hit" and not restored:
            if self._damage_player(7, self.player.x, self.player.y + 8):
                return

        # Ambush trigger check (supports both vertical trigger_y and horizontal trigger_x rooms!)
        amb = self.room.get("ambush")
        if amb and not restored and not self.ambush_active and amb["id"] not in self.save_data["defeated_ambushes"]:
            triggered = False
            if "trigger_y" in amb and abs(self.player.y - amb["trigger_y"]) < 36:
                triggered = True
            elif "trigger_x" in amb and abs(self.player.x - amb["trigger_x"]) < 36:
                triggered = True
            if triggered:
                self.ambush_active = True
                self.audio.play_ost("22_scourer_ambush", fade_ms=300)
                for es in amb["enemies"]:
                    self.enemies.append(ScourerEnemy(es["kind"], es["pos"][0], es["pos"][1]))
                self.dialogue.start([{"text": amb["intro_msg"], "voice": "voice_boss"}])
                return

        # Decay NPC hit flash timers
        for k in list(self.npc_flash.keys()):
            self.npc_flash[k] -= dt
            if self.npc_flash[k] <= 0:
                del self.npc_flash[k]

        # Overworld Slash Hitbox vs Static Manifestation Enemies AND Talking NPCs (Rule A)!
        if self.player.slashing and 0.03 <= self.player.slash_timer <= 0.14:
            sbox = self.player.get_slash_hitbox(self.save_data["weapon"])
            stats = get_player_stats(len(self.save_data["cleared_regions"]), self.save_data["weapon"])
            for en in self.enemies:
                if en.dead or en.uid in self.player.slash_hit_ids:
                    continue
                if sbox.colliderect(en.rect()):
                    self.player.slash_hit_ids.add(en.uid)
                    dmg = stats["attack"] + random.randint(-1, 2)
                    en.take_hit(dmg, self.player.x, self.player.y, self.particles, self.float_texts, self.audio)
                    self.hitstop = 0.045
                    self.screen_shake = 0.10
                    if en.dead:
                        self.save_data["scourers_cleared"] = self.save_data.get("scourers_cleared", 0) + 1
                        if random.random() < 0.30:
                            drop_map = {
                                "outskirts": "sweetroll", "village": "sweetroll",
                                "mines": "glow_broth", "mountains": "spiced_cocoa", "desert": "starlight_fig",
                            }
                            drop_id = drop_map.get(self.room["region"], "sweetroll")
                            if self._give_item_to_player(drop_id):
                                self.float_texts.append(FloatingText(en.x, en.y - 22, f"+{ITEMS[drop_id]['name']}", COL_GOLD, 1.1))

            # Rule A: Allow slashing & permanently killing ONLY NPCs that talk!
            for npc in self.room.get("npcs", []):
                hit_key = f"npc:{npc['id']}"
                if hit_key in self.player.slash_hit_ids or not self._can_kill_npc(npc, restored):
                    continue
                nx, ny = self._npc_pos(npc)
                nrect = pygame.Rect(int(nx - 11), int(ny - 16), 22, 26)
                if sbox.colliderect(nrect):
                    self.player.slash_hit_ids.add(hit_key)
                    self._hit_talking_npc(npc, restored, is_lamppost=False)
            for lp in self.room.get("lamppost_men", []):
                hit_key = f"lp:{lp['id']}"
                if hit_key in self.player.slash_hit_ids or not self._can_kill_npc(lp, restored):
                    continue
                lx, ly = lp["pos"]
                lrect = pygame.Rect(int(lx - 18), int(ly - 18), 28, 28)
                if sbox.colliderect(lrect):
                    self.player.slash_hit_ids.add(hit_key)
                    self._hit_talking_npc(lp, restored, is_lamppost=True)

        # Update living NPC survival AI (flee / fight back on hit + kill-count wariness at 15 & fleeing at 25!)
        if self._update_npc_ai(dt, gates_open):
            return

        # Update Scourer enemies & check contact damage
        p_rect = pygame.Rect(int(self.player.x - 7), int(self.player.y - 8), 14, 16)
        for en in self.enemies:
            en.update(dt, self.player, self.room["grid"], gates_open, self.projectiles, self.particles)
            if not en.dead and p_rect.colliderect(en.rect()):
                if self._damage_player(en.atk, en.x, en.y):
                    return
        self.enemies = [e for e in self.enemies if not e.dead]

        # Check if ambush cleared!
        if self.ambush_active and len(self.enemies) == 0:
            self.ambush_active = False
            amb = self.room["ambush"]
            self.save_data["defeated_ambushes"].append(amb["id"])
            self.audio.play_sfx("puzzle_solve", 0.85)
            self.audio.play_ost(self.room["ost_muffled"], fade_ms=600)
            self.dialogue.start([{"text": amb["clear_msg"], "voice": "voice_narrator"}])

        # Update enemy projectiles
        for pr in self.projectiles:
            pr.update(dt, self.room["grid"], gates_open)
            if not pr.dead and math.hypot(pr.x - self.player.x, pr.y - self.player.y) <= pr.radius + 6:
                pr.dead = True
                if self._damage_player(pr.dmg, pr.x, pr.y):
                    return
        self.projectiles = [p for p in self.projectiles if not p.dead]

        # Particles & floating numbers
        for pt in self.particles:
            pt.update(dt)
        self.particles = [pt for pt in self.particles if pt.life > 0]
        for ft in self.float_texts:
            ft.update(dt)
        self.float_texts = [ft for ft in self.float_texts if ft.life > 0]

        # Ambient weather drift
        rw = len(self.room["grid"][0]) * TILE_SIZE
        rh = len(self.room["grid"]) * TILE_SIZE
        for ap in self.ambient_parts:
            wx = 115.0 if self.wind_active else (14.0 if restored else 6.0)
            wy = 18.0 if self.room["region"] == "mountains" else (-8.0 if restored else 5.0)
            ap[0] = (ap[0] + wx * ap[2] * dt) % rw
            ap[1] = (ap[1] + wy * ap[2] * dt) % rh

        # Smooth camera tracking
        target_cx = max(0.0, min(max(0.0, rw - INTERNAL_W), self.player.x - INTERNAL_W * 0.5))
        target_cy = max(0.0, min(max(0.0, rh - INTERNAL_H), self.player.y - INTERNAL_H * 0.5))
        self.cam_x += (target_cx - self.cam_x) * min(1.0, dt * 10.0)
        self.cam_y += (target_cy - self.cam_y) * min(1.0, dt * 10.0)

        # Rule B: First Lamppost-Man FOV-exit crunch! Once seen, as soon as he exits FOV -> CRUNCH -> bleeding dead guy!
        if self.room_id == "out_01_horizon" and not self.save_data["flags"].get("first_lamppost_crunched"):
            for lp in self.room.get("lamppost_men", []):
                if lp.get("id") == "lp_spawn":
                    lx, ly = lp["pos"]
                    sx = lx - self.cam_x
                    sy = ly - self.cam_y
                    if 32 <= sx <= INTERNAL_W - 32 and 16 <= sy <= INTERNAL_H - 16:
                        self.spawn_lp_seen = True
                    elif self.spawn_lp_seen and (sx < -76 or sx > INTERNAL_W + 76 or sy < -76 or sy > INTERNAL_H + 76):
                        self.save_data["flags"]["first_lamppost_crunched"] = True
                        save_game(self.save_data)
                        self.audio.play_sfx("crunch", 0.95)
                        self.screen_shake = 0.14
                    break

        # Portal checks
        if self.portal_cooldown <= 0 and not self.ambush_active:
            for port in self.room.get("portals", []):
                prect = pygame.Rect(*port["rect"])
                if p_rect.colliderect(prect):
                    locked = False
                    if port.get("req_all") and len(self.save_data["cleared_regions"]) < 4:
                        locked = True
                    elif port.get("req_region") and port["req_region"] not in self.save_data["cleared_regions"]:
                        locked = True
                    elif port.get("req_flag") and not self.save_data["flags"].get(port["req_flag"]):
                        locked = True
                    if locked:
                        self.portal_cooldown = 0.7
                        # Gently nudge player back slightly
                        self.player.x += (self.room_center_x() - self.player.x) * 0.08
                        self.player.y += (self.room_center_y() - self.player.y) * 0.08
                        self.audio.play_sfx("blip_cancel", 0.75)
                        self.dialogue.start([{"text": port.get("locked_msg", "The way is sealed."), "voice": "voice_narrator"}])
                    else:
                        self.transition_target = (port["target"], port["tx"], port["ty"])
                    break

    def room_center_x(self):
        return len(self.room["grid"][0]) * TILE_SIZE * 0.5

    def room_center_y(self):
        return len(self.room["grid"]) * TILE_SIZE * 0.5

    # ------------------------------------------------------------------
    # RENDERING
    # ------------------------------------------------------------------
    def draw_overworld(self, surf: pygame.Surface, time_ms: int):
        reg = self.room["region"]
        restored = self._is_room_restored(self.room)
        st = "restored" if restored else "muffled"
        pal = REGION_PALETTES[reg][st]
        surf.fill(pal["bg"])

        shx = random.randint(-2, 2) if self.screen_shake > 0 else 0
        shy = random.randint(-2, 2) if self.screen_shake > 0 else 0
        cx = int(self.cam_x) + shx
        cy = int(self.cam_y) + shy

        grid = self.room["grid"]
        tset = self.sprites.tiles[reg][st]
        min_tx = max(0, cx // TILE_SIZE - 1)
        max_tx = min(len(grid[0]) - 1, (cx + INTERNAL_W) // TILE_SIZE + 1)
        min_ty = max(0, cy // TILE_SIZE - 1)
        max_ty = min(len(grid) - 1, (cy + INTERNAL_H) // TILE_SIZE + 1)

        for ty in range(min_ty, max_ty + 1):
            row = grid[ty]
            sy = ty * TILE_SIZE - cy
            for tx in range(min_tx, max_tx + 1):
                ch = row[tx]
                # Once a region is restored, static floor cracks heal visually into calm cobblestone!
                if ch == "S" and restored:
                    ch = "p"
                elif ch == "H":
                    above_h = (ty > 0 and grid[ty - 1][tx] == "H")
                    below_h = (ty + 1 < len(grid) and grid[ty + 1][tx] == "H")
                    if above_h:
                        # Bottom-center of a multi-tile house gets a cozy cottage front door!
                        left_h = (tx > 0 and grid[ty][tx - 1] == "H")
                        right_h = (tx + 1 < len(row) and grid[ty][tx + 1] == "H")
                        if not below_h and left_h and right_h and (tx % 4 == 1):
                            ch = "H_door"
                        else:
                            ch = "H_wall"
                tile = tset.get(ch, tset["."])
                surf.blit(tile, (tx * TILE_SIZE - cx, sy))

        # Secret hyper-detailed 96x96 Weaver's Reliquary!
        if self.room.get("secret_relic_pos"):
            rx, ry = self.room["secret_relic_pos"]
            bob = int(math.sin(time_ms * 0.0025) * 2)
            rel = self.sprites.secret_relic
            surf.blit(rel, (int(rx - cx - rel.get_width() // 2), int(ry - cy - rel.get_height() // 2 - 14 + bob)))

        # Boss Altar / Static Manifestation waiting in boss chamber
        bt = self.room.get("boss_trigger")
        if bt and bt["boss_id"] not in self.save_data["cleared_regions"]:
            bx, by = bt["pos"]
            bob = int(math.sin(time_ms * 0.004) * 3)
            al = self.sprites.props["boss_altar"]
            surf.blit(al, (int(bx - cx - 20), int(by - cy - 22 + bob)))
            # Crackling aura dots around boss portal
            for k in range(5):
                a = time_ms * 0.003 + k * (math.tau / 5)
                ox = int(bx - cx + math.cos(a) * 22)
                oy = int(by - cy + math.sin(a) * 16)
                pygame.draw.rect(surf, (245, 245, 252), (ox, oy, 2, 2))

        # Puzzle switches
        puz = self.room.get("puzzle")
        if puz:
            for sw in puz["switches"]:
                sx, sy = sw["pos"]
                lit = sw["id"] in self.puzzle_lit or self.save_data["flags"].get(puz["flag"])
                img = self.sprites.props["switch_on" if lit else "switch_off"]
                surf.blit(img, (int(sx - cx - 12), int(sy - cy - 12)))

        # Treasure chests
        for ch in self.room.get("chests", []):
            sx, sy = ch["pos"]
            opened = bool(self.save_data["flags"].get(ch["id"]))
            img = self.sprites.props["chest_open" if opened else "chest_closed"]
            surf.blit(img, (int(sx - cx - 12), int(sy - cy - 12)))

        # Memory Echoes (warm golden floating diamond motes!)
        for mem in self.room.get("memories", []):
            mx, my = mem["pos"]
            bob = int(math.sin(time_ms * 0.005) * 3)
            mimg = self.sprites.props["memory_echo"][(time_ms // 340) % 2]
            surf.blit(mimg, (int(mx - cx - 12), int(my - cy - 12 + bob)))

        # Fallen Bloodied Pitch-Black Husks (only visible before region revival!)
        if not restored:
            fh_img = self.sprites.props["fallen_husk"]
            for fh in self.room.get("fallen_husks", []):
                fx, fy = fh["pos"]
                surf.blit(fh_img, (int(fx - cx - fh_img.get_width() // 2), int(fy - cy - fh_img.get_height() // 2)))

        # Attached Pixelated Lamppost-Man Figures (keeps lamppost standing over chopped-up bleeding dead body!)
        for lp in self.room.get("lamppost_men", []):
            lx, ly = lp["pos"]
            dead_lp = self._is_npc_dead(lp)
            prop_key = "lamppost_dead" if dead_lp else "lamppost_bench"
            lframe = self.sprites.props[prop_key][(time_ms // 520) % 2]
            if lp["id"] in self.npc_flash:
                lframe = lframe.copy()
                lframe.fill((120, 16, 22, 0), special_flags=pygame.BLEND_RGB_ADD)
            surf.blit(lframe, (int(lx - cx - 24), int(ly - cy - 34)))

        # Save Lanterns with soft dim halo
        for lx, ly in self.room.get("save_lanterns", []):
            halo = pygame.Surface((48, 48), pygame.SRCALPHA)
            pygame.draw.circle(halo, (218, 192, 128, 32), (24, 24), 22)
            surf.blit(halo, (int(lx - cx - 24), int(ly - cy - 30)))
            limg = self.sprites.props["save_lantern"][(time_ms // 440) % 2]
            surf.blit(limg, (int(lx - cx - 12), int(ly - cy - 24)))

        # Signs & interactables
        for obj in self.room.get("interactables", []):
            ox, oy = obj["pos"]
            simg = self.sprites.props["sign"][st]
            surf.blit(simg, (int(ox - cx - 12), int(oy - cy - 14)))

        # Depth-sorted draw list (Living NPCs, Permanently Murdered NPC Corpses, Static Manifestations, Player!)
        drawables = []
        fh_corpse = self.sprites.props["fallen_husk"]
        for npc in self.room.get("npcs", []):
            nx, ny = self._npc_pos(npc)
            if self._is_npc_dead(npc):
                # On THE BEGINNING bridge, murdered characters are simply missing (haunting empty space!)
                if self.room_id != "out_04_beginning_road":
                    drawables.append((ny - 2, lambda s=surf, im=fh_corpse, x=nx - cx - 19, y=ny - cy - 10: s.blit(im, (int(x), int(y)))))
                continue
            nimg = self.sprites.npcs[npc["sprite"]][st]
            if npc["id"] in self.npc_flash:
                nimg = nimg.copy()
                nimg.fill((140, 18, 24, 0), special_flags=pygame.BLEND_RGB_ADD)
            ox = nimg.get_width() // 2
            oy = nimg.get_height() - 9
            nid = npc["id"]
            tele = self.npc_state.get(nid, {}).get("telegraph", 0.0)

            def _draw_npc(s=surf, im=nimg, x=nx - cx - ox, y=ny - cy - oy, tx=nx - cx, ty=ny - cy, tg=tele):
                if tg > 0.0:
                    pygame.draw.circle(s, (232, 46, 54), (int(tx), int(ty)), int(14 + (0.26 - tg) * 28), 1)
                s.blit(im, (int(x), int(y)))

            drawables.append((ny, _draw_npc))
        for en in self.enemies:
            drawables.append((en.y, lambda e=en: e.draw(surf, cx, cy, self.sprites)))
        fade_stage = min(4, len(self.save_data["cleared_regions"]))
        drawables.append((self.player.y, lambda: self.player.draw(surf, cx, cy, self.sprites, fade_stage)))
        drawables.sort(key=lambda item: item[0])
        for _, fn in drawables:
            fn()

        # Projectiles & particles
        for pr in self.projectiles:
            pr.draw(surf, cx, cy, time_ms)
        for pt in self.particles:
            pt.draw(surf, cx, cy)

        # Ambient weather particles (gloomy ash/static vs. rich mature embers/petals/aurora!)
        p_col = pal["accent"] if restored else (96, 96, 108)
        for ax, ay, _ in self.ambient_parts:
            sx, sy = int(ax - cx), int(ay - cy)
            if 0 <= sx < INTERNAL_W and 0 <= sy < INTERNAL_H:
                if self.wind_active:
                    pygame.draw.line(surf, (176, 184, 198), (sx, sy), (sx + 10, sy), 1)
                elif not self.room.get("pitch_black"):
                    pygame.draw.rect(surf, p_col, (sx, sy, 2, 2))

        # Dynamic Atmospheric Darkness & Very Dim Lantern Lighting Layer!
        if not restored or self.room.get("pitch_black"):
            is_pitch = bool(self.room.get("pitch_black")) and (not restored or self.room.get("force_muffled"))
            base_dark = 236 if is_pitch else 104
            dark_layer = pygame.Surface((INTERNAL_W, INTERNAL_H), pygame.SRCALPHA)
            dark_layer.fill((4, 4, 7, base_dark))

            def punch_light(wx, wy, r_outer, strength):
                lx_s, ly_s = int(wx - cx), int(wy - cy)
                if -r_outer <= lx_s <= INTERNAL_W + r_outer and -r_outer <= ly_s <= INTERNAL_H + r_outer:
                    for mult, frac in ((1.0, 0.28), (0.70, 0.34), (0.42, 0.38)):
                        rad = max(4, int(r_outer * mult))
                        sub_a = int(strength * frac)
                        hole = pygame.Surface((rad * 2, rad * 2), pygame.SRCALPHA)
                        pygame.draw.circle(hole, (0, 0, 0, sub_a), (rad, rad), rad)
                        dark_layer.blit(hole, (lx_s - rad, ly_s - rad), special_flags=pygame.BLEND_RGBA_SUB)

            # Faint dim light around Loom (shrinks slightly as Loom fades!)
            loom_r = max(36, 56 - fade_stage * 4) if is_pitch else max(54, 78 - fade_stage * 5)
            punch_light(self.player.x, self.player.y - 6, loom_r, 150 if is_pitch else 74)

            # Very dim flickering light beneath attached Lamppost-Men!
            flick = 0.84 if (time_ms // 460) % 7 == 0 else 1.0
            for lp in self.room.get("lamppost_men", []):
                lx, ly = lp["pos"]
                # Centered right beneath the drooping lamp bulb!
                punch_light(lx + 4, ly - 10, int(74 * flick), int((176 if is_pitch else 86) * flick))

            # Dim glow around Save Lanterns & Memory Echoes
            for lx, ly in self.room.get("save_lanterns", []):
                punch_light(lx, ly - 12, 68, 175 if is_pitch else 88)
            for mem in self.room.get("memories", []):
                punch_light(mem["pos"][0], mem["pos"][1], 44, 130 if is_pitch else 68)

            surf.blit(dark_layer, (0, 0))
            if not is_pitch:
                vig = pygame.Surface((INTERNAL_W, INTERNAL_H), pygame.SRCALPHA)
                pygame.draw.rect(vig, (0, 0, 0, 68), (0, 0, INTERNAL_W, INTERNAL_H), 16)
                surf.blit(vig, (0, 0))

        # Rule D: Crisp NPC health bars rendered above lighting layer when an NPC has been hit!
        def draw_npc_bar(wx, wy, hp_val, max_val):
            bw, bh = 26, 4
            bx = int(wx - cx - bw // 2)
            by = int(wy - cy)
            pygame.draw.rect(surf, (8, 8, 12), (bx - 1, by - 1, bw + 2, bh + 2))
            pygame.draw.rect(surf, (46, 12, 16), (bx, by, bw, bh))
            fw = max(1, int(bw * (hp_val / max(1, max_val))))
            pygame.draw.rect(surf, (214, 38, 46), (bx, by, fw, bh))
            pygame.draw.line(surf, (242, 92, 96), (bx, by), (bx + fw - 1, by))

        for npc in self.room.get("npcs", []):
            nid = npc["id"]
            if not self._is_npc_dead(npc) and nid in self.npc_hp and self.npc_hp[nid] < self.npc_max_hp.get(nid, 50):
                nx, ny = self._npc_pos(npc)
                draw_npc_bar(nx, ny - 33, self.npc_hp[nid], self.npc_max_hp[nid])
        for lp in self.room.get("lamppost_men", []):
            lid = lp["id"]
            if not self._is_npc_dead(lp):
                lx, ly = lp["pos"]
                if self.lp_aggro.get(lid, {}).get("telegraph", 0.0) > 0.0:
                    pygame.draw.circle(surf, (232, 46, 54), (int(lx - cx), int(ly - cy)), 18, 1)
                if lid in self.npc_hp and self.npc_hp[lid] < self.npc_max_hp.get(lid, 50):
                    draw_npc_bar(lx - 7, ly - 30, self.npc_hp[lid], self.npc_max_hp[lid])

        # Floating damage / heal numbers
        font = get_font()
        for ft in self.float_texts:
            font.draw(surf, ft.text, int(ft.x - cx), int(ft.y - cy), color=ft.color, scale=1, center_x=True)

        # Context prompt [E] when standing next to something interactable
        if not self.dialogue.active and self._has_nearby_interactable():
            font.draw(surf, "[E]", int(self.player.x - cx), int(self.player.y - cy - 32), color=COL_GOLD if fade_stage < 4 else COL_WHITE, scale=1, center_x=True)

        # HUD + Area Banner + Minecraft-style fading hotbar item label!
        b_alpha = min(1.0, self.banner_timer) if self.banner_timer < 1.0 else min(1.0, (3.2 - self.banner_timer) * 2.5)
        h_alpha = min(1.0, self.hotbar_label_timer) if self.hotbar_label_timer > 0.0 else 0.0
        draw_overworld_hud(
            surf, self.save_data, self.room, self.sprites, time_ms,
            self.banner_text, b_alpha if self.banner_timer > 0 else 0.0,
            dialogue_open=(self.dialogue.active or self.state in ("JOURNAL", "PAUSE")),
            selected_slot=self.selected_slot,
            hotbar_label=self.hotbar_label,
            hotbar_label_alpha=h_alpha,
            dev_mode=self.dev_mode,
        )

        # Active dialogue box
        if self.dialogue.active:
            self.dialogue.draw(surf, time_ms, fade_stage=fade_stage)

        # Room fade transition curtain
        if self.transition_alpha > 0.01:
            fade = pygame.Surface((INTERNAL_W, INTERNAL_H))
            fade.fill(COL_BLACK)
            fade.set_alpha(int(min(1.0, self.transition_alpha) * 255))
            surf.blit(fade, (0, 0))

    def _has_nearby_interactable(self) -> bool:
        px, py = self.player.x, self.player.y
        restored = self._is_room_restored(self.room)
        for pos in self.room.get("save_lanterns", []):
            if math.hypot(px - pos[0], py - pos[1]) <= 28:
                return True
        for lp in self.room.get("lamppost_men", []):
            if not self._is_npc_dead(lp) and math.hypot(px - lp["pos"][0], py - lp["pos"][1]) <= 38:
                return True
        bt = self.room.get("boss_trigger")
        if bt and bt["boss_id"] not in self.save_data["cleared_regions"]:
            if math.hypot(px - bt["pos"][0], py - bt["pos"][1]) <= 38:
                return True
        for npc in self.room.get("npcs", []):
            nx, ny = self._npc_pos(npc)
            if not self._is_npc_dead(npc) and self._get_npc_lines(npc, restored) and math.hypot(px - nx, py - ny) <= 28:
                return True
        for group in ("memories", "chests", "interactables"):
            for obj in self.room.get(group, []):
                if math.hypot(px - obj["pos"][0], py - obj["pos"][1]) <= 28:
                    return True
        puz = self.room.get("puzzle")
        if puz:
            for sw in puz["switches"]:
                if math.hypot(px - sw["pos"][0], py - sw["pos"][1]) <= 26:
                    return True
        return False

    def render_frame(self, time_ms: int):
        if self.state == "MAIN_MENU":
            draw_main_menu(
                self.canvas, self.sprites, self.menu_idx, save_exists(),
                self._save_summary_text(), self.menu_popup, self.menu_popup_idx,
                time_ms, self.save_data.get("ending_reached", False),
            )
        elif self.state in ("INTRO", "REPRISE"):
            self.intro_seq.draw(self.canvas, time_ms)
        elif self.state == "BOSS_BATTLE":
            self.battle.draw(self.canvas, time_ms)
        elif self.state == "SACRIFICE":
            self.sacrifice.draw(self.canvas, time_ms)
        elif self.state == "FINAL_MONOLOGUE":
            self.monologue.draw(self.canvas, time_ms)
        elif self.state == "GAME_OVER":
            draw_game_over(self.canvas, self.sprites, self.gameover_idx, min(4, len(self.save_data["cleared_regions"])), time_ms)
        elif self.state == "OVERWORLD":
            self.draw_overworld(self.canvas, time_ms)
        elif self.state == "PAUSE":
            self.draw_overworld(self.canvas, time_ms)
            draw_pause_menu(self.canvas, self.sprites, self.pause_idx, self.save_data, dev_mode=self.dev_mode)
        elif self.state == "JOURNAL":
            self.draw_overworld(self.canvas, time_ms)
            draw_journal_overlay(self.canvas, self.save_data, self.sprites, self.journal_idx, time_ms)

        # Crisp nearest-neighbor letterboxed scaling to screen (zero pixel blur!)
        sw, sh = self.screen.get_size()
        scale = min(sw / INTERNAL_W, sh / INTERNAL_H)
        dw = max(1, int(INTERNAL_W * scale))
        dh = max(1, int(INTERNAL_H * scale))
        self.screen.fill((0, 0, 0))
        scaled = pygame.transform.scale(self.canvas, (dw, dh))
        self.screen.blit(scaled, ((sw - dw) // 2, (sh - dh) // 2))
        pygame.display.flip()

    def shutdown(self):
        """Orderly teardown of audio channels, display, and SDL2 so macOS Cmd+Q exits cleanly without hanging."""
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
        except Exception:
            pass
        try:
            pygame.display.quit()
        except Exception:
            pass
        try:
            pygame.quit()
        except Exception:
            pass

    def run(self):
        self.running = True
        if not self.headless:
            def _sig_handler(_signum, _frame):
                self.running = False

            for sig in (signal.SIGINT, signal.SIGTERM):
                try:
                    signal.signal(sig, _sig_handler)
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
    game = MuffledGame(headless=False)
    game.run()


if __name__ == "__main__":
    main()
