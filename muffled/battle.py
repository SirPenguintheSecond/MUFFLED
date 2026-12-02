"""MUFFLED — Undertale/Deltarune Boss Battle Engine (4 Static Relics, Secret BROKEN HEARTH, & THE STATIC)."""

import math
import random
import pygame

from muffled.config import (
    INTERNAL_W, INTERNAL_H, COL_BLACK, COL_WHITE, COL_GOLD, COL_GRAY,
    COL_DARK_GRAY, COL_RED, COL_DARK_RED, COL_CYAN, COL_ORANGE, COL_GREEN,
    ITEMS, WEAPONS, get_player_stats,
)
from muffled.pixel_font import get_font, strip_tags
from muffled.sprites import generate_tv_static_surface


# Edit in-battle boss stats & texts right here!
BOSS_CONFIGS = {
    "village": {
        "name": "THE HOLLOW HEARTH",
        "subtitle": "Ashbrook Belfry",
        "ost": "06_boss_village",
        "hp": 1000,
        "atk": 16,
        "check_text": "THE HOLLOW HEARTH — HP 1000  ATK 16\nDead belfry clock bolted over a cold grate. Break it down to 0 HP before you try to GIVE.",
        "intro_line": "The clock face jerks loose from the brick. Two dead streetlamps swing out on chains.",
        "turn_lines": [
            "Tick. Nothing after it.",
            "The bell swings once with no wind.",
            "Cold ash slips through the bottom grate.",
            "The minute hand twitches backwards.",
            "Iron cools faster than you think.",
            "Something inside the tower is still wound tight.",
        ],
        "give_lines": [
            "You press your palm to the iron grate. Won't budge. Break it first.",
            "Still bolted shut. You have to crack the frame open.",
            "Nothing moves behind the dial while it's whole.",
        ],
        "attacks": [
            "clock_sweep",
            "furnace_gravity",
            "bell_toll",
            "ash_guillotine",
            "pendulum_cage",
            "hearth_clash",
        ],
    },
    "broken_hearth": {
        "name": "BROKEN HEARTH",
        "subtitle": "Unwound Belfry",
        "ost": "06_boss_village",
        "hp": 10000,
        "atk": 40,
        "check_text": "BROKEN HEARTH — HP 10000  ATK 40\nMainspring gone. Every gear, bell, and damper tearing loose at once. Break it all the way to 0.",
        "intro_line": "SPRINGS SNAP INSIDE THE WALL. BOTH BELLS SLAM OUTWARD. THE GRATE CHATTERS OPEN.",
        "turn_lines": [
            "Brass teeth grind against iron.",
            "Both bells hit the frame out of time.",
            "The second hand stopped ticking. It's just spinning.",
            "The grate keeps slamming shut on empty air.",
            "Hot metal smells like rust and blood.",
            "It won't slow down.",
        ],
        "give_lines": [
            "You touch the grate. Your hand comes back blistered. Keep hitting it.",
            "Too fast. Break every spring first.",
            "Nothing inside it is listening.",
        ],
        "attacks": [
            "broken_clock_overdrive",
            "broken_dingaling_barrage",
            "broken_furnace_eruption",
            "broken_pendulum_frenzy",
            "broken_bell_apocalypse",
            "broken_hearth_clash",
        ],
    },
    "mines": {
        "name": "THE SUNKEN CHORUS",
        "subtitle": "Deepvein Shaft",
        "ost": "11_boss_mines",
        "hp": 1350,
        "atk": 18,
        "check_text": "THE SUNKEN CHORUS — HP 1350  ATK 18\nFlooded hoist-cage bolted with six lamps. Watch the light cones and rail switches. Break it to 0 HP.",
        "intro_line": "Winch chains slam against wet rock. Six lamps click on inside the cage.",
        "turn_lines": [
            "Six lamps. None of them warm.",
            "Black water drips off the hoist chain.",
            "Something hums at the bottom of the shaft.",
            "The cable jerks two inches and locks.",
            "Glass fogs up from the inside.",
            "Quartz flakes rattle onto the floor.",
        ],
        "give_lines": [
            "You grab the wet bars. The winch doesn't give. Crack the cage first.",
            "The lamps just buzz louder. Break it down.",
            "Still bolted shut.",
        ],
        "attacks": [
            "headlamp_sweep",
            "mine_chains",
            "crystal_collapse",
            "echo_choir",
            "ore_cart_rush",
            "chorus_clash",
        ],
    },
    "mountains": {
        "name": "THE SHIVERING PEAK",
        "subtitle": "Cloudbreak Ridge",
        "ost": "15_boss_mountains",
        "hp": 1700,
        "atk": 20,
        "check_text": "THE SHIVERING PEAK — HP 1700  ATK 20\nFrozen ridge marker with shifting wind vanes. Hold still in CYAN; move in ORANGE. Break it to 0 HP.",
        "intro_line": "Iron crossbars rattle in the frost. The stone marker drags itself off its plinth.",
        "turn_lines": [
            "Wind doesn't howl up here. It just pushes.",
            "Frozen trail-cloth snaps like wire.",
            "The compass needle won't settle.",
            "Rime splits off the upper crossbar.",
            "Your fingers stopped hurting a while ago.",
            "Snow blows sideways across the box.",
        ],
        "give_lines": [
            "Cold stone. It won't crack until you force it open.",
            "The compass needle spins right past your hand.",
            "Break the casing first.",
        ],
        "attacks": [
            "blizzard_gale",
            "wing_cleave",
            "frost_spiral",
            "ribbon_whip",
            "icicle_cage",
            "summit_clash",
        ],
    },
    "desert": {
        "name": "THE BLINDING MIRAGE",
        "subtitle": "The Crucible",
        "ost": "19_boss_desert",
        "hp": 2100,
        "atk": 22,
        "check_text": "THE BLINDING MIRAGE — HP 2100  ATK 22\nBrass armillary over a black telescope lens. Slip through the ring gaps. Break it to 0 HP.",
        "intro_line": "Brass rings lock overhead. A cracked black lens tilts straight down.",
        "turn_lines": [
            "Brass scrapes over brass.",
            "No shadow under your boots.",
            "You catch yourself in the dark glass. Hard to tell if you're blue anymore.",
            "Sand slides off the outer ring.",
            "The shutter opens another notch.",
            "Heat bends the air straight up.",
        ],
        "give_lines": [
            "The outer ring knocks your hand back. Break it open first.",
            "Glass stays black. Keep hitting it.",
            "Not cracked yet.",
        ],
        "attacks": [
            "solar_eclipse",
            "mirage_cross",
            "dune_vortex",
            "astrolabe_lasers",
            "heat_shimmer",
            "mirage_clash",
        ],
    },
    "final": {
        "name": "THE STATIC",
        "subtitle": "Dead Signal",
        "ost": "26_final_boss_phase1",
        "hp": 9999,
        "atk": 9,
        "check_text": "THE STATIC — ATK 9  DEF ???\nDead signal behind glass. Hold [X/SHIFT] to slow down inside tight gaps.",
        "intro_line": "The horizon collapses into dead glass. White noise presses in from every edge.",
        "turn_lines": [
            "White noise creeps in from the corners.",
            "The screen doesn't blink.",
            "Your arm feels lighter than it should.",
            "You hit it. Barely a scratch.",
            "Something feels hollowed out behind your ribs.",
            "You can't remember what Ashbrook smelled like.",
            "Hard to remember why you picked up the blade.",
            "Keep going. There has to be something left.",
            "Zero. Again.",
            "Your hands are shaking.",
            "It isn't even trying to kill you anymore.",
            "{shake}Nothing left.{/}",
        ],
        "give_lines": [
            "You reach inward. Only a dry flicker answers.",
            "Gray hands. Nothing comes out.",
            "Empty.",
            "The glass hums back without changing.",
            "{gray}There is nothing left to give.{/}",
        ],
        "attacks": [
            "static_sweep_wall",
            "static_corner_vice",
            "static_dead_channel",
            "static_signal_crush",
            "static_whiteout_press",
            "static_sync_cage",
            "static_compression_grid",
            "static_fadeout",
        ],
    },
}

FINAL_GIVE_UP_TURN = 12


class Bullet:
    """Battle box projectile (supports cyan/orange, sweeping rotating beams, collapsing orbits, floor-shatters, hover-snipes, waves, splits, bounces)."""

    def __init__(
        self, x, y, vx=0.0, vy=0.0, radius=4, kind="white", life=6.0, shape="circle",
        w=8, h=8, angle=0.0, spin=0.0, accel_x=0.0, accel_y=0.0,
        beam_telegraph=0.0, beam_active=0.35, beam_x2=0, beam_y2=0, beam_thick=8,
        beam_rot_speed=0.0,
        wave_amp=0.0, wave_freq=0.0, wave_axis="y", wave_phase=0.0,
        bounce=0, split_at=0.0, shatter_floor=0, hold_t=0.0, orbit=None,
    ):
        self.x = float(x)
        self.y = float(y)
        self.base_x = float(x)
        self.base_y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)
        self.radius = radius
        self.kind = kind          # "white", "cyan", "orange", "crimson", "beam"
        self.life = life
        self.age = 0.0
        self.shape = shape        # "circle", "rect", "diamond", "star", "shard", "ring", "beam"
        self.w = w
        self.h = h
        self.angle = angle
        self.spin = spin
        self.accel_x = accel_x
        self.accel_y = accel_y
        self.beam_telegraph = beam_telegraph
        self.beam_active = beam_active
        self.beam_x2 = float(beam_x2)
        self.beam_y2 = float(beam_y2)
        self.beam_thick = beam_thick
        self.beam_rot_speed = float(beam_rot_speed)
        self.beam_len = math.hypot(self.beam_x2 - self.x, self.beam_y2 - self.y)
        self.beam_ang = math.atan2(self.beam_y2 - self.y, self.beam_x2 - self.x)
        self.wave_amp = wave_amp
        self.wave_freq = wave_freq
        self.wave_axis = wave_axis
        self.wave_phase = wave_phase
        self.bounce = bounce
        self.split_at = split_at
        self.did_split = False
        self.shatter_floor = int(shatter_floor)
        self.hold_t = float(hold_t)
        # orbit: list [cx, cy, r, vr, ang, omega]
        self.orbit = list(orbit) if orbit is not None else None
        if self.orbit is not None:
            self.x = self.base_x = self.orbit[0] + math.cos(self.orbit[4]) * self.orbit[2]
            self.y = self.base_y = self.orbit[1] + math.sin(self.orbit[4]) * self.orbit[2]
        self.grazed = False
        self.dead = False

    def update(self, dt, box: pygame.Rect, spawn_out: list):
        self.age += dt
        if self.shape == "beam":
            if self.beam_rot_speed != 0.0 and self.age >= self.beam_telegraph:
                self.beam_ang += self.beam_rot_speed * dt
                self.beam_x2 = self.x + math.cos(self.beam_ang) * self.beam_len
                self.beam_y2 = self.y + math.sin(self.beam_ang) * self.beam_len
            if self.age >= self.beam_telegraph + self.beam_active:
                self.dead = True
            return

        if self.orbit is not None:
            self.orbit[2] += self.orbit[3] * dt
            self.orbit[4] += self.orbit[5] * dt
            self.x = self.base_x = self.orbit[0] + math.cos(self.orbit[4]) * self.orbit[2]
            self.y = self.base_y = self.orbit[1] + math.sin(self.orbit[4]) * self.orbit[2]
            self.angle += self.spin * dt
            if self.orbit[2] <= 5.0 or self.age >= self.life:
                self.dead = True
            return

        if self.hold_t > 0.0 and self.age < self.hold_t:
            self.angle += self.spin * dt
            return

        self.vx += self.accel_x * dt
        self.vy += self.accel_y * dt
        self.base_x += self.vx * dt
        self.base_y += self.vy * dt

        if self.wave_amp > 0.0:
            off = math.sin(self.age * self.wave_freq + self.wave_phase) * self.wave_amp
            if self.wave_axis == "y":
                self.x = self.base_x
                self.y = self.base_y + off
            else:
                self.x = self.base_x + off
                self.y = self.base_y
        else:
            self.x = self.base_x
            self.y = self.base_y

        if self.shatter_floor > 0 and self.y >= box.bottom - 3 and self.vy > 0:
            cnt = self.shatter_floor
            for i in range(cnt):
                frac = (i / max(1, cnt - 1)) if cnt > 1 else 0.5
                ang = -math.pi * (0.14 + 0.72 * frac)
                spd = 74.0 + (i % 2) * 18.0
                spawn_out.append(Bullet(
                    self.x, box.bottom - 5, math.cos(ang) * spd, math.sin(ang) * spd,
                    accel_y=62.0, radius=2, kind="crimson" if self.kind == "crimson" else "white",
                    shape="diamond", life=1.8,
                ))
            self.dead = True
            return

        if self.bounce > 0:
            if self.x < box.left + 4 and self.vx < 0:
                self.vx = -self.vx
                self.x = self.base_x = box.left + 4
                self.bounce -= 1
            elif self.x > box.right - 4 and self.vx > 0:
                self.vx = -self.vx
                self.x = self.base_x = box.right - 4
                self.bounce -= 1
            if self.y < box.top + 4 and self.vy < 0:
                self.vy = -self.vy
                self.y = self.base_y = box.top + 4
                self.bounce -= 1
            elif self.y > box.bottom - 4 and self.vy > 0:
                self.vy = -self.vy
                self.y = self.base_y = box.bottom - 4
                self.bounce -= 1

        if self.split_at > 0.0 and not self.did_split and self.age >= self.split_at:
            self.did_split = True
            ang = math.atan2(self.vy, self.vx)
            spd = math.hypot(self.vx, self.vy) * 0.92
            for da in (-0.48, 0.0, 0.48):
                spawn_out.append(Bullet(
                    self.x, self.y, math.cos(ang + da) * spd, math.sin(ang + da) * spd,
                    radius=max(2, self.radius - 1), kind=self.kind, shape="diamond", life=2.0,
                ))
            self.dead = True
            return

        self.angle += self.spin * dt
        if self.age >= self.life:
            self.dead = True

    def hits_soul(self, sx, sy, soul_r, soul_moving: bool):
        if self.shape == "beam":
            if self.age < self.beam_telegraph:
                return False, False
            dx = self.beam_x2 - self.x
            dy = self.beam_y2 - self.y
            l2 = dx * dx + dy * dy
            if l2 < 1e-4:
                dist = math.hypot(sx - self.x, sy - self.y)
            else:
                t = max(0.0, min(1.0, ((sx - self.x) * dx + (sy - self.y) * dy) / l2))
                px = self.x + t * dx
                py = self.y + t * dy
                dist = math.hypot(sx - px, sy - py)
            hit_r = self.beam_thick * 0.5 + soul_r - 1.5
            graze_r = hit_r + 10.0
            if dist <= hit_r:
                if self.kind == "cyan" and not soul_moving:
                    return False, True
                if self.kind == "orange" and soul_moving:
                    return False, True
                return True, False
            return False, (dist <= graze_r)

        if self.shape == "rect":
            rx = abs(sx - self.x) - (self.w * 0.5 + soul_r - 1.5)
            ry = abs(sy - self.y) - (self.h * 0.5 + soul_r - 1.5)
            hit = (rx <= 0 and ry <= 0)
            graze = (rx <= 9 and ry <= 9) and not hit
        else:
            dist = math.hypot(sx - self.x, sy - self.y)
            hit = dist <= (self.radius + soul_r - 1.5)
            graze = (not hit) and dist <= (self.radius + soul_r + 10.0)

        if hit:
            if self.kind == "cyan" and not soul_moving:
                return False, True
            if self.kind == "orange" and soul_moving:
                return False, True
            return True, False
        return False, graze

    def draw(self, surf):
        col_map = {
            "white": (246, 246, 252),
            "cyan": COL_CYAN,
            "orange": COL_ORANGE,
            "crimson": (228, 52, 60),
            "beam": (246, 246, 252),
        }
        col = col_map.get(self.kind, (246, 246, 252))
        if self.shape == "beam":
            if self.age < self.beam_telegraph:
                prog = self.age / max(0.05, self.beam_telegraph)
                flash = int(self.age * 20) % 2 == 0
                if self.kind == "cyan":
                    warn_col = COL_CYAN
                elif self.kind == "orange":
                    warn_col = COL_ORANGE
                else:
                    warn_col = (242, 64, 72) if flash else (255, 198, 134)
                pygame.draw.line(surf, warn_col, (int(self.x), int(self.y)), (int(self.beam_x2), int(self.beam_y2)), 1 if prog < 0.72 else 2)
                pygame.draw.circle(surf, warn_col, (int(self.x), int(self.y)), 3)
            else:
                fade = 1.0 - (self.age - self.beam_telegraph) / max(0.05, self.beam_active) * 0.45
                thick = max(2, int(self.beam_thick * fade))
                pygame.draw.line(surf, col, (int(self.x), int(self.y)), (int(self.beam_x2), int(self.beam_y2)), thick + 2)
                pygame.draw.line(surf, (255, 255, 255), (int(self.x), int(self.y)), (int(self.beam_x2), int(self.beam_y2)), max(1, thick // 2))
            return

        ix, iy = int(self.x), int(self.y)
        if self.hold_t > 0.0 and self.age < self.hold_t:
            rr = max(4, int(11 * (1.0 - self.age / self.hold_t)))
            pygame.draw.circle(surf, (242, 74, 82), (ix, iy), rr, 1)
        if self.shape == "rect":
            r = pygame.Rect(ix - self.w // 2, iy - self.h // 2, self.w, self.h)
            pygame.draw.rect(surf, col, r)
            pygame.draw.rect(surf, (14, 14, 20), r, 1)
            if self.w >= 8 and self.h >= 8:
                pygame.draw.line(surf, (255, 255, 255), (r.left + 2, r.top + 2), (r.right - 3, r.top + 2), 1)
        elif self.shape == "diamond":
            rad = self.radius
            pts = [(ix, iy - rad - 1), (ix + rad, iy), (ix, iy + rad + 1), (ix - rad, iy)]
            pygame.draw.polygon(surf, col, pts)
            pygame.draw.polygon(surf, (16, 16, 24), pts, 1)
        elif self.shape == "star":
            r = self.radius + 1
            pts = []
            for i in range(8):
                a = self.angle + i * (math.pi / 4)
                rad = r if i % 2 == 0 else max(2, r // 2)
                pts.append((int(ix + math.cos(a) * rad), int(iy + math.sin(a) * rad)))
            pygame.draw.polygon(surf, col, pts)
        elif self.shape == "shard":
            ang = math.atan2(self.vy, self.vx) if (self.vx != 0 or self.vy != 0) else self.angle
            ca, sa = math.cos(ang), math.sin(ang)
            pa, pb = -sa, ca
            L = self.radius + 4
            W = max(2, self.radius - 1)
            pts = [
                (int(ix + ca * L), int(iy + sa * L)),
                (int(ix + pa * W), int(iy + pb * W)),
                (int(ix - ca * (L * 0.6)), int(iy - sa * (L * 0.6))),
                (int(ix - pa * W), int(iy - pb * W)),
            ]
            pygame.draw.polygon(surf, col, pts)
            pygame.draw.polygon(surf, (18, 18, 26), pts, 1)
        elif self.shape == "ring":
            pygame.draw.circle(surf, col, (ix, iy), self.radius, 2)
            pygame.draw.circle(surf, (255, 255, 255), (ix, iy), max(1, self.radius - 2))
        else:
            pygame.draw.circle(surf, (16, 16, 22), (ix, iy), self.radius + 1)
            pygame.draw.circle(surf, col, (ix, iy), self.radius)
            if self.radius >= 3:
                pygame.draw.circle(surf, (255, 255, 255), (ix - 1, iy - 1), max(1, self.radius // 2))


CENTER_ORIGIN_ATTACKS = {
    "clock_sweep", "frost_spiral", "dune_vortex", "broken_clock_overdrive",
}
GRAVITY_ATTACKS = {
    "furnace_gravity", "ore_cart_rush", "broken_furnace_eruption",
}


class BossBattle:
    """Master-Reworked Undertale/Deltarune Boss Battle Engine (Gravity Soul, Blackout Cones, Rotating Beams, 3 Phases, Dev Mode)."""

    def __init__(self, boss_id: str, save_data: dict, audio, sprites, allow_skip: bool = True, dev_mode: bool = False):
        self.boss_id = boss_id
        self.cfg = BOSS_CONFIGS[boss_id]
        self.save_data = save_data
        self.audio = audio
        self.sprites = sprites
        self.allow_skip = allow_skip
        self.dev_mode = dev_mode

        self.is_final = (boss_id == "final")
        self.is_broken_hearth = (boss_id == "broken_hearth")
        self.boss_hp = float(self.cfg["hp"])
        self.display_boss_hp = float(self.cfg["hp"])
        self.boss_max_hp = float(self.cfg["hp"])
        self.turn = 0
        self.give_count = 0
        self.soothed_next = False

        self.stats = get_player_stats(len(save_data["cleared_regions"]), save_data["weapon"])
        self.fade_stage = self.stats["fade_stage"]
        self.display_player_hp = float(save_data["hp"])

        # Start IMMEDIATELY in MENU so the player never has to press Enter just to select an action!
        self.state = "MENU"
        self.menu_idx = 0
        self.item_idx = 0
        self.give_up_ready = False
        self.give_up_morph_t = 0.0

        self.msg_text = self.cfg["intro_line"]
        self.msg_chars = 0.0
        self.msg_next_state = "MENU"
        self.msg_done_hold = 0.0

        # FIGHT precision timing bar
        self.bar_pos = 0.0
        self.bar_speed = 1.65
        self.bar_hit = False
        self.bar_trail = []
        self.bar_result_timer = 0.0
        self.slash_anim_t = 0.0
        self.boss_shake = 0.0
        self.boss_flash = 0.0
        self.boss_recoil_x = 0.0
        self.hit_sparks = []
        self.dmg_popup = None

        # Battle arena box (smoothly tweens size & supports live mid-attack compression!)
        self.menu_box = pygame.Rect(42, 130, 396, 74)
        self.box = self.menu_box.copy()
        self.target_box = self.menu_box.copy()
        self.box_shrink = (0.0, 0.0)
        self.box_min_size = (112, 64)

        # SOUL in dodge phase (Free 8-way OR Blue Gravity Platformer Mode!)
        self.soul_x = INTERNAL_W * 0.5
        self.soul_y = 166.0
        self.soul_vy = 0.0
        self.soul_grounded = False
        self.jump_held = False
        self.gravity_mode = False
        self.platforms = []
        self.soul_invuln = 0.0
        self.soul_moving = False
        self.soul_focusing = False
        self.graze_count = 0
        self.graze_rings = []
        self.screen_shake = 0.0
        self.dev_hit_banner_t = 0.0

        # Dodge phase attack state & signature boss mechanics
        self.attack_name = ""
        self.attack_timer = 0.0
        self.attack_duration = 7.5
        self.windup_dur = 0.44
        self.spawn_accum = 0.0
        self.sub_step = 0
        self.bullets = []
        self.warn_markers = []
        self.wind_vx = 0.0
        self.wind_vy = 0.0
        self.vortex_pull = 0.0
        self.blackout_mode = False
        self.spotlights = []
        self.pendulum_ang = 0.0
        self.pendulum_ang2 = 0.0

        # Hybrid Counter-Clash mechanic
        self.clash_active = False
        self.clash_pos = 0.0
        self.clash_hit = False
        self.clash_count = 0
        self.clash_feedback = ""
        self.clash_feedback_t = 0.0

        self.bg_motes = [
            [random.uniform(0, INTERNAL_W), random.uniform(0, 132), random.uniform(0.5, 1.5)]
            for _ in range(28)
        ]

        self.result = None
        self.end_timer = 0.0
        self.time_s = 0.0

        self.audio.play_sfx("boss_intro", 0.80)
        self.audio.play_ost(self.cfg["ost"], fade_ms=350)

    def _set_msg(self, text: str, next_state: str = "MENU"):
        self.msg_text = text
        self.msg_chars = 0.0
        self.msg_next_state = next_state
        self.msg_done_hold = 0.0
        self.state = "MSG"
        self.target_box = self.menu_box.copy()

    def _set_menu_prompt(self, text: str):
        self.msg_text = text
        self.msg_chars = 0.0
        self.msg_next_state = "MENU"
        self.state = "MENU"
        self.target_box = self.menu_box.copy()

    def _can_cleanse_now(self) -> bool:
        """Player MUST deplete boss HP to 0 before GIVE can finish the fight!"""
        if self.is_final:
            return False
        return self.boss_hp <= 0

    def _phase(self) -> int:
        if self.is_final:
            if self.turn >= 8:
                return 3
            if self.turn >= 4:
                return 2
            return 1
        frac = self.boss_hp / max(1.0, self.boss_max_hp)
        if frac <= 0.30:
            return 3
        if frac <= 0.65:
            return 2
        return 1

    def _is_phase2(self) -> bool:
        return self._phase() >= 2

    def _spawn_safe_bullet(self, bullet: Bullet, min_dist: float = 26.0):
        if bullet.shape != "beam" and bullet.orbit is None:
            if math.hypot(bullet.x - self.soul_x, bullet.y - self.soul_y) < min_dist:
                return
        self.bullets.append(bullet)

    def _spawn_hit_sparks(self, cx, cy, count=14, col=COL_GOLD):
        for _ in range(count):
            a = random.uniform(0, math.tau)
            spd = random.uniform(45, 165)
            c = random.choice([col, COL_WHITE, (226, 48, 56)])
            self.hit_sparks.append([float(cx), float(cy), math.cos(a) * spd, math.sin(a) * spd, random.uniform(0.22, 0.52), c])

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return

        if self.state == "MSG":
            plain_len = len(strip_tags(self.msg_text))
            if event.key in (pygame.K_x, pygame.K_BACKSPACE):
                if self.allow_skip:
                    self.msg_chars = float(plain_len)
            elif event.key in (pygame.K_RETURN, pygame.K_z, pygame.K_e, pygame.K_SPACE):
                if self.msg_chars < plain_len:
                    if self.allow_skip:
                        self.msg_chars = float(plain_len)
                else:
                    if self.msg_next_state == "DODGE":
                        self._start_dodge_phase()
                    elif self.msg_next_state == "VICTORY_FADE":
                        self.state = "VICTORY_FADE"
                        self.end_timer = 1.7
                        self.audio.play_sfx("color_bloom", 0.85)
                    elif self.msg_next_state == "GIVE_UP_TRANSFORM":
                        self.state = "GIVE_UP_TRANSFORM"
                        self.give_up_morph_t = 0.0
                        self.audio.stop_music(600)
                        self.audio.play_sfx("static_burst", 0.75)
                        self.audio.start_static_noise(0.32)
                    else:
                        self.state = self.msg_next_state

        elif self.state == "MENU":
            if self.give_up_ready:
                self.menu_idx = 1
                if event.key in (pygame.K_RETURN, pygame.K_z, pygame.K_e, pygame.K_SPACE):
                    self.audio.stop_static_noise(200)
                    self.audio.play_sfx("soul_crack", 0.65)
                    self.state = "GIVE_UP_TRIGGERED"
                    self.result = "give_up"
                return

            if event.key in (pygame.K_LEFT, pygame.K_a):
                self.menu_idx = (self.menu_idx - 1) % 4
                self.audio.play_sfx("blip_move")
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                self.menu_idx = (self.menu_idx + 1) % 4
                self.audio.play_sfx("blip_move")
            elif event.key in (pygame.K_RETURN, pygame.K_z, pygame.K_e, pygame.K_SPACE):
                self.audio.play_sfx("blip_select")
                if self.menu_idx == 0:  # FIGHT
                    if self._can_cleanse_now():
                        self.menu_idx = 1
                        self._set_menu_prompt("{gold}It's already split open. Select [GIVE].{/}")
                        return
                    self.state = "FIGHT_BAR"
                    self.bar_pos = -1.0
                    self.bar_hit = False
                    self.bar_trail = []
                    self.bar_result_timer = 0.0
                    ph = self._phase()
                    if self.is_broken_hearth:
                        self.bar_speed = 2.18 + (ph - 1) * 0.22
                    else:
                        self.bar_speed = 1.65 + (ph - 1) * 0.18 + (0.18 if self.boss_id in ("mountains", "desert", "final") else 0.0)
                elif self.menu_idx == 1:  # GIVE
                    self._do_give()
                elif self.menu_idx == 2:  # ITEM
                    avail = [i for i, it in enumerate(self.save_data["inventory"]) if it]
                    if not avail:
                        self._set_menu_prompt("Pockets are empty.")
                    else:
                        self.state = "ITEM_MENU"
                        self.item_idx = 0
                elif self.menu_idx == 3:  # CHECK
                    self._set_msg(self.cfg["check_text"], "MENU" if self._can_cleanse_now() else "DODGE")

        elif self.state == "ITEM_MENU":
            avail = [(i, it) for i, it in enumerate(self.save_data["inventory"]) if it]
            if not avail or event.key in (pygame.K_x, pygame.K_ESCAPE, pygame.K_BACKSPACE):
                self.audio.play_sfx("blip_cancel")
                self.state = "MENU"
                return
            if event.key in (pygame.K_UP, pygame.K_w, pygame.K_LEFT, pygame.K_a):
                self.item_idx = (self.item_idx - 1) % len(avail)
                self.audio.play_sfx("blip_move")
            elif event.key in (pygame.K_DOWN, pygame.K_s, pygame.K_RIGHT, pygame.K_d):
                self.item_idx = (self.item_idx + 1) % len(avail)
                self.audio.play_sfx("blip_move")
            elif event.key in (pygame.K_RETURN, pygame.K_z, pygame.K_e, pygame.K_SPACE):
                slot_i, item_id = avail[self.item_idx]
                item = ITEMS[item_id]
                self.save_data["inventory"][slot_i] = None
                nxt = "MENU" if self._can_cleanse_now() else "DODGE"
                if self.is_final and self.turn >= 6:
                    healed = max(8, item["heal"] // 4)
                    self.save_data["hp"] = min(self.stats["max_hp"], self.save_data["hp"] + healed)
                    self.audio.play_sfx("heal", 0.50)
                    self._set_msg(f"You swallow the {item['name']}. Tastes like dry dust. (+{healed} HP)", nxt)
                else:
                    healed = item["heal"]
                    self.save_data["hp"] = min(self.stats["max_hp"], self.save_data["hp"] + healed)
                    self.audio.play_sfx("heal", 0.85)
                    desc = item["faded_desc"] if self.fade_stage >= 3 else item["desc"]
                    self._set_msg(f"Used {item['name']} (+{healed} HP).\n{desc}", nxt)

        elif self.state == "FIGHT_BAR":
            if not self.bar_hit and event.key in (pygame.K_RETURN, pygame.K_z, pygame.K_e, pygame.K_SPACE, pygame.K_j):
                self._resolve_fight_bar()

        elif self.state == "DODGE":
            if self.clash_active and not self.clash_hit and event.key in (pygame.K_SPACE, pygame.K_z, pygame.K_j, pygame.K_RETURN):
                self._resolve_clash()

    def _resolve_fight_bar(self):
        self.bar_hit = True
        self.bar_result_timer = 0.72
        self.slash_anim_t = 0.36
        acc = max(0.0, 1.0 - abs(self.bar_pos))
        crit = acc >= 0.88
        base_atk = self.stats["attack"]

        if self.is_final:
            if self.turn >= 7:
                dmg = 0
                self.audio.play_sfx("slash", 0.40)
                self.dmg_popup = ["0", INTERNAL_W * 0.5, 68.0, -40.0, 0.78, COL_GRAY]
                self.boss_shake = 0.08
            elif self.turn >= 4:
                dmg = 3 if crit else 1
                self.audio.play_sfx("slash", 0.52)
                self.boss_hp = max(1.0, self.boss_hp - dmg)
                self.dmg_popup = [str(dmg), INTERNAL_W * 0.5, 68.0, -46.0, 0.78, COL_GRAY]
                self.boss_shake = 0.14
            else:
                dmg = max(10, int(base_atk * (0.75 + acc * 0.95) * (1.15 if crit else 1.0)))
                self.audio.play_sfx("crit_slash" if crit else "slash_hit", 0.8)
                self.boss_hp = max(1.0, self.boss_hp - dmg)
                self.dmg_popup = [f"{dmg}!" if crit else str(dmg), INTERNAL_W * 0.5, 68.0, -56.0, 0.80, COL_GOLD if crit else COL_WHITE]
                self.boss_shake = 0.24
                self.boss_flash = 0.15
                self.boss_recoil_x = 7.0
                self._spawn_hit_sparks(INTERNAL_W * 0.5, 62, 12, COL_WHITE)
            return

        # Heavily lowered boss damage: EVERY boss takes AT LEAST 16+ hits even at MAX crits!
        mult = 1.05 + acc * 1.85
        crit_mult = 1.20 if crit else 1.0
        if self.is_broken_hearth:
            # 10,000 HP endurance superboss: max ~328–357 per perfect crit -> 29+ hits at MAX!
            raw = int(base_atk * mult * 2.95 * crit_mult)
            cap = max(120, int(self.boss_max_hp / 28))
            dmg = max(30, min(cap, raw))
        else:
            # 1000–2100 HP bosses: max ~59–111 per perfect crit, hard-capped at HP/16 -> 17+ hits at MAX!
            raw = int(base_atk * mult * crit_mult)
            cap = max(20, int(self.boss_max_hp / 16))
            dmg = max(14, min(cap, raw))

        self.boss_hp = max(0.0, self.boss_hp - dmg)
        self.boss_shake = 0.34 if crit else 0.20
        self.boss_flash = 0.18
        self.boss_recoil_x = 10.0 if crit else 5.0
        self.screen_shake = 0.16 if crit else 0.08
        self.audio.play_sfx("crit_slash" if crit else "slash_hit", 0.9)
        self._spawn_hit_sparks(INTERNAL_W * 0.5, 62, 22 if crit else 12, COL_GOLD if crit else COL_RED)
        self.dmg_popup = [f"{dmg}!" if crit else str(dmg), INTERNAL_W * 0.5, 66.0, -64.0, 0.85, COL_GOLD if crit else COL_RED]

    def _do_give(self):
        if self._can_cleanse_now():
            if self.is_broken_hearth:
                self._set_msg("You reach into the snapped mainspring and pull the pin.\nThe gears stop.", "VICTORY_FADE")
            else:
                self._set_msg(f"You press both hands into the split frame of {self.cfg['name']}.\nThe casing gives way.", "VICTORY_FADE")
            return

        lines = self.cfg["give_lines"]
        line = lines[min(self.give_count, len(lines) - 1)]
        self.give_count += 1
        if self.is_broken_hearth:
            self.audio.play_sfx("blip_cancel", 0.75)
            self._set_msg(line, "DODGE")
        elif not self.is_final:
            # Cannot cheese via GIVE! Only slightly steadies next pattern; HP must reach 0 first.
            self.soothed_next = True
            self.audio.play_sfx("blip_cancel", 0.65)
            self._set_msg(line, "DODGE")
        else:
            self.audio.play_sfx("voice_loom_faded", 0.85)
            self._set_msg(line, "DODGE")

    def _resolve_clash(self):
        self.clash_hit = True
        acc = 1.0 - abs(self.clash_pos)
        if acc >= 0.68:
            if self.is_final:
                bonus = 0 if self.turn >= 7 else 1
            elif self.is_broken_hearth:
                bonus = min(380, max(220, int(self.stats["attack"] * 11.0)))
            else:
                cap = max(24, int(self.boss_max_hp / 18))
                bonus = min(cap, max(28, int(self.stats["attack"] * 2.2)))
            if not self.is_final:
                self.boss_hp = max(0.0, self.boss_hp - bonus)
            self.bullets = [b for b in self.bullets if b.shape == "beam" or math.hypot(b.x - self.soul_x, b.y - self.soul_y) > 76]
            self.clash_feedback = f"PARRY! -{bonus}" if not self.is_final else "CLASH"
            self.clash_feedback_t = 0.85
            self.boss_shake = 0.28
            self.boss_flash = 0.18
            self.boss_recoil_x = 10.0
            self.screen_shake = 0.15
            self._spawn_hit_sparks(INTERNAL_W * 0.5, 62, 22, COL_GOLD)
            self.audio.play_sfx("crit_slash", 0.9)
        else:
            self.clash_feedback = "MISSED"
            self.clash_feedback_t = 0.65
            self.audio.play_sfx("blip_cancel", 0.7)

    def _start_dodge_phase(self):
        self.state = "DODGE"
        attacks = self.cfg["attacks"]
        if self.is_final:
            # 12-turn escalation through all 8 bespoke corner-pressure patterns (ending on static_fadeout at turn 11!)
            if self.turn >= FINAL_GIVE_UP_TURN - 1:
                self.attack_name = "static_fadeout"
            else:
                seq_idx = self.turn % (len(attacks) - 1)
                self.attack_name = attacks[seq_idx]
        else:
            self.attack_name = attacks[self.turn % len(attacks)]

        self.turn += 1
        self.attack_timer = 0.0
        self.spawn_accum = 0.0
        self.sub_step = 0
        self.bullets = []
        self.warn_markers = []
        self.wind_vx = 0.0
        self.wind_vy = 0.0
        self.vortex_pull = 0.0
        self.blackout_mode = (self.attack_name == "headlamp_sweep")
        self.spotlights = []
        self.box_shrink = (0.0, 0.0)
        self.box_min_size = (112, 64)
        self.pendulum_ang = -1.15
        self.pendulum_ang2 = 1.15
        self.clash_active = False
        self.clash_hit = False
        self.clash_count = 0
        self.clash_feedback_t = 0.0

        # Signature per-attack box choreography!
        bw, bh = 186, 92
        if self.attack_name in ("ash_guillotine", "mine_chains"):
            bw, bh = 128, 96
        elif self.attack_name in ("furnace_gravity", "ore_cart_rush", "broken_furnace_eruption"):
            bw, bh = 238, 92
        elif self.attack_name in ("clock_sweep", "solar_eclipse", "dune_vortex", "frost_spiral", "broken_clock_overdrive"):
            bw, bh = 178, 92
        elif self.attack_name in ("blizzard_gale", "ribbon_whip", "pendulum_cage", "heat_shimmer", "broken_pendulum_frenzy"):
            bw, bh = 228, 90
        elif self.attack_name in ("icicle_cage", "broken_bell_apocalypse", "static_compression_grid"):
            bw, bh = 208, 94
            self.box_shrink = (11.0 if self.attack_name != "broken_bell_apocalypse" else 13.5, 3.2)
        elif self.is_final:
            bw, bh = 180, 90
        self.target_box = pygame.Rect(INTERNAL_W // 2 - bw // 2, 114, bw, bh)

        # Gravity Mode + One-way Steel Platforms!
        self.gravity_mode = (self.attack_name in GRAVITY_ATTACKS)
        self.soul_vy = 0.0
        self.soul_grounded = False
        self.jump_held = False
        self.platforms = []
        if self.attack_name == "furnace_gravity":
            self.platforms = [
                pygame.Rect(self.target_box.left + 32, self.target_box.bottom - 34, 56, 4),
                pygame.Rect(self.target_box.right - 88, self.target_box.bottom - 34, 56, 4),
            ]
        elif self.attack_name == "ore_cart_rush":
            self.platforms = [
                pygame.Rect(self.target_box.left + 16, self.target_box.bottom - 32, 74, 4),
                pygame.Rect(self.target_box.right - 90, self.target_box.bottom - 32, 74, 4),
                pygame.Rect(self.target_box.centerx - 36, self.target_box.bottom - 60, 72, 4),
            ]
        elif self.attack_name == "broken_furnace_eruption":
            self.platforms = [
                pygame.Rect(self.target_box.left + 22, self.target_box.bottom - 34, 52, 4),
                pygame.Rect(self.target_box.centerx - 26, self.target_box.bottom - 56, 52, 4),
                pygame.Rect(self.target_box.right - 74, self.target_box.bottom - 34, 52, 4),
            ]

        # Safe starting SOUL placement
        self.soul_x = float(self.target_box.centerx)
        if self.gravity_mode:
            self.soul_y = float(self.target_box.bottom - 7)
            self.soul_grounded = True
        elif self.attack_name in CENTER_ORIGIN_ATTACKS or self.attack_name in ("pendulum_cage", "broken_pendulum_frenzy"):
            self.soul_y = float(self.target_box.bottom - 16)
        else:
            self.soul_y = float(self.target_box.centery + 8)

        ph = self._phase()
        if self.is_broken_hearth:
            base_dur = 9.0 + (ph - 1) * 0.6
        elif self.is_final:
            base_dur = 7.4 if self.turn <= 8 else 6.8
        else:
            base_dur = 7.4 + (ph - 1) * 0.55
        if self.soothed_next:
            base_dur *= 0.90
        self.attack_duration = base_dur
        self.windup_dur = 0.30 if self.is_broken_hearth else (0.38 if ph >= 3 else 0.44)

    def _end_dodge_phase(self):
        self.bullets = []
        self.warn_markers = []
        self.wind_vx = 0.0
        self.wind_vy = 0.0
        self.vortex_pull = 0.0
        self.gravity_mode = False
        self.blackout_mode = False
        self.spotlights = []
        self.platforms = []
        self.box_shrink = (0.0, 0.0)
        self.soothed_next = False
        self.target_box = self.menu_box.copy()

        if self.is_final and self.turn >= FINAL_GIVE_UP_TURN:
            self._set_msg("{shake}Your hands drop to your sides. Nothing answers.{/}", "GIVE_UP_TRANSFORM")
            return

        if not self.is_final and self._can_cleanse_now():
            self.menu_idx = 1
            msg = (
                "{gold}Every spring snaps dead. Select [GIVE] to shut it down.{/}"
                if self.is_broken_hearth
                else f"{{gold}}{self.cfg['name']} splits open. Select [GIVE].{{/}}"
            )
            self._set_menu_prompt(msg)
            return

        lines = self.cfg["turn_lines"]
        idx = min(self.turn - 1, len(lines) - 1) if self.is_final else (self.turn - 1) % len(lines)
        self._set_menu_prompt(lines[idx])

    def update(self, dt: float, keys):
        self.time_s += dt
        if self.display_boss_hp > self.boss_hp:
            self.display_boss_hp = max(self.boss_hp, self.display_boss_hp - max(120.0, (self.display_boss_hp - self.boss_hp) * 5.0) * dt)
        else:
            self.display_boss_hp = self.boss_hp
        cur_p_hp = float(self.save_data["hp"])
        if self.display_player_hp > cur_p_hp:
            self.display_player_hp = max(cur_p_hp, self.display_player_hp - max(30.0, (self.display_player_hp - cur_p_hp) * 6.0) * dt)
        else:
            self.display_player_hp = cur_p_hp

        if self.boss_shake > 0:
            self.boss_shake = max(0.0, self.boss_shake - dt)
        if self.boss_flash > 0:
            self.boss_flash = max(0.0, self.boss_flash - dt)
        if abs(self.boss_recoil_x) > 0.1:
            self.boss_recoil_x *= max(0.0, 1.0 - 11.0 * dt)
        else:
            self.boss_recoil_x = 0.0
        if self.screen_shake > 0:
            self.screen_shake = max(0.0, self.screen_shake - dt)
        if self.slash_anim_t > 0:
            self.slash_anim_t = max(0.0, self.slash_anim_t - dt)
        if self.clash_feedback_t > 0:
            self.clash_feedback_t = max(0.0, self.clash_feedback_t - dt)
        if self.dev_hit_banner_t > 0:
            self.dev_hit_banner_t = max(0.0, self.dev_hit_banner_t - dt)

        if self.dmg_popup:
            self.dmg_popup[2] += self.dmg_popup[3] * dt
            self.dmg_popup[3] += 180.0 * dt
            self.dmg_popup[4] -= dt
            if self.dmg_popup[4] <= 0:
                self.dmg_popup = None

        for sp in self.hit_sparks:
            sp[0] += sp[2] * dt
            sp[1] += sp[3] * dt
            sp[3] += 95.0 * dt
            sp[4] -= dt
        self.hit_sparks = [sp for sp in self.hit_sparks if sp[4] > 0]

        for gr in self.graze_rings:
            gr[2] += 42.0 * dt
            gr[3] -= 520.0 * dt
        self.graze_rings = [gr for gr in self.graze_rings if gr[3] > 0]

        for m in self.bg_motes:
            if self.boss_id == "mountains":
                m[0] = (m[0] + 54.0 * m[2] * dt) % INTERNAL_W
                m[1] = (m[1] + 22.0 * m[2] * dt) % 132
            elif self.boss_id == "broken_hearth":
                m[1] = (m[1] - 34.0 * m[2] * dt) % 132
                m[0] = (m[0] + math.sin(self.time_s * 4.0 + m[2]) * 18.0 * dt) % INTERNAL_W
            elif self.boss_id == "desert":
                m[0] = (m[0] + 18.0 * m[2] * dt) % INTERNAL_W
                m[1] = (m[1] - 10.0 * m[2] * dt) % 132
            elif self.boss_id == "mines":
                m[1] = (m[1] - 14.0 * m[2] * dt) % 132
            else:
                m[1] = (m[1] + 10.0 * m[2] * dt) % 132

        for attr in ("x", "y", "width", "height"):
            cur = getattr(self.box, attr)
            tgt = getattr(self.target_box, attr)
            if abs(tgt - cur) <= 1:
                setattr(self.box, attr, tgt)
            else:
                setattr(self.box, attr, int(round(cur + (tgt - cur) * min(1.0, dt * 16.0))))

        if self.state in ("MSG", "MENU"):
            plain = strip_tags(self.msg_text)
            prev = int(self.msg_chars)
            if self.msg_chars < len(plain):
                self.msg_chars = min(float(len(plain)), self.msg_chars + 42.0 * dt)
                if int(self.msg_chars) > prev and plain[int(self.msg_chars) - 1] not in (" ", "\n"):
                    if int(self.msg_chars) % 2 == 1:
                        self.audio.play_sfx("voice_boss" if (self.is_final or self.is_broken_hearth) else "voice_narrator", 0.48)
            elif self.state == "MSG":
                self.msg_done_hold += dt

        if self.state == "FIGHT_BAR":
            if not self.bar_hit:
                self.bar_trail.append(self.bar_pos)
                if len(self.bar_trail) > 5:
                    self.bar_trail.pop(0)
                self.bar_pos += self.bar_speed * dt
                if self.bar_pos >= 1.0:
                    self.bar_hit = True
                    self.bar_result_timer = 0.55
                    self.dmg_popup = ["MISS", INTERNAL_W * 0.5, 68.0, -34.0, 0.65, COL_GRAY]
                    self.audio.play_sfx("blip_cancel", 0.7)
            else:
                self.bar_result_timer -= dt
                if self.bar_result_timer <= 0:
                    if not self.is_final and self.boss_hp <= 0:
                        self.menu_idx = 1
                        msg = (
                            "{gold}Every spring snaps dead. Select [GIVE] to shut it down.{/}"
                            if self.is_broken_hearth
                            else f"{{gold}}{self.cfg['name']} splits open. Select [GIVE].{{/}}"
                        )
                        self._set_menu_prompt(msg)
                    elif self.is_final and self.turn >= 7:
                        self._set_msg("Your blade goes straight through dead glass.", "DODGE")
                    else:
                        self._start_dodge_phase()

        elif self.state == "GIVE_UP_TRANSFORM":
            self.give_up_morph_t += dt
            self.screen_shake = 0.1
            if self.give_up_morph_t >= 2.2:
                self.audio.stop_static_noise(260)
                # Mourning Bliss begins ONLY at the exact moment [GIVE UP] appears!
                self.audio.play_ost("27_final_boss_phase2", fade_ms=1200, force_restart=True)
                self.give_up_ready = True
                self.menu_idx = 1
                self.state = "MENU"
                self.msg_text = "{shake}Nothing left to stand on.{/}"
                self.msg_chars = float(len(strip_tags(self.msg_text)))

        elif self.state == "VICTORY_FADE":
            self.end_timer -= dt
            if self.end_timer <= 0:
                self.result = "victory"

        elif self.state == "DODGE":
            self._update_dodge(dt, keys)

    def _update_dodge(self, dt: float, keys):
        self.attack_timer += dt
        if self.soul_invuln > 0:
            self.soul_invuln = max(0.0, self.soul_invuln - dt)

        for wm in self.warn_markers:
            wm[2] -= dt
        self.warn_markers = [wm for wm in self.warn_markers if wm[2] > 0]

        # Live mid-attack shrinking arena box (e.g. icicle_cage, broken_bell_apocalypse, static_compression_grid)!
        if self.attack_timer >= self.windup_dur and (self.box_shrink[0] > 0 or self.box_shrink[1] > 0):
            sw, sh = self.box_shrink
            min_w, min_h = self.box_min_size
            nw = max(min_w, int(self.target_box.width - sw * dt))
            nh = max(min_h, int(self.target_box.height - sh * dt))
            if nw != self.target_box.width or nh != self.target_box.height:
                cx0, cy0 = self.target_box.centerx, self.target_box.centery
                self.target_box = pygame.Rect(cx0 - nw // 2, cy0 - nh // 2, nw, nh)

        ix, iy = 0.0, 0.0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            ix -= 1.0
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            ix += 1.0
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            iy -= 1.0
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            iy += 1.0

        self.soul_focusing = bool(keys[pygame.K_x] or keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT])
        pad = 7

        if self.gravity_mode:
            # BLUE SOUL GRAVITY PLATFORMER PHYSICS (variable jump height + one-way iron ledges!)
            spd_x = 58.0 if self.soul_focusing else 118.0
            prev_x, prev_y = self.soul_x, self.soul_y
            self.soul_x += (ix * spd_x + self.wind_vx) * dt

            jump_down = bool(keys[pygame.K_w] or keys[pygame.K_UP] or keys[pygame.K_SPACE])
            drop_down = bool(keys[pygame.K_s] or keys[pygame.K_DOWN])
            if jump_down and self.soul_grounded and not self.jump_held:
                self.soul_vy = -212.0
                self.soul_grounded = False
                self.audio.play_sfx("blip_move", 0.35)
            elif not jump_down and self.soul_vy < -72.0:
                self.soul_vy *= 0.58
            self.jump_held = jump_down

            self.soul_vy = min(260.0, self.soul_vy + 560.0 * dt)
            self.soul_y += self.soul_vy * dt
            self.soul_grounded = False

            # Land on one-way iron platforms when falling (unless holding Down to drop through)
            if self.soul_vy >= 0 and not drop_down:
                for plat in self.platforms:
                    if plat.left - 4 <= self.soul_x <= plat.right + 4:
                        if prev_y + 5 <= plat.top + 3 and self.soul_y + 5 >= plat.top:
                            self.soul_y = float(plat.top - 5)
                            self.soul_vy = 0.0
                            self.soul_grounded = True
                            break

            # Floor & ceiling clamp
            if self.soul_y >= self.target_box.bottom - pad:
                self.soul_y = float(self.target_box.bottom - pad)
                self.soul_vy = 0.0
                self.soul_grounded = True
            elif self.soul_y < self.target_box.top + pad:
                self.soul_y = float(self.target_box.top + pad)
                if self.soul_vy < 0:
                    self.soul_vy = 0.0
            self.soul_x = max(self.target_box.left + pad, min(self.target_box.right - pad, self.soul_x))
            self.soul_moving = (abs(self.soul_x - prev_x) > 0.15 or abs(self.soul_y - prev_y) > 0.15)
        else:
            self.soul_moving = (ix != 0.0 or iy != 0.0)
            if self.soul_moving:
                mag = math.hypot(ix, iy)
                ix /= mag
                iy /= mag
            spd = 46.0 if self.soul_focusing else 114.0
            vx_tot = ix * spd + self.wind_vx
            vy_tot = iy * spd + self.wind_vy
            if self.vortex_pull != 0.0:
                vdx = self.target_box.centerx - self.soul_x
                vdy = self.target_box.centery - self.soul_y
                vd = max(12.0, math.hypot(vdx, vdy))
                vx_tot += (vdx / vd) * self.vortex_pull
                vy_tot += (vdy / vd) * self.vortex_pull
            self.soul_x += vx_tot * dt
            self.soul_y += vy_tot * dt
            self.soul_x = max(self.target_box.left + pad, min(self.target_box.right - pad, self.soul_x))
            self.soul_y = max(self.target_box.top + pad, min(self.target_box.bottom - pad, self.soul_y))

        if self.attack_timer >= self.windup_dur:
            self._spawn_attack_pattern(dt)

        if self.clash_active and not self.clash_hit:
            self.clash_pos += (1.60 if self.is_broken_hearth else 1.28) * dt
            if self.clash_pos >= 1.0:
                self.clash_active = False

        newly_spawned = []
        soul_r = 3.3 if self.is_final else 3.9
        for b in self.bullets:
            b.update(dt, self.target_box, newly_spawned)
            if b.dead:
                continue
            hit, graze = b.hits_soul(self.soul_x, self.soul_y, soul_r, self.soul_moving)
            if hit and self.soul_invuln <= 0:
                dmg = max(5, self.cfg["atk"] - (2 if self.soothed_next else 0))
                if self.dev_mode:
                    self.soul_invuln = 0.45
                    self.dev_hit_banner_t = 0.55
                    self.audio.play_sfx("player_hit", 0.45)
                    if b.shape != "beam":
                        b.dead = True
                else:
                    if self.is_final and self.turn >= 10 and self.save_data["hp"] - dmg <= 0:
                        self.save_data["hp"] = 1
                    else:
                        self.save_data["hp"] = max(0, int(self.save_data["hp"]) - dmg)
                    self.soul_invuln = 0.52 if self.is_final else 0.72
                    self.screen_shake = 0.20
                    self.audio.play_sfx("player_hit", 0.85)
                    if b.shape != "beam":
                        b.dead = True
                    if self.save_data["hp"] <= 0:
                        self.result = "defeat"
                        return
            elif graze and not b.grazed:
                b.grazed = True
                self.graze_count += 1
                self.graze_rings.append([self.soul_x, self.soul_y, 7.0, 230.0])
                self.audio.play_sfx("graze", 0.42)
                if self.graze_count % 6 == 0 and self.save_data["hp"] < self.stats["max_hp"]:
                    self.save_data["hp"] += 1

        self.bullets = [b for b in self.bullets if not b.dead] + newly_spawned

        if self.attack_timer >= self.attack_duration:
            self._end_dodge_phase()

    def _spawn_attack_pattern(self, dt: float):
        self.spawn_accum += dt
        b = self.target_box
        cx, cy = b.centerx, b.centery
        atk = self.attack_name
        ph = self._phase()
        p2 = (ph >= 2)
        p3 = (ph >= 3)
        diff = (0.92 if self.soothed_next else 1.0) * (1.0 + (ph - 1) * 0.16)

        # ==============================================================
        # BOSS 1: THE HOLLOW HEARTH — Clockwork Rhythm, Sweeping Hands, & Blue Gravity Furnace!
        # ==============================================================
        if atk == "clock_sweep":
            # REAL rotating clock-hand laser sweeps + opposing brass gear-tooth spirals!
            if self.spawn_accum >= 0.34 / diff:
                self.spawn_accum = 0.0
                self.sub_step += 1
                ang = -math.pi * 0.5 + self.sub_step * 0.38
                spokes = 5 if p3 else (4 if p2 else 3)
                for k in range(spokes):
                    a = ang + k * (math.tau / spokes)
                    ox, oy = cx + math.cos(a) * 11, cy + math.sin(a) * 11
                    self._spawn_safe_bullet(Bullet(ox, oy, math.cos(a) * (68 + ph * 6), math.sin(a) * (68 + ph * 6), radius=3, kind="crimson" if (p2 and k == 0) else "white", shape="diamond", life=2.6))
                if self.sub_step % (4 if p2 else 5) == 1:
                    # Sweeping minute-hand laser rotates smoothly around the dial!
                    la = -math.pi * 0.5 + (self.sub_step * 0.72)
                    rot_spd = (1.15 if (self.sub_step % 2 == 0) else -1.15) * (1.18 if p3 else 1.0)
                    self.bullets.append(Bullet(
                        cx, cy, shape="beam",
                        beam_x2=cx + math.cos(la) * 125, beam_y2=cy + math.sin(la) * 125,
                        beam_telegraph=0.58, beam_active=0.85, beam_thick=7, beam_rot_speed=rot_spd,
                    ))

        elif atk == "furnace_gravity":
            # BLUE SOUL GRAVITY PLATFORMER: jump over iron hearth grates + dodge overhead swinging sparks!
            if self.spawn_accum >= 0.62 / diff:
                self.spawn_accum = 0.0
                self.sub_step += 1
                from_left = (self.sub_step % 2 == 0)
                sx = b.left - 8 if from_left else b.right + 8
                vx = (98 + ph * 10) if from_left else -(98 + ph * 10)
                # Ground grate bar you must jump over (or climb onto a steel ledge!)
                bar_h = 22 if (self.sub_step % 3 != 0) else 32
                self.bullets.append(Bullet(sx, b.bottom - bar_h // 2 - 1, vx, 0, shape="rect", w=12, h=bar_h, kind="white", life=3.2))
                # Alternating upper-shelf sweep so you can't camp platforms!
                if self.sub_step % 3 == 0:
                    ux = b.right + 8 if from_left else b.left - 8
                    uvx = -vx * 0.92
                    self.bullets.append(Bullet(ux, b.bottom - 48, uvx, 0, shape="rect", w=14, h=12, kind="orange" if not p3 else "crimson", life=3.2))
                if p2 and self.sub_step % 2 == 1:
                    # Dropping ember from ceiling that shatters along the floor!
                    rx = max(b.left + 16, min(b.right - 16, self.soul_x + random.uniform(-22, 22)))
                    self.warn_markers.append([rx, b.top + 4, 0.34, 0.34, "drop"])
                    self.bullets.append(Bullet(rx, b.top - 3, 0, 52, accel_y=85, radius=3, kind="crimson", shape="shard", shatter_floor=3, life=2.4))

        elif atk == "bell_toll":
            # Twin belfry clapper drops + floor shockwaves + alternating counter-spinning chime rings!
            if self.spawn_accum >= 0.68 / diff:
                self.spawn_accum = 0.0
                self.sub_step += 1
                left_side = (self.sub_step % 2 == 0)
                ox = b.left + 20 if left_side else b.right - 20
                oy = b.top + 12
                self.warn_markers.append([ox, oy, 0.30, 0.30, "ring"])
                count = 12 if p3 else (10 if p2 else 9)
                spd = 72 + ph * 7
                for i in range(count):
                    a = i * (math.tau / count) + self.sub_step * 0.25
                    self._spawn_safe_bullet(Bullet(ox, oy, math.cos(a) * spd, math.sin(a) * spd, radius=3, shape="ring", life=3.2, bounce=1 if (p3 and i % 4 == 0) else 0))
                # Heavy vertical clapper slam + cyan/orange floor wave!
                if self.sub_step % 2 == 0:
                    kind = "cyan" if (self.sub_step // 2) % 2 == 0 else "orange"
                    self.bullets.append(Bullet(b.left - 4, cy, 94, 0, shape="rect", w=9, h=b.height - 6, kind=kind, life=2.8))

        elif atk == "ash_guillotine":
            # Tall narrow chimney box: alternating iron damper shutters leaving tight shifting shafts + floor-shattering coals!
            if self.spawn_accum >= 0.56 / diff:
                self.spawn_accum = 0.0
                self.sub_step += 1
                gap_x = b.left + 24 + ((self.sub_step * 43) % max(20, b.width - 48))
                gap_half = 17 if p3 else 19
                for px in range(b.left + 6, b.right - 4, 11):
                    if abs(px - gap_x) < gap_half:
                        continue
                    self.bullets.append(Bullet(px, b.top - 4, 0, 76 + ph * 8, shape="rect", w=10, h=8, life=2.4))
                # Side hover-snipe needle from chimney wall!
                if self.sub_step % 2 == 0:
                    fl = (self.sub_step % 4 == 0)
                    sx = b.left + 5 if fl else b.right - 5
                    sy = max(b.top + 14, min(b.bottom - 14, self.soul_y))
                    vx = (118 if fl else -118)
                    self.bullets.append(Bullet(sx, sy, vx, 0, radius=3, kind="crimson", shape="shard", hold_t=0.40, life=2.2))

        elif atk == "pendulum_cage":
            # Heavy iron pendulum arc + synced alternating cyan/orange sweeps + aimed wall chimes!
            spd_p = 2.45 + (ph - 1) * 0.35
            self.pendulum_ang = math.sin((self.attack_timer - self.windup_dur) * spd_p) * 1.18
            if self.spawn_accum >= 0.13 / diff:
                self.spawn_accum = 0.0
                self.sub_step += 1
                for seg in (22, 36, 50, 64):
                    px = cx + math.sin(self.pendulum_ang) * seg
                    py = b.top + math.cos(self.pendulum_ang) * seg
                    self._spawn_safe_bullet(Bullet(px, py, 0, 0, radius=4 if seg == 64 else 3, kind="crimson" if seg == 64 else "white", shape="ring" if seg == 64 else "circle", life=0.16), min_dist=14.0)
                if self.sub_step % 6 == 0:
                    fl = (self.sub_step % 12 == 0)
                    sx = b.left - 4 if fl else b.right + 4
                    sy = random.uniform(b.bottom - 34, b.bottom - 8)
                    self._spawn_safe_bullet(Bullet(sx, sy, (96 if fl else -96), 0, radius=3, shape="shard", life=2.8))
                if p2 and self.sub_step % 11 == 0:
                    kind = "cyan" if (self.sub_step // 11) % 2 == 0 else "orange"
                    self.bullets.append(Bullet(b.left - 4, cy, 98, 0, shape="rect", w=9, h=b.height - 6, kind=kind, life=2.8))

        elif atk == "hearth_clash":
            # Escalating belfry duel: twin corner bursts + TWO parry windows in P2/P3!
            if self.clash_count == 0 and self.attack_timer >= 2.2:
                self.clash_active = True
                self.clash_hit = False
                self.clash_pos = -1.0
                self.clash_count = 1
            elif p2 and self.clash_count == 1 and not self.clash_active and self.attack_timer >= 5.2:
                self.clash_active = True
                self.clash_hit = False
                self.clash_pos = -1.0
                self.clash_count = 2
            if self.spawn_accum >= 0.30 / diff:
                self.spawn_accum = 0.0
                self.sub_step += 1
                ox = b.left + 8 if self.sub_step % 2 == 0 else b.right - 8
                ang = math.atan2(self.soul_y - b.top, self.soul_x - ox)
                spread = (-0.26, 0.0, 0.26) if p2 else (-0.22, 0.22)
                for da in spread:
                    self._spawn_safe_bullet(Bullet(ox, b.top - 2, math.cos(ang + da) * (88 + ph * 6), math.sin(ang + da) * (88 + ph * 6), radius=3, kind="crimson" if da == 0 else "white", shape="shard", life=2.8))

        # ==============================================================
        # SECRET SUPERBOSS: BROKEN HEARTH (10,000 HP, 40 ATK — Count Down Overdrive!)
        # ==============================================================
        elif atk == "broken_clock_overdrive":
            if self.spawn_accum >= 0.18 / (1.0 + (ph - 1) * 0.12):
                self.spawn_accum = 0.0
                self.sub_step += 1
                ang1 = -math.pi * 0.5 + self.sub_step * 0.44
                ang2 = -math.pi * 0.5 - self.sub_step * 0.36
                for k in range(4):
                    a = ang1 + k * (math.pi * 0.5)
                    self._spawn_safe_bullet(Bullet(cx + math.cos(a) * 11, cy + math.sin(a) * 11, math.cos(a) * 104, math.sin(a) * 104, radius=3, kind="crimson" if k % 2 == 0 else "white", shape="diamond", life=2.2))
                if self.sub_step % 2 == 0:
                    for k in range(3):
                        a = ang2 + k * (math.tau / 3)
                        self._spawn_safe_bullet(Bullet(cx + math.cos(a) * 12, cy + math.sin(a) * 12, math.cos(a) * 84, math.sin(a) * 84, radius=3, shape="star", spin=9.0, life=2.2))
                if self.sub_step % 6 == 1:
                    # Counter-sweeping twin clock-hand beams!
                    for off, rdir in ((0.0, 1.45), (math.pi, 1.45)):
                        la = ang1 + off
                        self.bullets.append(Bullet(cx, cy, shape="beam", beam_x2=cx + math.cos(la) * 125, beam_y2=cy + math.sin(la) * 125, beam_telegraph=0.48, beam_active=0.78, beam_thick=8, beam_rot_speed=rdir))

        elif atk == "broken_dingaling_barrage":
            if self.spawn_accum >= 0.34 / (1.0 + (ph - 1) * 0.10):
                self.spawn_accum = 0.0
                self.sub_step += 1
                for side_i, ox in enumerate((b.left + 14, b.right - 14)):
                    oy = b.top + 10
                    self.warn_markers.append([ox, oy, 0.24, 0.24, "ring"])
                    for i in range(10):
                        a = i * (math.tau / 10) + self.sub_step * (0.28 if side_i == 0 else -0.28)
                        self._spawn_safe_bullet(Bullet(ox, oy, math.cos(a) * 94, math.sin(a) * 94, radius=3, kind="crimson" if i % 3 == 0 else "white", shape="ring", life=2.6, bounce=1 if i % 4 == 0 else 0))
                if self.sub_step % 3 == 0:
                    kind = "cyan" if (self.sub_step // 3) % 2 == 0 else "orange"
                    self.bullets.append(Bullet(b.left - 4, cy, 120, 0, shape="rect", w=10, h=b.height - 6, kind=kind, life=2.4))

        elif atk == "broken_furnace_eruption":
            # GRAVITY OVERDRIVE: multi-height jumping grate bars + shattering cinder bombs + horizontal beams!
            if self.spawn_accum >= 0.44 / (1.0 + (ph - 1) * 0.10):
                self.spawn_accum = 0.0
                self.sub_step += 1
                fl = (self.sub_step % 2 == 0)
                sx = b.left - 8 if fl else b.right + 8
                vx = 132 if fl else -132
                bar_h = 24 if (self.sub_step % 3 != 0) else 34
                self.bullets.append(Bullet(sx, b.bottom - bar_h // 2 - 1, vx, 0, shape="rect", w=12, h=bar_h, kind="crimson", life=2.6))
                rx = random.uniform(b.left + 16, b.right - 16)
                self.bullets.append(Bullet(rx, b.top - 3, random.uniform(-16, 16), 72, accel_y=92, radius=3, kind="white", shape="shard", shatter_floor=3, life=2.2))
                if self.sub_step % 3 == 0:
                    sy = b.bottom - (54 if self.sub_step % 6 == 0 else 28)
                    self.bullets.append(Bullet(b.left, sy, shape="beam", beam_x2=b.right, beam_y2=sy, beam_telegraph=0.46, beam_active=0.20, beam_thick=9))

        elif atk == "broken_pendulum_frenzy":
            t_p = self.attack_timer - self.windup_dur
            self.pendulum_ang = math.sin(t_p * 3.5) * 1.26
            self.pendulum_ang2 = -math.sin(t_p * 3.5) * 1.26
            if self.spawn_accum >= 0.10:
                self.spawn_accum = 0.0
                self.sub_step += 1
                for pang in (self.pendulum_ang, self.pendulum_ang2):
                    for seg in (22, 38, 54, 68):
                        px = cx + math.sin(pang) * seg
                        py = b.top + math.cos(pang) * seg
                        self._spawn_safe_bullet(Bullet(px, py, 0, 0, radius=4 if seg == 68 else 3, kind="crimson" if seg == 68 else "white", shape="ring" if seg == 68 else "circle", life=0.14), min_dist=14.0)
                if self.sub_step % 3 == 0:
                    fl = (self.sub_step % 6 == 0)
                    sx = b.left - 4 if fl else b.right + 4
                    sy = random.uniform(b.bottom - 30, b.bottom - 8)
                    self._spawn_safe_bullet(Bullet(sx, sy, 126 if fl else -126, 0, radius=3, shape="shard", life=2.4))

        elif atk == "broken_bell_apocalypse":
            if self.spawn_accum >= 0.28:
                self.spawn_accum = 0.0
                self.sub_step += 1
                a0 = self.sub_step * 0.38
                for i in range(10):
                    a = a0 + i * (math.tau / 10)
                    ox = cx + math.cos(a) * 96
                    oy = cy + math.sin(a) * 56
                    self._spawn_safe_bullet(Bullet(ox, oy, -math.cos(a) * 98, -math.sin(a) * 98, radius=3, kind="crimson" if i % 2 == 0 else "white", shape="shard", life=2.2))
                if self.sub_step % 3 == 0:
                    self.bullets.append(Bullet(b.left, b.top, shape="beam", beam_x2=b.right, beam_y2=b.bottom, beam_telegraph=0.44, beam_active=0.20, beam_thick=10))
                    self.bullets.append(Bullet(b.right, b.top, shape="beam", beam_x2=b.left, beam_y2=b.bottom, beam_telegraph=0.44, beam_active=0.20, beam_thick=10))

        elif atk == "broken_hearth_clash":
            if self.clash_count == 0 and self.attack_timer >= 2.0:
                self.clash_active = True
                self.clash_hit = False
                self.clash_pos = -1.0
                self.clash_count = 1
            elif self.clash_count == 1 and not self.clash_active and self.attack_timer >= 5.2:
                self.clash_active = True
                self.clash_hit = False
                self.clash_pos = -1.0
                self.clash_count = 2
            if self.spawn_accum >= 0.16:
                self.spawn_accum = 0.0
                self.sub_step += 1
                ox = b.left + 6 if self.sub_step % 2 == 0 else b.right - 6
                ang = math.atan2(self.soul_y - b.top, self.soul_x - ox)
                for da in (-0.26, 0.0, 0.26):
                    self._spawn_safe_bullet(Bullet(ox, b.top - 2, math.cos(ang + da) * 114, math.sin(ang + da) * 114, radius=3, kind="crimson" if da == 0 else "white", shape="shard", life=2.4))

        # ==============================================================
        # BOSS 2: THE SUNKEN CHORUS — Blackout Floodlights, Vertical Elevator, Shattering Stalactites, & Rail Carts!
        # ==============================================================
        elif atk == "headlamp_sweep":
            # BLACKOUT FLOODLIGHT ARENA: sweeping spotlight cones reveal bouncing quartz + locking floodlamp lasers!
            t_l = self.attack_timer
            self.spotlights = [
                (cx + math.sin(t_l * 1.9) * (b.width * 0.36), cy + math.cos(t_l * 1.3) * 24, 34),
                (cx - math.sin(t_l * 1.5 + 1.0) * (b.width * 0.38), cy - math.cos(t_l * 1.7) * 22, 30),
            ]
            if self.spawn_accum >= 0.50 / diff:
                self.spawn_accum = 0.0
                self.sub_step += 1
                mode = self.sub_step % 3
                if mode == 0:
                    sy = max(b.top + 10, min(b.bottom - 10, self.soul_y))
                    self.bullets.append(Bullet(b.left, sy, shape="beam", beam_x2=b.right, beam_y2=sy, beam_telegraph=0.56, beam_active=0.24, beam_thick=9))
                elif mode == 1:
                    sx = max(b.left + 10, min(b.right - 10, self.soul_x))
                    self.bullets.append(Bullet(sx, b.top, shape="beam", beam_x2=sx, beam_y2=b.bottom, beam_telegraph=0.56, beam_active=0.24, beam_thick=9))
                else:
                    # Sweeping searchlight beam from top center!
                    la = math.pi * 0.25 if (self.sub_step % 2 == 0) else math.pi * 0.75
                    rspd = 0.95 if (self.sub_step % 2 == 0) else -0.95
                    self.bullets.append(Bullet(cx, b.top, shape="beam", beam_x2=cx + math.cos(la) * 140, beam_y2=b.top + math.sin(la) * 140, beam_telegraph=0.55, beam_active=0.70, beam_thick=8, beam_rot_speed=rspd))
                # Bouncing mine crystal inside the dark!
                ang = random.uniform(-0.7, 0.7) + (0.0 if self.sub_step % 2 == 0 else math.pi)
                ox = b.left + 4 if self.sub_step % 2 == 0 else b.right - 4
                self._spawn_safe_bullet(Bullet(ox, random.uniform(b.top + 14, b.bottom - 14), math.cos(ang) * 76, math.sin(ang) * 76, radius=3, shape="diamond", bounce=2 if p2 else 1, life=3.6))

        elif atk == "mine_chains":
            # Tall elevator shaft: alternating spiked hoist-chains + falling shaft rubble!
            if self.spawn_accum >= 0.62 / diff:
                self.spawn_accum = 0.0
                self.sub_step += 1
                gap_y = b.top + 20 + ((self.sub_step * 31) % max(20, b.height - 40))
                fl = (self.sub_step % 2 == 0)
                sx = b.left - 6 if fl else b.right + 6
                vx = (86 + ph * 8) if fl else -(86 + ph * 8)
                for py in range(b.top + 7, b.bottom - 4, 11):
                    if abs(py - gap_y) < (16 if p3 else 18):
                        continue
                    self.bullets.append(Bullet(sx, py, vx, 0, shape="rect", w=9, h=9, life=2.6))
                # Falling mine-rock down the shaft
                rx = random.uniform(b.left + 12, b.right - 12)
                self.warn_markers.append([rx, b.top + 3, 0.30, 0.30, "drop"])
                self._spawn_safe_bullet(Bullet(rx, b.top - 4, 0, 62 + ph * 8, radius=3, kind="crimson" if p2 else "white", shape="shard", life=2.2))

        elif atk == "crystal_collapse":
            # Heavy overhead stalactites drop onto floor & SHATTER into upward amethyst splinters + orange mine waves!
            if self.spawn_accum >= 0.34 / diff:
                self.spawn_accum = 0.0
                self.sub_step += 1
                rx = random.uniform(b.left + 12, b.right - 12)
                self.warn_markers.append([rx, b.top + 4, 0.32, 0.32, "drop"])
                shatter_n = 4 if p3 else 3
                self._spawn_safe_bullet(Bullet(rx, b.top - 4, 0, 54, accel_y=96, radius=4, shape="shard", shatter_floor=shatter_n, life=2.4))
                if self.sub_step % 4 == 0:
                    kind = "orange" if (self.sub_step // 4) % 2 == 0 else "cyan"
                    self.bullets.append(Bullet(b.left - 4, b.bottom - 14, 102, 0, shape="rect", w=12, h=22, kind=kind, life=2.8))

        elif atk == "echo_choir":
            # Six rim floodlamp nodes fire timed musical canon waves + hover-sniping quartz needles!
            if self.spawn_accum >= 0.44 / diff:
                self.spawn_accum = 0.0
                self.sub_step += 1
                nodes = [
                    (b.left + 4, b.top + 14), (cx, b.top + 4), (b.right - 4, b.top + 14),
                    (b.right - 4, b.bottom - 14), (cx, b.bottom - 4), (b.left + 4, b.bottom - 14),
                ]
                ox, oy = nodes[self.sub_step % 6]
                self.warn_markers.append([ox, oy, 0.28, 0.28, "ring"])
                base_a = math.atan2(self.soul_y - oy, self.soul_x - ox)
                kind = "cyan" if self.sub_step % 5 == 0 else "white"
                fan = (-0.32, -0.16, 0.0, 0.16, 0.32) if p2 else (-0.28, 0.0, 0.28)
                for da in fan:
                    self._spawn_safe_bullet(Bullet(ox, oy, math.cos(base_a + da) * (82 + ph * 6), math.sin(base_a + da) * (82 + ph * 6), radius=3, kind=kind, shape="ring", life=3.0))

        elif atk == "ore_cart_rush":
            # BLUE SOUL GRAVITY + 3-TIER MINE RAIL CARTS! Hop between floor, side rails, and upper gantry!
            if self.spawn_accum >= 0.60 / diff:
                self.spawn_accum = 0.0
                self.sub_step += 1
                lanes = [b.bottom - 11, b.bottom - 42, b.bottom - 70]
                lane_y = lanes[self.sub_step % 3]
                fl = (self.sub_step % 2 == 0)
                sx = b.left - 12 if fl else b.right + 12
                vx = (132 + ph * 10) if fl else -(132 + ph * 10)
                # Flashing rail switch telegraph line + roaring iron cart!
                self.bullets.append(Bullet(b.left, lane_y, shape="beam", beam_x2=b.right, beam_y2=lane_y, beam_telegraph=0.40, beam_active=0.04, beam_thick=3))
                self.bullets.append(Bullet(sx, lane_y, vx, 0, shape="rect", w=20, h=14, kind="white", hold_t=0.32, life=2.8))
                if p2:
                    rx = random.uniform(b.left + 16, b.right - 16)
                    self._spawn_safe_bullet(Bullet(rx, b.top - 4, 0, 68, radius=3, kind="crimson", shape="diamond", life=2.4))

        elif atk == "chorus_clash":
            if self.clash_count == 0 and self.attack_timer >= 2.2:
                self.clash_active = True
                self.clash_hit = False
                self.clash_pos = -1.0
                self.clash_count = 1
            elif p2 and self.clash_count == 1 and not self.clash_active and self.attack_timer >= 5.3:
                self.clash_active = True
                self.clash_hit = False
                self.clash_pos = -1.0
                self.clash_count = 2
            if self.spawn_accum >= 0.40 / diff:
                self.spawn_accum = 0.0
                self.sub_step += 1
                cnt = 8 if p2 else 6
                for i in range(cnt):
                    a = i * (math.tau / cnt) + self.sub_step * 0.34
                    self._spawn_safe_bullet(Bullet(cx, b.top + 3, math.cos(a) * (76 + ph * 6), math.sin(a) * (76 + ph * 6), radius=3, shape="diamond", bounce=1 if (p3 and i % 3 == 0) else 0, life=3.0))

        # ==============================================================
        # BOSS 3: THE SHIVERING PEAK — Shifting 2D Compass Gales, Cross-Vane Beams, Double Helix, & Shrinking Cage!
        # ==============================================================
        elif atk == "blizzard_gale":
            # Compass shifts wind direction sharply every ~2.2s (East -> South-West -> West!)
            phase_w = int((self.attack_timer - self.windup_dur) / 2.2) % 3
            if phase_w == 0:
                self.wind_vx, self.wind_vy = 52.0, 0.0
            elif phase_w == 1:
                self.wind_vx, self.wind_vy = -48.0, 26.0
            else:
                self.wind_vx, self.wind_vy = 42.0, -24.0
            if self.spawn_accum >= 0.20 / diff:
                self.spawn_accum = 0.0
                self.sub_step += 1
                rx = random.uniform(b.left - 18, b.right + 18)
                self._spawn_safe_bullet(Bullet(rx, b.top - 4, self.wind_vx * 0.85, random.uniform(74, 96), radius=3, shape="shard", life=2.6))
                if self.sub_step % 7 == 0:
                    kind = "cyan" if (self.sub_step // 7) % 2 == 0 else "orange"
                    self.bullets.append(Bullet(b.left - 4, cy, 94, 0, shape="rect", w=9, h=b.height - 6, kind=kind, life=2.9))

        elif atk == "wing_cleave":
            # Scissoring weather-vane X / + laser locks + splitting frost-bombs along the cuts!
            if self.spawn_accum >= 0.50 / diff:
                self.spawn_accum = 0.0
                self.sub_step += 1
                if self.sub_step % 3 == 0:
                    kind = "cyan" if (self.sub_step // 3) % 2 == 0 else "orange"
                    self.bullets.append(Bullet(cx, b.top - 4, 0, 92, shape="rect", w=b.width - 8, h=9, kind=kind, life=2.4))
                elif self.sub_step % 2 == 0:
                    self.bullets.append(Bullet(b.left, b.top, shape="beam", beam_x2=b.right, beam_y2=b.bottom, beam_telegraph=0.56, beam_active=0.22, beam_thick=9))
                    self.bullets.append(Bullet(b.right, b.top, shape="beam", beam_x2=b.left, beam_y2=b.bottom, beam_telegraph=0.56, beam_active=0.22, beam_thick=9))
                else:
                    sy = max(b.top + 12, min(b.bottom - 12, self.soul_y))
                    sx = max(b.left + 14, min(b.right - 14, self.soul_x))
                    self.bullets.append(Bullet(b.left, sy, shape="beam", beam_x2=b.right, beam_y2=sy, beam_telegraph=0.56, beam_active=0.22, beam_thick=8))
                    self.bullets.append(Bullet(sx, b.top, shape="beam", beam_x2=sx, beam_y2=b.bottom, beam_telegraph=0.56, beam_active=0.22, beam_thick=8))
                if p2:
                    a = math.atan2(self.soul_y - b.top, self.soul_x - cx)
                    self._spawn_safe_bullet(Bullet(cx, b.top - 2, math.cos(a) * 86, math.sin(a) * 86, radius=4, shape="star", split_at=0.65, life=2.4))

        elif atk == "frost_spiral":
            # Twin counter-rotating double-helix frost vortices from center + side hover-lances!
            if self.spawn_accum >= 0.16 / diff:
                self.spawn_accum = 0.0
                self.sub_step += 1
                d1 = 1 if (self.attack_timer < self.attack_duration * 0.5) else -1
                ang1 = -math.pi * 0.5 + self.sub_step * 0.34 * d1
                ang2 = math.pi * 0.5 - self.sub_step * 0.28 * d1
                for k in (0, 1):
                    a = ang1 + k * math.pi
                    self._spawn_safe_bullet(Bullet(cx + math.cos(a) * 10, cy + math.sin(a) * 10, math.cos(a) * (72 + ph * 6), math.sin(a) * (72 + ph * 6), radius=3, shape="star", spin=5.5, life=2.5))
                if p2 and self.sub_step % 2 == 0:
                    a = ang2
                    self._spawn_safe_bullet(Bullet(cx + math.cos(a) * 10, cy + math.sin(a) * 10, math.cos(a) * 62, math.sin(a) * 62, radius=3, kind="cyan", shape="diamond", life=2.5))

        elif atk == "ribbon_whip":
            # Snaking crimson cloth ribbons from both sides + aimed hover-snipe icicle lances!
            if self.spawn_accum >= 0.18 / diff:
                self.spawn_accum = 0.0
                self.sub_step += 1
                fl = (self.sub_step % 2 == 0)
                sx = b.left - 4 if fl else b.right + 4
                vx = (94 + ph * 8) if fl else -(94 + ph * 8)
                base_y = b.top + 24 if fl else b.bottom - 24
                self._spawn_safe_bullet(Bullet(
                    sx, base_y, vx, 0, radius=3,
                    kind="crimson" if self.sub_step % 3 == 0 else "white",
                    shape="diamond", life=3.0,
                    wave_amp=16.0, wave_freq=6.0, wave_axis="y", wave_phase=self.sub_step * 0.48,
                ))
                if self.sub_step % 6 == 0:
                    ox = random.uniform(b.left + 16, b.right - 16)
                    ang = math.atan2(self.soul_y - (b.top + 6), self.soul_x - ox)
                    self.bullets.append(Bullet(ox, b.top + 6, math.cos(ang) * 116, math.sin(ang) * 116, radius=3, kind="crimson", shape="shard", hold_t=0.42, life=2.2))

        elif atk == "icicle_cage":
            # SHRINKING HYPOTHERMIA BOX: walls squeeze inward while splitting ice rings close in!
            if self.spawn_accum >= 0.50 / diff:
                self.spawn_accum = 0.0
                self.sub_step += 1
                cnt = 7 if p3 else 6
                for i in range(cnt):
                    a = self.sub_step * 0.36 + i * (math.tau / cnt)
                    ox = cx + math.cos(a) * (b.width * 0.55)
                    oy = cy + math.sin(a) * (b.height * 0.58)
                    va = math.atan2(self.soul_y - oy, self.soul_x - ox) + (0.24 if i % 2 else -0.24)
                    self._spawn_safe_bullet(Bullet(ox, oy, math.cos(va) * (76 + ph * 6), math.sin(va) * (76 + ph * 6), radius=3, shape="shard", life=2.5))
                if self.sub_step % 3 == 0:
                    self.bullets.append(Bullet(cx, b.top - 4, 0, 88, shape="rect", w=b.width - 6, h=8, kind="orange", life=2.5))

        elif atk == "summit_clash":
            self.wind_vx = 36.0 * math.cos(self.attack_timer * 1.1)
            if self.clash_count == 0 and self.attack_timer >= 2.2:
                self.clash_active = True
                self.clash_hit = False
                self.clash_pos = -1.0
                self.clash_count = 1
            elif p2 and self.clash_count == 1 and not self.clash_active and self.attack_timer >= 5.3:
                self.clash_active = True
                self.clash_hit = False
                self.clash_pos = -1.0
                self.clash_count = 2
            if self.spawn_accum >= 0.24 / diff:
                self.spawn_accum = 0.0
                sy = random.uniform(b.top + 8, b.bottom - 8)
                self._spawn_safe_bullet(Bullet(b.left - 4, sy, 102 + ph * 8, random.uniform(-14, 14), radius=3, shape="shard", life=2.8))

        # ==============================================================
        # BOSS 4: THE BLINDING MIRAGE — Collapsing Armillary Rings, Reflected Mirror Beams, & Gravity Vortex!
        # ==============================================================
        elif atk == "solar_eclipse":
            # TRUE COLLAPSING ARMILLARY RINGS: concentric spinning brass arcs with clear rotating safe gaps!
            if self.spawn_accum >= 0.92 / diff:
                self.spawn_accum = 0.0
                self.sub_step += 1
                gap_a = (self.sub_step * 1.45) % math.tau
                omega = (1.15 if self.sub_step % 2 == 0 else -1.15) * (1.2 if p3 else 1.0)
                vr = -(34.0 + ph * 4.0)
                beads = 16 if p2 else 14
                for i in range(beads):
                    a = i * (math.tau / beads)
                    # Leave a crisp ~58-degree safe gate in every collapsing ring!
                    da = abs((a - gap_a + math.pi) % math.tau - math.pi)
                    if da < 0.50:
                        continue
                    self.bullets.append(Bullet(
                        cx, cy, radius=3, kind="crimson" if (i % 4 == 0 and p2) else "white",
                        shape="diamond", life=3.6,
                        orbit=(cx, cy, 92.0, vr, a, omega),
                    ))
                if self.sub_step % 2 == 0:
                    la = gap_a + math.pi
                    self.bullets.append(Bullet(cx, cy, shape="beam", beam_x2=cx + math.cos(la) * 125, beam_y2=cy + math.sin(la) * 125, beam_telegraph=0.58, beam_active=0.55, beam_thick=7, beam_rot_speed=omega * 0.7))

        elif atk == "mirage_cross":
            # Bouncing starlight prisms + alternating sweeping cyan/orange sun-curtains + diagonal cross-beams!
            if self.spawn_accum >= 0.54 / diff:
                self.spawn_accum = 0.0
                self.sub_step += 1
                kind = "cyan" if self.sub_step % 2 == 0 else "orange"
                if self.sub_step % 4 < 2:
                    self.bullets.append(Bullet(b.left - 4, cy, 98, 0, shape="rect", w=10, h=b.height - 6, kind=kind, life=2.6))
                else:
                    self.bullets.append(Bullet(cx, b.top - 4, 0, 88, shape="rect", w=b.width - 6, h=10, kind=kind, life=2.6))
                a = math.atan2(self.soul_y - b.top, self.soul_x - cx)
                self._spawn_safe_bullet(Bullet(cx, b.top - 2, math.cos(a) * 90, math.sin(a) * 90, radius=4, shape="star", split_at=0.62, life=2.5))
                if p2 and self.sub_step % 2 == 1:
                    self.bullets.append(Bullet(b.left, b.top, shape="beam", beam_x2=b.right, beam_y2=b.bottom, beam_telegraph=0.56, beam_active=0.20, beam_thick=8))

        elif atk == "dune_vortex":
            # GRAVITY WHIRLPOOL PULL: center black-glass mirror pulls you in while orbital knives spin outward!
            self.vortex_pull = 38.0 + ph * 6.0
            if self.spawn_accum >= 0.42 / diff:
                self.spawn_accum = 0.0
                self.sub_step += 1
                a0 = self.sub_step * 0.38
                cnt = 8 if p2 else 7
                for i in range(cnt):
                    a = a0 + i * (math.tau / cnt)
                    ox = cx + math.cos(a) * 14
                    oy = cy + math.sin(a) * 14
                    # Spiral outward from the vortex core!
                    va = a + 0.45
                    self._spawn_safe_bullet(Bullet(ox, oy, math.cos(va) * (72 + ph * 6), math.sin(va) * (72 + ph * 6), radius=3, shape="shard", life=2.5))
                # Corner sandstone tablet hover-snipers!
                if self.sub_step % 3 == 0:
                    corners = [(b.left + 6, b.top + 6), (b.right - 6, b.top + 6), (b.left + 6, b.bottom - 6), (b.right - 6, b.bottom - 6)]
                    sx, sy = corners[(self.sub_step // 3) % 4]
                    ang = math.atan2(self.soul_y - sy, self.soul_x - sx)
                    self.bullets.append(Bullet(sx, sy, math.cos(ang) * 110, math.sin(ang) * 110, radius=3, kind="crimson", shape="star", spin=6.0, hold_t=0.40, life=2.4))

        elif atk == "astrolabe_lasers":
            # Sweeping rotating 4-spoke reticle crosshairs + counter-drifting star dust!
            if self.spawn_accum >= 0.84 / diff:
                self.spawn_accum = 0.0
                self.sub_step += 1
                base_a = self.sub_step * 0.48
                rspd = (0.85 if self.sub_step % 2 == 0 else -0.85) * (1.2 if p3 else 1.0)
                spokes = 4 if p2 else 2
                for k in range(spokes):
                    a = base_a + k * (math.tau / spokes)
                    self.bullets.append(Bullet(
                        cx, cy, shape="beam",
                        beam_x2=cx + math.cos(a) * 130, beam_y2=cy + math.sin(a) * 130,
                        beam_telegraph=0.60, beam_active=0.68, beam_thick=7, beam_rot_speed=rspd,
                    ))
                for _ in range(3):
                    self._spawn_safe_bullet(Bullet(random.uniform(b.left + 10, b.right - 10), b.bottom + 4, random.uniform(-16, 16), -66, radius=3, shape="diamond", life=2.6))

        elif atk == "heat_shimmer":
            # Counter-waving mirage sine ribbons + splitting top sun-pillars!
            if self.spawn_accum >= 0.20 / diff:
                self.spawn_accum = 0.0
                self.sub_step += 1
                fl = (self.sub_step % 2 == 0)
                sx = b.left - 4 if fl else b.right + 4
                vx = (88 + ph * 8) if fl else -(88 + ph * 8)
                self._spawn_safe_bullet(Bullet(
                    sx, cy, vx, 0, radius=3, shape="circle", life=3.0,
                    wave_amp=25.0, wave_freq=5.2, wave_axis="y", wave_phase=self.sub_step * 0.55,
                ))
                if self.sub_step % 5 == 0:
                    rx = max(b.left + 16, min(b.right - 16, self.soul_x + random.uniform(-24, 24)))
                    self._spawn_safe_bullet(Bullet(rx, b.top - 3, 0, 78, radius=4, kind="orange", shape="star", split_at=0.58, life=2.4))

        elif atk == "mirage_clash":
            if self.clash_count == 0 and self.attack_timer >= 2.2:
                self.clash_active = True
                self.clash_hit = False
                self.clash_pos = -1.0
                self.clash_count = 1
            elif p2 and self.clash_count == 1 and not self.clash_active and self.attack_timer >= 5.3:
                self.clash_active = True
                self.clash_hit = False
                self.clash_pos = -1.0
                self.clash_count = 2
            if self.spawn_accum >= 0.44 / diff:
                self.spawn_accum = 0.0
                self.sub_step += 1
                sy = max(b.top + 10, min(b.bottom - 10, self.soul_y))
                self.bullets.append(Bullet(b.left, sy, shape="beam", beam_x2=b.right, beam_y2=sy, beam_telegraph=0.56, beam_active=0.22, beam_thick=8))
                for _ in range(2):
                    self._spawn_safe_bullet(Bullet(random.uniform(b.left + 10, b.right - 10), b.top - 3, random.uniform(-18, 18), 86, radius=3, shape="star", life=2.5))

        # ==============================================================
        # FINAL BOSS: THE STATIC (8 Bespoke Corner-Pressure & Micromovement Patterns — ATK 9, 12-Turn Endurance!)
        # ==============================================================
        elif atk == "static_sweep_wall":
            if self.spawn_accum >= 0.48 / (1.0 + (ph - 1) * 0.08):
                self.spawn_accum = 0.0
                self.sub_step += 1
                fl = (self.sub_step % 4 < 2)
                gap_y = b.top + 15 if (self.sub_step % 2 == 0) else b.bottom - 15
                sx = b.left - 3 if fl else b.right + 3
                vx = (68 + ph * 5) if fl else -(68 + ph * 5)
                for py in range(b.top + 5, b.bottom - 3, 8):
                    if abs(py - gap_y) < 11:
                        continue
                    self.bullets.append(Bullet(sx, py, vx, 0, radius=2, shape="circle", life=3.2))
                for off in (-22, 0, 22):
                    self._spawn_safe_bullet(Bullet(cx + off, b.top - 3, 0, 60, radius=2, life=2.6))

        elif atk == "static_corner_vice":
            if self.spawn_accum >= 0.36 / (1.0 + (ph - 1) * 0.08):
                self.spawn_accum = 0.0
                self.sub_step += 1
                if self.sub_step % 4 == 1:
                    seal_left = ((self.sub_step // 4) % 2 == 0)
                    bx_m = b.left + b.width * (0.28 if seal_left else 0.72)
                    self.bullets.append(Bullet(bx_m, b.top, shape="beam", beam_x2=bx_m, beam_y2=b.bottom, beam_telegraph=0.62, beam_active=0.45, beam_thick=int(b.width * 0.42)))
                phase = (self.sub_step % 3) * 6
                for px in range(b.left + 8 + phase, b.right - 6, 17):
                    self._spawn_safe_bullet(Bullet(px, b.top - 3, 0, 56 + ph * 4, radius=2, shape="diamond", life=2.6))

        elif atk == "static_dead_channel":
            if not self.clash_active and not self.clash_hit and self.attack_timer >= 2.6:
                self.clash_active = True
                self.clash_pos = -1.0
            if self.spawn_accum >= 0.40 / (1.0 + (ph - 1) * 0.08):
                self.spawn_accum = 0.0
                self.sub_step += 1
                shift = (self.sub_step % 2) * 8
                if self.sub_step % 2 == 0:
                    for py in range(b.top + 6 + shift, b.bottom - 4, 16):
                        self.bullets.append(Bullet(b.left - 3, py, 68 + ph * 4, 0, radius=2, shape="circle", life=3.2))
                else:
                    for px in range(b.left + 6 + shift, b.right - 4, 18):
                        self.bullets.append(Bullet(px, b.top - 3, 0, 62 + ph * 4, radius=2, shape="circle", life=2.8))

        elif atk == "static_signal_crush":
            if self.spawn_accum >= 0.54 / (1.0 + (ph - 1) * 0.08):
                self.spawn_accum = 0.0
                self.sub_step += 1
                slit_x = b.left + 20 + ((self.sub_step * 47) % max(20, b.width - 40))
                slit_y = b.top + 16 + ((self.sub_step * 29) % max(18, b.height - 32))
                for px in range(b.left + 5, b.right - 4, 10):
                    if abs(px - slit_x) >= 12:
                        self.bullets.append(Bullet(px, b.top - 3, 0, 52 + ph * 4, radius=2, life=2.6))
                fl = (self.sub_step % 2 == 0)
                sx = b.left - 3 if fl else b.right + 3
                vx = (60 + ph * 4) if fl else -(60 + ph * 4)
                for py in range(b.top + 5, b.bottom - 4, 10):
                    if abs(py - slit_y) >= 12:
                        self.bullets.append(Bullet(sx, py, vx, 0, radius=2, life=3.4))

        elif atk == "static_whiteout_press":
            if self.spawn_accum >= 0.22 / (1.0 + (ph - 1) * 0.08):
                self.spawn_accum = 0.0
                self.sub_step += 1
                sweep = 0.5 + 0.45 * math.sin(self.attack_timer * 1.75)
                ox = b.left + b.width * sweep
                base_a = math.atan2(self.soul_y - b.top, self.soul_x - ox)
                for da in (-0.30, -0.15, 0.0, 0.15, 0.30):
                    self._spawn_safe_bullet(Bullet(ox, b.top - 2, math.cos(base_a + da) * 72, math.sin(base_a + da) * 72, radius=2, life=2.5))
                if self.sub_step % 4 == 0:
                    self.bullets.append(Bullet(b.left - 3, self.soul_y, 76, 0, radius=2, kind="cyan" if self.sub_step % 8 == 0 else "white", life=3.2))

        elif atk == "static_sync_cage":
            # Horizontal scanline bands + aimed corner cross-threads locking you into micro-pockets!
            if self.spawn_accum >= 0.44 / (1.0 + (ph - 1) * 0.08):
                self.spawn_accum = 0.0
                self.sub_step += 1
                if self.sub_step % 3 == 1:
                    # Horizontal scanline beam near player, forcing rapid micro-step up/down!
                    sy = max(b.top + 10, min(b.bottom - 10, self.soul_y))
                    self.bullets.append(Bullet(b.left, sy, shape="beam", beam_x2=b.right, beam_y2=sy, beam_telegraph=0.58, beam_active=0.22, beam_thick=7))
                # Corner diagonal micro-streams pinning you against the edges
                corners = [(b.left + 2, b.top + 2), (b.right - 2, b.top + 2), (b.left + 2, b.bottom - 2), (b.right - 2, b.bottom - 2)]
                sx, sy = corners[self.sub_step % 4]
                ang = math.atan2(self.soul_y - sy, self.soul_x - sx)
                for da in (-0.22, 0.0, 0.22):
                    self._spawn_safe_bullet(Bullet(sx, sy, math.cos(ang + da) * 70, math.sin(ang + da) * 70, radius=2, shape="diamond", life=3.0))

        elif atk == "static_compression_grid":
            # SHRINKING DEAD-SIGNAL BOX: walls compress slowly while interlocking horizontal & vertical threads close in!
            if self.spawn_accum >= 0.38:
                self.spawn_accum = 0.0
                self.sub_step += 1
                fl = (self.sub_step % 2 == 0)
                sx = b.left - 3 if fl else b.right + 3
                vx = 62 if fl else -62
                shift = (self.sub_step % 3) * 7
                for py in range(b.top + 6 + shift, b.bottom - 4, 20):
                    self._spawn_safe_bullet(Bullet(sx, py, vx, 0, radius=2, shape="circle", life=3.2))
                for px in range(b.left + 10 + shift, b.right - 6, 26):
                    self._spawn_safe_bullet(Bullet(px, b.top - 3, 0, 52, radius=2, shape="circle", life=2.6))

        else:  # static_fadeout — final 12th-turn deceleration into hollow silence right before GIVE UP!
            if self.attack_timer < self.attack_duration - 1.1 and self.spawn_accum >= 0.30:
                self.spawn_accum = 0.0
                self.sub_step += 1
                slow = max(0.24, 1.0 - self.attack_timer / self.attack_duration)
                shift = (self.sub_step % 2) * 10
                for px in range(b.left + 8 + shift, b.right - 6, 20):
                    self._spawn_safe_bullet(Bullet(px, b.top - 3, 0, 58 * slow, radius=2, life=2.8))
                for py in range(b.top + 8 + shift, b.bottom - 6, 18):
                    fl = (self.sub_step % 2 == 0)
                    self._spawn_safe_bullet(Bullet(b.left - 3 if fl else b.right + 3, py, (64 if fl else -64) * slow, 0, radius=2, life=3.4))

    def _draw_broken_hearth(self, surf: pygame.Surface, cx: int, cy: int, time_ms: int, flash: bool = False, alpha: int = 255):
        """Count Down–inspired constantly moving multi-part mechanical clock-furnace renderer!"""
        parts = self.sprites.broken_hearth_parts
        t = self.time_s
        p2 = self._is_phase2()
        spd_mult = 1.65 if p2 else 1.0

        # Ticking shudder pulse every ~0.35s like an overwound clockwork automaton!
        tick_kick = 2 if (int(t * (6.0 if p2 else 3.8)) % 2 == 0) else 0
        j_x = int(math.sin(t * 22.0) * (2.2 if p2 else 1.2))
        j_y = int(math.sin(t * 3.8) * 3.0) - tick_kick

        # 1. Twin counter-rotating exposed brass cogwheels behind the shoulders!
        ang_l = (t * 145.0 * spd_mult) % 360
        ang_r = (-t * 165.0 * spd_mult) % 360
        g_l = pygame.transform.rotate(parts["gear"], ang_l)
        g_r = pygame.transform.rotate(parts["gear"], ang_r)
        if alpha < 255:
            g_l.set_alpha(alpha)
            g_r.set_alpha(alpha)
        surf.blit(g_l, (cx - 48 + j_x - g_l.get_width() // 2, cy - 22 + j_y - g_l.get_height() // 2))
        surf.blit(g_r, (cx + 48 + j_x - g_r.get_width() // 2, cy - 22 + j_y - g_r.get_height() // 2))

        # 2. Twin independently swinging brass Ding-A-Ling bells on live iron chains!
        bell_base = parts["bell"]
        for side in (-1, 1):
            anchor_x = cx + side * 44 + j_x
            anchor_y = cy - 22 + j_y
            swing = math.sin(t * 4.4 * spd_mult + (0.0 if side < 0 else 1.6)) * 0.55
            orbit_bob = math.cos(t * 8.8 * spd_mult + side) * 5.0
            bx = int(cx + side * 74 + math.sin(swing) * 14 + j_x)
            by = int(cy + 4 + orbit_bob + j_y)
            # Articulated chain links from hull bracket to swinging bell
            for ci in range(5):
                f_c = ci / 4.0
                lx = int(anchor_x + (bx - anchor_x) * f_c)
                ly = int(anchor_y + (by - 12 - anchor_y) * f_c)
                pygame.draw.circle(surf, (186, 152, 92), (lx, ly), 2, 1)
            rot_bell = pygame.transform.rotate(bell_base, math.degrees(-swing) * 0.75)
            if flash:
                rot_bell = rot_bell.copy()
                rot_bell.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGB_ADD)
            if alpha < 255:
                rot_bell.set_alpha(alpha)
            surf.blit(rot_bell, (bx - rot_bell.get_width() // 2, by - rot_bell.get_height() // 2))

        # 3. Shattered brick-and-iron clocktower hull
        hull_list = parts["hull"]
        hull = hull_list[(time_ms // (130 if p2 else 200)) % len(hull_list)]
        if flash:
            hull = hull.copy()
            hull.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGB_ADD)
        if alpha < 255:
            hull = hull.copy()
            hull.set_alpha(alpha)
        hx = cx - hull.get_width() // 2 + j_x
        hy = cy - hull.get_height() // 2 + j_y
        surf.blit(hull, (hx, hy))

        # 4. Live spinning / ticking clock hands on the center dial!
        dial_x, dial_y = hx + 72, hy + 48
        sec_a = t * 5.6 * spd_mult - math.pi * 0.5
        min_a = (int(t * 2.5 * spd_mult) * 0.42) - math.pi * 0.5
        hr_a = -t * 0.85 * spd_mult
        pygame.draw.line(surf, (238, 224, 186), (dial_x, dial_y), (int(dial_x + math.cos(hr_a) * 11), int(dial_y + math.sin(hr_a) * 11)), 2)
        pygame.draw.line(surf, (250, 248, 242), (dial_x, dial_y), (int(dial_x + math.cos(min_a) * 16), int(dial_y + math.sin(min_a) * 16)), 2)
        pygame.draw.line(surf, (242, 48, 54), (dial_x, dial_y), (int(dial_x + math.cos(sec_a) * 19), int(dial_y + math.sin(sec_a) * 19)), 1)
        pygame.draw.circle(surf, (255, 232, 168), (dial_x, dial_y), 3)

        # 5. Chattering cast-iron hearth grate jaw bobbing rapidly up and down!
        jaw_off = int(abs(math.sin(t * 9.5 * spd_mult)) * 7)
        jaw = parts["jaw"]
        if flash:
            jaw = jaw.copy()
            jaw.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGB_ADD)
        if alpha < 255:
            jaw = jaw.copy()
            jaw.set_alpha(alpha)
        surf.blit(jaw, (dial_x - jaw.get_width() // 2, hy + 74 + jaw_off))

    def _draw_arena_background(self, surf: pygame.Surface, time_ms: int):
        p2 = self._is_phase2()
        bg_tints = {
            "village": (12, 10, 14),
            "broken_hearth": (20, 8, 10),
            "mines": (10, 9, 16),
            "mountains": (9, 12, 18),
            "desert": (14, 12, 10),
            "final": (6, 6, 8),
        }
        surf.fill(bg_tints.get(self.boss_id, COL_BLACK))

        line_c = (44, 18, 22) if self.is_broken_hearth else ((32, 22, 28) if (p2 and not self.is_final) else (20, 20, 28))
        if self.is_final:
            line_c = (24, 24, 30)
        horizon_y = 112
        for gy in (24, 48, 72, 94, horizon_y):
            pygame.draw.line(surf, line_c, (0, gy), (INTERNAL_W, gy))
        scroll_spd = 0.045 if self.is_broken_hearth else 0.015
        scroll = int((time_ms * scroll_spd) % 32)
        for gx in range(-32, INTERNAL_W + 64, 32):
            top_x = INTERNAL_W // 2 + int((gx - INTERNAL_W // 2) * 0.55)
            pygame.draw.line(surf, line_c, (top_x, 0), (gx + scroll - 16, horizon_y))

        mote_col = {
            "village": (126, 66, 70) if p2 else (78, 76, 86),
            "broken_hearth": (236, 78, 56),
            "mines": (118, 96, 174),
            "mountains": (146, 172, 206),
            "desert": (176, 158, 124),
            "final": (118, 118, 128),
        }.get(self.boss_id, (86, 86, 98))
        for mx, my, ms in self.bg_motes:
            if self.boss_id == "mountains":
                pygame.draw.line(surf, mote_col, (int(mx), int(my)), (int(mx + 6 * ms), int(my + 2)), 1)
            else:
                pygame.draw.rect(surf, mote_col, (int(mx), int(my), 2, 2))

        if self.is_final:
            sy = int((time_ms * 0.09) % 126)
            pygame.draw.line(surf, (38, 38, 46), (0, sy), (INTERNAL_W, sy))

    def _draw_button_icon(self, surf, idx: int, x: int, y: int, col):
        if idx == 0:
            pygame.draw.line(surf, col, (x, y + 6), (x + 6, y), 2)
            pygame.draw.line(surf, col, (x + 1, y + 3), (x + 4, y + 6), 1)
        elif idx == 1:
            pygame.draw.polygon(surf, col, [(x + 3, y), (x + 6, y + 3), (x + 3, y + 6), (x, y + 3)])
        elif idx == 2:
            pygame.draw.rect(surf, col, (x + 1, y + 2, 5, 5), 1)
            pygame.draw.rect(surf, col, (x + 2, y, 3, 2))
        else:
            pygame.draw.ellipse(surf, col, (x, y + 1, 7, 5), 1)
            pygame.draw.rect(surf, col, (x + 3, y + 3, 2, 2))

    def draw(self, surf: pygame.Surface, time_ms: int):
        font = get_font()
        self._draw_arena_background(surf, time_ms)

        shake_x = random.randint(-2, 2) if self.screen_shake > 0 else 0
        shake_y = random.randint(-2, 2) if self.screen_shake > 0 else 0
        b_shake_x = random.randint(-4, 4) if self.boss_shake > 0 else 0

        if self.is_broken_hearth:
            alpha = max(0, int(self.end_timer / 1.7 * 255)) if self.state == "VICTORY_FADE" else 255
            self._draw_broken_hearth(
                surf,
                INTERNAL_W // 2 + b_shake_x + int(self.boss_recoil_x) + shake_x,
                60 + shake_y,
                time_ms,
                flash=(self.boss_flash > 0),
                alpha=alpha,
            )
        else:
            b_entry = self.sprites.bosses[self.boss_id]
            if isinstance(b_entry, list):
                frame_speed = 210 if self._is_phase2() else 340
                bspr = b_entry[(time_ms // frame_speed) % len(b_entry)]
            else:
                bspr = b_entry

            float_y = int(math.sin(self.time_s * (3.0 if self._is_phase2() else 2.1)) * 3)
            bx = INTERNAL_W // 2 - bspr.get_width() // 2 + b_shake_x + int(self.boss_recoil_x) + shake_x
            base_by = 4 if self.is_final else 10
            by = base_by + float_y + shake_y

            if self._is_phase2() and self.state != "VICTORY_FADE":
                pulse = 18 + int(10 * math.sin(self.time_s * 5.0))
                aura = pygame.Surface((bspr.get_width() + 20, bspr.get_height() + 14), pygame.SRCALPHA)
                ac = (180, 28, 36, pulse) if not self.is_final else (210, 210, 224, pulse)
                pygame.draw.ellipse(aura, ac, aura.get_rect())
                surf.blit(aura, (bx - 10, by - 7))

            if self.state == "VICTORY_FADE":
                fade_spr = bspr.copy()
                fade_spr.set_alpha(max(0, int(self.end_timer / 1.7 * 255)))
                surf.blit(fade_spr, (bx, by))
            elif self.boss_flash > 0:
                fl = bspr.copy()
                fl.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGB_ADD)
                surf.blit(fl, (bx, by))
            else:
                surf.blit(bspr, (bx, by))

        # Slash animation across boss
        if self.slash_anim_t > 0:
            prog = 1.0 - self.slash_anim_t / 0.36
            f_idx = min(3, int(prog * 4))
            sl = pygame.transform.scale(self.sprites.slash["right"][f_idx], (68, 68))
            sl = pygame.transform.rotate(sl, -35)
            surf.blit(sl, (INTERNAL_W // 2 - sl.get_width() // 2, 58 - sl.get_height() // 2))

        for sp in self.hit_sparks:
            pygame.draw.rect(surf, sp[5], (int(sp[0]), int(sp[1]), 2, 2))

        if self.dmg_popup:
            txt, px, py, _, _, col = self.dmg_popup
            font.draw(surf, txt, int(px), int(py), color=col, scale=2, center_x=True)

        # Compact Top-Left Boss Plaque (clean HP bar with Phase 2 & Phase 3 notches — no GIVE shortcut pips!)
        plaque_w = 140
        plaque_h = 26
        plaque = pygame.Rect(8, 6, plaque_w, plaque_h)
        pov = pygame.Surface((plaque.w, plaque.h), pygame.SRCALPHA)
        pov.fill((8, 8, 12, 188))
        surf.blit(pov, plaque.topleft)
        b_edge = (220, 56, 62) if self.is_broken_hearth else (COL_GOLD if self._can_cleanse_now() else (92, 92, 108))
        pygame.draw.rect(surf, b_edge, plaque, 1)
        font.draw(surf, self.cfg["name"], 13, 9, color=(248, 198, 134) if self.is_broken_hearth else COL_WHITE, scale=1, shadow=False)

        if not self.is_final:
            bar_x, bar_y, bar_w, bar_h = 13, 19, 92, 6
            pygame.draw.rect(surf, (24, 14, 18), (bar_x, bar_y, bar_w, bar_h))
            tr_w = int(bar_w * max(0.0, self.display_boss_hp / self.boss_max_hp))
            hp_w = int(bar_w * max(0.0, self.boss_hp / self.boss_max_hp))
            if tr_w > hp_w:
                pygame.draw.rect(surf, (244, 232, 198), (bar_x, bar_y, tr_w, bar_h))
            pygame.draw.rect(surf, (206, 38, 48), (bar_x, bar_y, hp_w, bar_h))
            pygame.draw.line(surf, (242, 92, 98), (bar_x, bar_y), (bar_x + max(0, hp_w - 1), bar_y))
            # Phase 2 (65%) & Phase 3 (30%) threshold notches on HP bar
            for frac in (0.30, 0.65):
                nx_p = bar_x + int(bar_w * frac)
                pygame.draw.line(surf, (10, 10, 14), (nx_p, bar_y), (nx_p, bar_y + bar_h - 1))
            pygame.draw.rect(surf, (196, 196, 210), (bar_x, bar_y, bar_w, bar_h), 1)
            hp_lbl = "OPEN" if self._can_cleanse_now() else f"{int(self.boss_hp)}"
            font.draw(surf, hp_lbl, bar_x + bar_w + 4, 18, color=COL_GOLD if self._can_cleanse_now() else COL_GRAY, scale=1, shadow=False)
        else:
            font.draw(surf, "HP ??? / ???", 13, 19, color=COL_GRAY, scale=1, shadow=False)

        # DEV MODE top-right badge!
        if self.dev_mode:
            tag = "DEV: HIT!" if self.dev_hit_banner_t > 0 else "DEV: CAN'T DIE"
            tc = COL_ORANGE if self.dev_hit_banner_t > 0 else COL_CYAN
            tw = font.measure_plain(tag, 1)
            font.draw(surf, tag, INTERNAL_W - tw - 10, 18, color=tc, scale=1, shadow=True)

        # Battle Box
        draw_box = self.box.move(shake_x, shake_y)
        pygame.draw.rect(surf, COL_BLACK, draw_box)
        pygame.draw.rect(surf, (236, 176, 112) if self.is_broken_hearth else COL_WHITE, draw_box, 2)
        pygame.draw.rect(surf, (44, 44, 56), draw_box.inflate(-6, -6), 1)

        if self.state in ("MSG", "MENU", "GIVE_UP_TRANSFORM"):
            font.draw(
                surf,
                "* " + self.msg_text,
                draw_box.x + 12,
                draw_box.y + 10,
                color=COL_WHITE,
                scale=1,
                max_width=draw_box.width - 24,
                max_chars=int(self.msg_chars) + 2,
                time_ms=time_ms,
                line_spacing=4,
            )
            if self.state == "MSG" and self.msg_chars >= len(strip_tags(self.msg_text)):
                bob = 1 if (time_ms // 300) % 2 == 0 else 0
                pygame.draw.polygon(
                    surf, COL_GOLD if self._can_cleanse_now() else COL_WHITE,
                    [(draw_box.right - 14, draw_box.bottom - 11 + bob), (draw_box.right - 8, draw_box.bottom - 11 + bob), (draw_box.right - 11, draw_box.bottom - 7 + bob)],
                )
            if self.state == "GIVE_UP_TRANSFORM":
                st = generate_tv_static_surface(draw_box.width - 4, draw_box.height - 4, 3)
                st.set_alpha(int(120 + 80 * math.sin(self.give_up_morph_t * 16)))
                surf.blit(st, (draw_box.x + 2, draw_box.y + 2))

        elif self.state == "ITEM_MENU":
            avail = [(i, it) for i, it in enumerate(self.save_data["inventory"]) if it]
            for idx, (_, item_id) in enumerate(avail):
                it = ITEMS[item_id]
                col_x = draw_box.x + 22 + (idx % 2) * 188
                row_y = draw_box.y + 11 + (idx // 2) * 20
                if idx == self.item_idx:
                    surf.blit(self.sprites.souls[self.fade_stage], (col_x - 14, row_y + 1))
                    c = COL_GOLD
                else:
                    c = COL_WHITE
                if item_id in self.sprites.items:
                    surf.blit(self.sprites.items[item_id], (col_x, row_y - 3))
                    tx_off = 20
                else:
                    tx_off = 0
                font.draw(surf, f"{it['name']} (+{it['heal']})", col_x + tx_off, row_y + 1, color=c, scale=1)
            font.draw(surf, "[X] Back", draw_box.right - 56, draw_box.bottom - 13, color=COL_GRAY, scale=1)

        elif self.state == "FIGHT_BAR":
            bar_r = pygame.Rect(draw_box.x + 22, draw_box.centery - 12, draw_box.width - 44, 28)
            pygame.draw.rect(surf, (16, 16, 24), bar_r)
            pygame.draw.rect(surf, (92, 34, 42), bar_r.inflate(-16, -4))
            pygame.draw.rect(surf, (186, 114, 46), bar_r.inflate(-132, -4))
            crit_w = 24 if self.is_broken_hearth else 28
            pygame.draw.rect(surf, COL_GOLD, (bar_r.centerx - crit_w // 2, bar_r.y + 2, crit_w, bar_r.height - 4))
            pygame.draw.line(surf, COL_WHITE, (bar_r.centerx, bar_r.y), (bar_r.centerx, bar_r.bottom), 1)
            pygame.draw.rect(surf, COL_WHITE, bar_r, 1)
            for ti, tpos in enumerate(self.bar_trail):
                tx = int(bar_r.centerx + tpos * (bar_r.width * 0.5))
                ts = pygame.Surface((4, bar_r.height + 4), pygame.SRCALPHA)
                ts.fill((220, 224, 255, 35 + ti * 24))
                surf.blit(ts, (tx - 2, bar_r.y - 2))
            nx = int(bar_r.centerx + self.bar_pos * (bar_r.width * 0.5))
            pygame.draw.rect(surf, COL_WHITE, (nx - 3, bar_r.y - 4, 6, bar_r.height + 8))
            pygame.draw.rect(surf, (18, 18, 26), (nx - 3, bar_r.y - 4, 6, bar_r.height + 8), 1)
            font.draw(surf, "[SPACE / ENTER] STRIKE", draw_box.centerx, draw_box.y + 6, color=COL_GRAY, scale=1, center_x=True)

        elif self.state == "DODGE":
            old_clip = surf.get_clip()
            surf.set_clip(draw_box.inflate(-2, -2))

            # Shifting 2D compass gale streaks
            if abs(self.wind_vx) > 4.0 or abs(self.wind_vy) > 4.0:
                for wi in range(14):
                    wx = int((wi * 37 + time_ms * self.wind_vx * 0.004) % max(1, draw_box.width)) + draw_box.left
                    wy = int((wi * 19 + time_ms * self.wind_vy * 0.004) % max(1, draw_box.height)) + draw_box.top
                    dx_s = int(max(-14, min(14, self.wind_vx * 0.24)))
                    dy_s = int(max(-10, min(10, self.wind_vy * 0.24)))
                    pygame.draw.line(surf, (86, 112, 152), (wx, wy), (wx + dx_s, wy + dy_s), 1)

            # Gravity vortex swirl rings pulling inward
            if self.vortex_pull > 0.0:
                for ri in range(3):
                    rr = int(((ri * 28 - self.time_s * 34.0) % 72) + 8)
                    pygame.draw.circle(surf, (92, 76, 54), (draw_box.centerx, draw_box.centery), rr, 1)

            # Blue Gravity Mode floor track & one-way steel girder platforms!
            if self.gravity_mode:
                pygame.draw.line(surf, (58, 96, 196), (draw_box.left + 2, draw_box.bottom - 3), (draw_box.right - 2, draw_box.bottom - 3), 2)
                for plat in self.platforms:
                    pr = plat.move(shake_x, shake_y)
                    pygame.draw.rect(surf, (68, 96, 154), pr)
                    pygame.draw.line(surf, (156, 194, 248), (pr.left, pr.top), (pr.right - 1, pr.top), 1)

            if self.attack_name in CENTER_ORIGIN_ATTACKS:
                sig_c = (242, 74, 82) if self.attack_timer < self.windup_dur else (142, 142, 162)
                r_sig = 8 + int(3 * math.sin(self.time_s * 12.0))
                pygame.draw.circle(surf, sig_c, (draw_box.centerx, draw_box.centery), r_sig, 1)
                pygame.draw.circle(surf, (238, 238, 248), (draw_box.centerx, draw_box.centery), 3)

            if self.attack_name in ("pendulum_cage", "broken_pendulum_frenzy") and self.attack_timer >= self.windup_dur:
                for pang in ((self.pendulum_ang,) if self.attack_name == "pendulum_cage" else (self.pendulum_ang, self.pendulum_ang2)):
                    ex = int(draw_box.centerx + math.sin(pang) * 64)
                    ey = int(draw_box.top + math.cos(pang) * 64)
                    pygame.draw.line(surf, (142, 118, 106) if self.is_broken_hearth else (112, 112, 128), (draw_box.centerx, draw_box.top), (ex, ey), 1)

            for wx, wy, wt, wmax, wkind in self.warn_markers:
                if wkind == "drop":
                    pygame.draw.polygon(surf, (242, 78, 86), [(int(wx), int(wy + 5)), (int(wx - 4), int(wy)), (int(wx + 4), int(wy))])
                elif wkind == "floor":
                    pygame.draw.rect(surf, (232, 62, 68), (int(wx - 5), int(wy), 10, 3))
                else:
                    rr = int(4 + (1.0 - wt / max(0.01, wmax)) * 12)
                    pygame.draw.circle(surf, (226, 226, 238), (int(wx), int(wy)), rr, 1)

            # In Blackout Floodlight Mode, non-beam projectiles hide under shaft darkness except inside lamp cones & player halo!
            if self.blackout_mode:
                glow = pygame.Surface((draw_box.width, draw_box.height), pygame.SRCALPHA)
                for lx_w, ly_w, lr in self.spotlights:
                    pygame.draw.circle(glow, (196, 190, 158, 24), (int(lx_w - draw_box.left), int(ly_w - draw_box.top)), int(lr))
                surf.blit(glow, draw_box.topleft)
                for b in self.bullets:
                    if b.shape != "beam":
                        b.draw(surf)
                mask = pygame.Surface((draw_box.width, draw_box.height), pygame.SRCALPHA)
                mask.fill((4, 4, 9, 212))
                for lx_w, ly_w, lr in self.spotlights:
                    pygame.draw.circle(mask, (0, 0, 0, 0), (int(lx_w - draw_box.left), int(ly_w - draw_box.top)), int(lr))
                    pygame.draw.circle(mask, (214, 210, 188, 56), (int(lx_w - draw_box.left), int(ly_w - draw_box.top)), int(lr), 1)
                pygame.draw.circle(mask, (0, 0, 0, 0), (int(self.soul_x - draw_box.left), int(self.soul_y - draw_box.top)), 34)
                surf.blit(mask, draw_box.topleft)
                for b in self.bullets:
                    if b.shape == "beam":
                        b.draw(surf)
            else:
                for b in self.bullets:
                    b.draw(surf)

            for gx, gy, gr_r, gr_a in self.graze_rings:
                gs = pygame.Surface((int(gr_r * 2 + 4), int(gr_r * 2 + 4)), pygame.SRCALPHA)
                pygame.draw.circle(gs, (166, 198, 255, max(0, int(gr_a))), (int(gr_r + 2), int(gr_r + 2)), int(gr_r), 1)
                surf.blit(gs, (int(gx - gr_r - 2), int(gy - gr_r - 2)))

            if self.soul_invuln <= 0 or int(self.soul_invuln * 20) % 2 == 0:
                soul = self.sprites.souls[0 if self.gravity_mode else self.fade_stage]
                surf.blit(soul, (int(self.soul_x - soul.get_width() // 2), int(self.soul_y - soul.get_height() // 2)))
                if self.gravity_mode:
                    pygame.draw.circle(surf, (124, 178, 255), (int(self.soul_x), int(self.soul_y)), 6, 1)
                elif self.soul_focusing:
                    pygame.draw.circle(surf, (255, 255, 255), (int(self.soul_x), int(self.soul_y)), 2)
            surf.set_clip(old_clip)

            prog_frac = max(0.0, 1.0 - self.attack_timer / max(0.1, self.attack_duration))
            pw = int((draw_box.width - 4) * prog_frac)
            pygame.draw.rect(surf, (88, 92, 114), (draw_box.x + 2, draw_box.bottom + 1, pw, 2))

            if self.clash_active and not self.clash_hit:
                cr = pygame.Rect(INTERNAL_W // 2 - 66, draw_box.top - 17, 132, 12)
                pygame.draw.rect(surf, (16, 14, 24), cr)
                pygame.draw.rect(surf, COL_GOLD, (cr.centerx - 18, cr.y + 1, 36, cr.height - 2))
                pygame.draw.rect(surf, COL_WHITE, cr, 1)
                cnx = int(cr.centerx + self.clash_pos * (cr.width * 0.5))
                pygame.draw.rect(surf, COL_WHITE, (cnx - 2, cr.y - 2, 4, cr.height + 4))
                font.draw(surf, "PARRY [SPACE]!", cr.right + 6, cr.y + 2, color=COL_GOLD, scale=1)
            elif self.clash_feedback_t > 0:
                font.draw(surf, self.clash_feedback, INTERNAL_W // 2, draw_box.top - 15, color=COL_GOLD, scale=1, center_x=True)

        # Player Status Strip
        hud_y = 212
        name_txt = "..." if self.fade_stage >= 4 else "THE LOOM"
        font.draw(surf, name_txt, 42, hud_y, color=COL_WHITE if self.fade_stage < 4 else COL_GRAY, scale=1)
        hp = int(self.save_data["hp"])
        max_hp = self.stats["max_hp"]
        font.draw(surf, "HP", 138, hud_y, color=COL_GOLD if self.fade_stage < 4 else COL_GRAY, scale=1)
        pygame.draw.rect(surf, (18, 18, 24), (156, hud_y, 100, 9))
        pygame.draw.rect(surf, COL_DARK_RED, (156, hud_y, max_hp, 9))
        tr_p = max(0, min(max_hp, int(self.display_player_hp)))
        cur_p = max(0, min(max_hp, hp))
        if tr_p > cur_p:
            pygame.draw.rect(surf, (244, 212, 198), (156, hud_y, tr_p, 9))
        hp_col = (78, 114, 226) if self.fade_stage < 3 else (188, 190, 200)
        pygame.draw.rect(surf, hp_col, (156, hud_y, cur_p, 9))
        pygame.draw.rect(surf, COL_WHITE, (156, hud_y, max_hp, 9), 1)
        if max_hp < 100:
            pygame.draw.rect(surf, (58, 56, 66), (156 + max_hp, hud_y, 100 - max_hp, 9), 1)
        font.draw(surf, f"{hp} / {max_hp}", 264, hud_y, color=COL_WHITE, scale=1)
        if self.state == "DODGE":
            if self.gravity_mode:
                hint, hcol = "[W/SPC] Jump", (118, 174, 255)
            elif self.blackout_mode:
                hint, hcol = "LIGHTS OUT", (214, 198, 138)
            elif abs(self.wind_vx) > 10 or abs(self.wind_vy) > 10:
                hint = "GALE -->" if self.wind_vx > 10 else ("<-- GALE" if self.wind_vx < -10 else "GALE")
                hcol = COL_CYAN
            else:
                hint, hcol = "[X/SHIFT] Focus", COL_GRAY
            hw = font.measure_plain(hint, 1)
            font.draw(surf, hint, 438 - hw, hud_y, color=hcol, scale=1)
        elif self.state == "MENU" and not self.give_up_ready:
            hint = "[A/D]  [ENTER]"
            hw = font.measure_plain(hint, 1)
            font.draw(surf, hint, 438 - hw, hud_y, color=(92, 92, 106), scale=1)

        # Bottom 4 Command Buttons
        give_label = "GIVE"
        if self.state == "GIVE_UP_TRANSFORM":
            if self.give_up_morph_t < 0.9:
                give_label = "{glitch}G1V3...{/}"
            elif self.give_up_morph_t < 1.5:
                give_label = "{glitch}GIVE U#{/}"
            else:
                give_label = "{shake}GIVE UP{/}"
        elif self.give_up_ready:
            give_label = "{shake}GIVE UP{/}"
        elif self._can_cleanse_now():
            give_label = "GIVE *"

        labels = ["FIGHT", give_label, "ITEM", "CHECK"]
        btn_w = 90
        gap = 12
        start_x = (INTERNAL_W - (btn_w * 4 + gap * 3)) // 2
        btn_y = 232
        for i, lbl in enumerate(labels):
            bx = start_x + i * (btn_w + gap)
            rect = pygame.Rect(bx, btn_y, btn_w, 27)
            disabled = self.give_up_ready and i != 1
            selected = (self.state == "MENU" and self.menu_idx == i)
            if disabled:
                bcol = (40, 40, 48)
                tcol = (60, 60, 68)
                fill = (8, 8, 12)
            elif i == 1 and (self._can_cleanse_now() or self.give_up_ready):
                bcol = COL_GOLD if not self.give_up_ready else COL_WHITE
                tcol = bcol
                fill = (26, 22, 14) if selected else (14, 12, 10)
            elif selected:
                bcol = COL_GOLD
                tcol = COL_GOLD
                fill = (24, 20, 14)
            else:
                bcol = COL_ORANGE if self.fade_stage < 4 else COL_GRAY
                tcol = bcol
                fill = (10, 10, 14)

            pygame.draw.rect(surf, fill, rect)
            pygame.draw.rect(surf, bcol, rect, 2)
            if selected:
                soul = self.sprites.souls[self.fade_stage]
                surf.blit(soul, (rect.x + 6, rect.centery - soul.get_height() // 2))
                tx = rect.centerx + 7
            else:
                self._draw_button_icon(surf, i, rect.x + 8, rect.centery - 3, tcol)
                tx = rect.centerx + 6
            font.draw(surf, lbl, tx, rect.y + 9, color=tcol, scale=1, center_x=True, time_ms=time_ms)
