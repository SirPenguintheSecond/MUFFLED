"""MUFFLED — Overworld Player (WASD, Stardew/Hollow-Knight Slash, Dash), Scourer AIs & Particles."""

import math
import random
import pygame

from muffled.config import TILE_SIZE, WEAPONS, get_player_stats

SOLID_TILES = {"#", "T", "~", "H", "c", "D", "V", "P", "r", "w", "L"}


class Particle:
    def __init__(self, x, y, vx, vy, color, life, size=2, gravity=0.0):
        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)
        self.color = color
        self.life = float(life)
        self.max_life = float(life)
        self.size = size
        self.gravity = gravity

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += self.gravity * dt
        self.life -= dt

    def draw(self, surf, cam_x, cam_y):
        if self.life <= 0:
            return
        sx = int(self.x - cam_x)
        sy = int(self.y - cam_y)
        pygame.draw.rect(surf, self.color, (sx, sy, self.size, self.size))


class FloatingText:
    def __init__(self, x, y, text, color=(248, 246, 240), life=0.75):
        self.x = float(x)
        self.y = float(y)
        self.text = text
        self.color = color
        self.life = life
        self.max_life = life

    def update(self, dt):
        self.y -= 24.0 * dt
        self.life -= dt


class OverworldProjectile:
    def __init__(self, x, y, vx, vy, dmg=9, radius=4, color=(240, 240, 248), life=2.6):
        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)
        self.dmg = dmg
        self.radius = radius
        self.color = color
        self.life = life
        self.dead = False

    def update(self, dt, room_grid, open_gates):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt
        if self.life <= 0:
            self.dead = True
            return
        tx = int(self.x // TILE_SIZE)
        ty = int(self.y // TILE_SIZE)
        if ty < 0 or ty >= len(room_grid) or tx < 0 or tx >= len(room_grid[0]):
            self.dead = True
            return
        ch = room_grid[ty][tx]
        if ch in ("#", "H", "c") or (ch == "D" and not open_gates):
            self.dead = True

    def draw(self, surf, cam_x, cam_y, time_ms):
        sx = int(self.x - cam_x)
        sy = int(self.y - cam_y)
        pygame.draw.circle(surf, (16, 16, 22), (sx, sy), self.radius + 1)
        col = self.color if (time_ms // 60) % 2 == 0 else (172, 172, 184)
        pygame.draw.circle(surf, col, (sx, sy), self.radius)
        pygame.draw.circle(surf, (255, 255, 255), (sx, sy), max(1, self.radius - 2))


def tile_is_solid(grid, tx, ty, gates_open=False) -> bool:
    if ty < 0 or ty >= len(grid) or tx < 0 or tx >= len(grid[0]):
        return True
    ch = grid[ty][tx]
    if ch == "D" and gates_open:
        return False
    return ch in SOLID_TILES


def move_rect_with_collisions(x, y, dx, dy, half_w, half_h, grid, gates_open=False):
    """Axis-separated crisp tile collision with smooth corner sliding."""
    nx = x + dx
    if dx != 0:
        check_x = nx + (half_w if dx > 0 else -half_w)
        tx = int(check_x // TILE_SIZE)
        top_ty = int((y - half_h + 1) // TILE_SIZE)
        bot_ty = int((y + half_h - 1) // TILE_SIZE)
        blocked = False
        for ty in range(top_ty, bot_ty + 1):
            if tile_is_solid(grid, tx, ty, gates_open):
                blocked = True
                break
        if blocked:
            if dx > 0:
                nx = tx * TILE_SIZE - half_w - 0.05
            else:
                nx = (tx + 1) * TILE_SIZE + half_w + 0.05

    ny = y + dy
    if dy != 0:
        check_y = ny + (half_h if dy > 0 else -half_h)
        ty = int(check_y // TILE_SIZE)
        left_tx = int((nx - half_w + 1) // TILE_SIZE)
        right_tx = int((nx + half_w - 1) // TILE_SIZE)
        blocked = False
        for tx in range(left_tx, right_tx + 1):
            if tile_is_solid(grid, tx, ty, gates_open):
                blocked = True
                break
        if blocked:
            if dy > 0:
                ny = ty * TILE_SIZE - half_h - 0.05
            else:
                ny = (ty + 1) * TILE_SIZE + half_h + 0.05
    return nx, ny


class Player:
    """The Loom — WASD movement, Hollow Knight / Stardew slash, Dash, Ice & Wind physics."""

    def __init__(self, x=120, y=120):
        self.x = float(x)
        self.y = float(y)
        self.half_w = 6.5
        self.half_h = 6.5
        self.facing = "down"
        self.anim_timer = 0.0
        self.anim_frame = 0

        # Slash combat state
        self.slashing = False
        self.slash_timer = 0.0
        self.slash_duration = 0.20
        self.slash_cooldown = 0.0
        self.slash_dir = "down"
        self.slash_hit_ids = set()

        # Dash state
        self.dashing = False
        self.dash_timer = 0.0
        self.dash_cooldown = 0.0
        self.dash_vx = 0.0
        self.dash_vy = 0.0
        self.afterimages = []

        # Knockback & i-frames
        self.kb_vx = 0.0
        self.kb_vy = 0.0
        self.invuln = 0.0
        self.hurt_flash = 0.0

        # Ice slide velocity
        self.ice_vx = 0.0
        self.ice_vy = 0.0

        # Static floor damage ticker
        self.static_tick = 0.0

    def start_slash(self, audio, save_data):
        if self.slashing or self.slash_cooldown > 0 or self.dashing:
            return False
        if save_data["stamina"] < 8:
            return False
        save_data["stamina"] = max(0.0, save_data["stamina"] - 8.0)
        self.slashing = True
        self.slash_timer = 0.0
        self.slash_cooldown = 0.27
        self.slash_dir = self.facing
        self.slash_hit_ids = set()
        # Subtle forward lunge feel (like Hollow Knight / Stardew!)
        lunge = 58.0
        if self.facing == "right":
            self.kb_vx += lunge
        elif self.facing == "left":
            self.kb_vx -= lunge
        elif self.facing == "down":
            self.kb_vy += lunge
        else:
            self.kb_vy -= lunge
        audio.play_sfx("slash", 0.72)
        return True

    def start_dash(self, keys, audio, save_data):
        if self.dashing or self.dash_cooldown > 0:
            return False
        if save_data["stamina"] < 24:
            return False
        save_data["stamina"] = max(0.0, save_data["stamina"] - 24.0)
        ix, iy = self._input_vec(keys)
        if ix == 0 and iy == 0:
            dir_map = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}
            ix, iy = dir_map[self.facing]
        mag = math.hypot(ix, iy) or 1.0
        self.dash_vx = (ix / mag) * 265.0
        self.dash_vy = (iy / mag) * 265.0
        self.dashing = True
        self.dash_timer = 0.16
        self.dash_cooldown = 0.42
        self.invuln = max(self.invuln, 0.20)
        audio.play_sfx("dash", 0.65)
        return True

    def _input_vec(self, keys):
        ix, iy = 0.0, 0.0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            ix -= 1.0
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            ix += 1.0
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            iy -= 1.0
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            iy += 1.0
        return ix, iy

    def get_slash_hitbox(self, weapon_id="rusty_dagger") -> pygame.Rect:
        rng = WEAPONS.get(weapon_id, WEAPONS["rusty_dagger"])["range"]
        if self.slash_dir == "right":
            return pygame.Rect(int(self.x + 2), int(self.y - 16), rng, 32)
        if self.slash_dir == "left":
            return pygame.Rect(int(self.x - rng - 2), int(self.y - 16), rng, 32)
        if self.slash_dir == "down":
            return pygame.Rect(int(self.x - 16), int(self.y + 2), 32, rng)
        return pygame.Rect(int(self.x - 16), int(self.y - rng - 2), 32, rng)

    def get_interact_point(self):
        offs = {"up": (0, -20), "down": (0, 20), "left": (-20, 0), "right": (20, 0)}
        ox, oy = offs[self.facing]
        return self.x + ox, self.y + oy

    def take_damage(self, amount, src_x, src_y, save_data, audio):
        if self.invuln > 0:
            return False
        save_data["hp"] = max(0, int(save_data["hp"]) - int(amount))
        self.invuln = 0.85
        self.hurt_flash = 0.22
        ang = math.atan2(self.y - src_y, self.x - src_x)
        self.kb_vx = math.cos(ang) * 165.0
        self.kb_vy = math.sin(ang) * 165.0
        audio.play_sfx("player_hit", 0.85)
        return True

    def update(self, dt, keys, room_grid, gates_open, save_data, wind_force=0.0, slow_walk_mult=1.0):
        stats = get_player_stats(len(save_data["cleared_regions"]), save_data["weapon"])
        # Regenerate stamina smoothly
        regen = 24.0 if not self.dashing else 0.0
        save_data["stamina"] = min(float(stats["max_stamina"]), float(save_data["stamina"]) + regen * dt)

        if self.invuln > 0:
            self.invuln = max(0.0, self.invuln - dt)
        if self.hurt_flash > 0:
            self.hurt_flash = max(0.0, self.hurt_flash - dt)
        if self.slash_cooldown > 0:
            self.slash_cooldown = max(0.0, self.slash_cooldown - dt)
        if self.dash_cooldown > 0:
            self.dash_cooldown = max(0.0, self.dash_cooldown - dt)

        # Fade afterimages
        for ai in self.afterimages:
            ai[3] -= dt
        self.afterimages = [ai for ai in self.afterimages if ai[3] > 0]

        if self.slashing:
            self.slash_timer += dt
            if self.slash_timer >= self.slash_duration:
                self.slashing = False

        # Current tile under feet
        tx = max(0, min(len(room_grid[0]) - 1, int(self.x // TILE_SIZE)))
        ty = max(0, min(len(room_grid) - 1, int(self.y // TILE_SIZE)))
        under_tile = room_grid[ty][tx]

        vx, vy = 0.0, 0.0
        if self.dashing:
            self.dash_timer -= dt
            vx, vy = self.dash_vx, self.dash_vy
            self.afterimages.append([self.x, self.y, self.facing, 0.14])
            if self.dash_timer <= 0:
                self.dashing = False
        else:
            ix, iy = self._input_vec(keys)
            if ix != 0 or iy != 0:
                mag = math.hypot(ix, iy)
                nx, ny = ix / mag, iy / mag
                spd = stats["move_speed"] * slow_walk_mult
                if self.slashing:
                    spd *= 0.45
                if under_tile == "i":
                    # Smooth sliding ice acceleration
                    self.ice_vx += nx * spd * 3.8 * dt
                    self.ice_vy += ny * spd * 3.8 * dt
                    imag = math.hypot(self.ice_vx, self.ice_vy)
                    max_ice = spd * 1.25
                    if imag > max_ice:
                        self.ice_vx = self.ice_vx / imag * max_ice
                        self.ice_vy = self.ice_vy / imag * max_ice
                else:
                    vx = nx * spd
                    vy = ny * spd
                    self.ice_vx *= 0.6
                    self.ice_vy *= 0.6

                if not self.slashing:
                    if abs(ix) >= abs(iy):
                        self.facing = "right" if ix > 0 else "left"
                    else:
                        self.facing = "down" if iy > 0 else "up"
                self.anim_timer += dt
                if self.anim_timer >= 0.13:
                    self.anim_timer = 0.0
                    self.anim_frame = (self.anim_frame + 1) % 4
            else:
                self.anim_frame = 0
                self.anim_timer = 0.0
                if under_tile == "i":
                    self.ice_vx *= max(0.0, 1.0 - 0.9 * dt)
                    self.ice_vy *= max(0.0, 1.0 - 0.9 * dt)
                else:
                    self.ice_vx = 0.0
                    self.ice_vy = 0.0

            if under_tile == "i":
                vx += self.ice_vx
                vy += self.ice_vy

        # Wind gust push in Mountain Switchbacks unless sheltered behind a stone cairn ('c')
        if abs(wind_force) > 1.0 and not self.dashing:
            sheltered = False
            check_dir = -1 if wind_force > 0 else 1
            for step in (1, 2):
                stx = tx + check_dir * step
                if 0 <= stx < len(room_grid[0]) and room_grid[ty][stx] == "c":
                    sheltered = True
                    break
            if not sheltered:
                vx += wind_force

        # Add knockback & decay smoothly
        vx += self.kb_vx
        vy += self.kb_vy
        self.kb_vx *= max(0.0, 1.0 - 11.0 * dt)
        self.kb_vy *= max(0.0, 1.0 - 11.0 * dt)

        old_x, old_y = self.x, self.y
        self.x, self.y = move_rect_with_collisions(
            self.x, self.y, vx * dt, vy * dt, self.half_w, self.half_h, room_grid, gates_open
        )
        # If stopped on ice against a wall, kill ice momentum on that axis
        if under_tile == "i":
            if abs(self.x - old_x) < 0.05:
                self.ice_vx = 0.0
            if abs(self.y - old_y) < 0.05:
                self.ice_vy = 0.0

        # Check static-cracked floor hazard ('S')
        tx2 = max(0, min(len(room_grid[0]) - 1, int(self.x // TILE_SIZE)))
        ty2 = max(0, min(len(room_grid) - 1, int(self.y // TILE_SIZE)))
        if room_grid[ty2][tx2] == "S" and not self.dashing:
            self.static_tick += dt
            if self.static_tick >= 0.45:
                self.static_tick = 0.0
                return "static_floor_hit"
        else:
            self.static_tick = 0.0
        return None

    def draw(self, surf, cam_x, cam_y, sprites, fade_stage):
        # Draw dash afterimages
        for ax, ay, afacing, alife in self.afterimages:
            img = sprites.loom[fade_stage][afacing][0].copy()
            img.set_alpha(int(alife / 0.14 * 125))
            surf.blit(img, (int(ax - cam_x - 12), int(ay - cam_y - 25)))

        # Invulnerability blink
        if self.invuln > 0 and int(self.invuln * 20) % 2 == 0 and self.hurt_flash <= 0:
            pass
        else:
            img = sprites.loom[fade_stage][self.facing][self.anim_frame]
            if self.hurt_flash > 0:
                img = img.copy()
                img.fill((255, 130, 130, 0), special_flags=pygame.BLEND_RGB_ADD)
            surf.blit(img, (int(self.x - cam_x - 12), int(self.y - cam_y - 25)))

        # Crisp Hollow Knight / dark steel directional slash arc
        if self.slashing:
            f_idx = min(3, int((self.slash_timer / self.slash_duration) * 4))
            sl = sprites.slash[self.slash_dir][f_idx]
            offs = {"right": (11, -5), "left": (-11, -5), "down": (0, 8), "up": (0, -15)}
            ox, oy = offs[self.slash_dir]
            rect = sl.get_rect(center=(int(self.x - cam_x + ox), int(self.y - cam_y + oy)))
            surf.blit(sl, rect)


# 10 Manifestations of the Static (combat entities — completely distinct from Scourer NPCs!)
ENEMY_SPECS = {
    "hollow_scourer": {"name": "Static Tear", "hp": 68, "atk": 16, "speed": 64, "style": "lunge", "aggro": 155},
    "lamppost_stalker": {"name": "Signal Spire", "hp": 92, "atk": 18, "speed": 52, "style": "orb4", "aggro": 185},
    "lantern_carrier": {"name": "Noise Cluster", "hp": 116, "atk": 20, "speed": 48, "style": "ring", "aggro": 175},
    "static_crawler": {"name": "Waveform Rift", "hp": 76, "atk": 17, "speed": 86, "style": "lunge", "aggro": 165},
    "frost_phantom": {"name": "Frost Fracture", "hp": 112, "atk": 21, "speed": 68, "style": "orb4", "aggro": 190},
    "wind_wraith": {"name": "Scanline Gale", "hp": 98, "atk": 20, "speed": 88, "style": "blink", "aggro": 195},
    "dune_lurker": {"name": "Mirage Monolith", "hp": 130, "atk": 23, "speed": 80, "style": "lunge", "aggro": 185},
    "mirage_mimic": {"name": "Dead Reticle", "hp": 122, "atk": 22, "speed": 58, "style": "ring", "aggro": 200},
    "echo_hound": {"name": "Sawtooth Static", "hp": 86, "atk": 18, "speed": 98, "style": "lunge", "aggro": 190},
    "static_sentinel": {"name": "Static Warden", "hp": 205, "atk": 26, "speed": 56, "style": "elite", "aggro": 205},
}


class ScourerEnemy:
    """Roaming overworld static monster with telegraphed attacks and crisp knockback."""

    _next_id = 1

    def __init__(self, kind: str, x: float, y: float):
        self.uid = ScourerEnemy._next_id
        ScourerEnemy._next_id += 1
        spec = ENEMY_SPECS.get(kind, ENEMY_SPECS["hollow_scourer"])
        self.kind = kind
        self.name = spec["name"]
        self.x = float(x)
        self.y = float(y)
        self.home_x = float(x)
        self.home_y = float(y)
        self.hp = spec["hp"]
        self.max_hp = spec["hp"]
        self.atk = spec["atk"]
        self.speed = spec["speed"]
        self.style = spec["style"]
        self.aggro = spec["aggro"]
        self.half_w = 8
        self.half_h = 8

        self.state = "patrol"
        self.state_timer = random.uniform(0.6, 1.8)
        self.patrol_angle = random.uniform(0, math.tau)
        self.attack_cd = random.uniform(0.5, 1.4)
        self.lunge_vx = 0.0
        self.lunge_vy = 0.0
        self.kb_vx = 0.0
        self.kb_vy = 0.0
        self.hit_flash = 0.0
        self.anim_t = random.uniform(0, 1)
        self.dead = False

    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x - 10), int(self.y - 12), 20, 22)

    def take_hit(self, dmg, src_x, src_y, particles, float_texts, audio):
        self.hp -= dmg
        self.hit_flash = 0.14
        ang = math.atan2(self.y - src_y, self.x - src_x)
        self.kb_vx = math.cos(ang) * 195.0
        self.kb_vy = math.sin(ang) * 195.0
        float_texts.append(FloatingText(self.x, self.y - 16, str(dmg), (255, 232, 132)))
        for _ in range(7):
            pa = ang + random.uniform(-0.8, 0.8)
            spd = random.uniform(45, 115)
            particles.append(Particle(self.x, self.y, math.cos(pa) * spd, math.sin(pa) * spd, (245, 245, 250), random.uniform(0.18, 0.36), 2))
        if self.hp <= 0:
            self.dead = True
            audio.play_sfx("enemy_die", 0.78)
            for _ in range(18):
                pa = random.uniform(0, math.tau)
                spd = random.uniform(20, 95)
                col = random.choice([(240, 240, 248), (130, 130, 142), (32, 32, 40)])
                particles.append(Particle(self.x, self.y, math.cos(pa) * spd, math.sin(pa) * spd, col, random.uniform(0.3, 0.65), random.choice([2, 3])))
        else:
            audio.play_sfx("slash_hit", 0.75)

    def update(self, dt, player: Player, grid, gates_open, projectiles, particles):
        if self.dead:
            return
        self.anim_t += dt
        if self.hit_flash > 0:
            self.hit_flash = max(0.0, self.hit_flash - dt)
        if self.attack_cd > 0:
            self.attack_cd = max(0.0, self.attack_cd - dt)

        dist = math.hypot(player.x - self.x, player.y - self.y)
        ang_to_p = math.atan2(player.y - self.y, player.x - self.x)

        vx, vy = 0.0, 0.0
        if self.state == "patrol":
            self.state_timer -= dt
            vx = math.cos(self.patrol_angle) * (self.speed * 0.42)
            vy = math.sin(self.patrol_angle) * (self.speed * 0.42)
            if self.state_timer <= 0:
                self.patrol_angle = random.uniform(0, math.tau)
                self.state_timer = random.uniform(1.0, 2.2)
            if dist < self.aggro:
                self.state = "chase"
        elif self.state == "chase":
            if dist > self.aggro * 1.65:
                self.state = "patrol"
            else:
                desired_dist = 24 if self.style == "lunge" else 76
                if dist > desired_dist:
                    vx = math.cos(ang_to_p) * self.speed
                    vy = math.sin(ang_to_p) * self.speed
                if self.attack_cd <= 0 and dist < (112 if self.style == "lunge" else 175):
                    self.state = "telegraph"
                    self.state_timer = 0.34 if self.style != "elite" else 0.30
                    self.lunge_vx = math.cos(ang_to_p) * (self.speed * 3.35)
                    self.lunge_vy = math.sin(ang_to_p) * (self.speed * 3.35)
        elif self.state == "telegraph":
            self.state_timer -= dt
            if self.state_timer <= 0:
                if self.style == "lunge":
                    self.state = "lunge"
                    self.state_timer = 0.28
                elif self.style == "blink":
                    bx = player.x - math.cos(ang_to_p) * 56 + random.uniform(-16, 16)
                    by = player.y - math.sin(ang_to_p) * 56 + random.uniform(-16, 16)
                    tx, ty = int(bx // TILE_SIZE), int(by // TILE_SIZE)
                    if not tile_is_solid(grid, tx, ty, gates_open):
                        self.x, self.y = bx, by
                    for off in (-0.28, 0.0, 0.28):
                        a = math.atan2(player.y - self.y, player.x - self.x) + off
                        projectiles.append(OverworldProjectile(self.x, self.y, math.cos(a) * 142, math.sin(a) * 142, self.atk))
                    self.state = "recover"
                    self.state_timer = 0.42
                    self.attack_cd = 1.20
                elif self.style == "orb4":
                    for off in (-0.42, -0.14, 0.14, 0.42):
                        a = ang_to_p + off
                        projectiles.append(OverworldProjectile(self.x, self.y, math.cos(a) * 134, math.sin(a) * 134, self.atk))
                    self.state = "recover"
                    self.state_timer = 0.44
                    self.attack_cd = 1.35
                elif self.style == "ring":
                    for i in range(8):
                        a = ang_to_p + i * (math.tau / 8)
                        projectiles.append(OverworldProjectile(self.x, self.y, math.cos(a) * 116, math.sin(a) * 116, self.atk))
                    self.state = "recover"
                    self.state_timer = 0.48
                    self.attack_cd = 1.45
                else:  # elite sentinel: relentless 6-orb spread + heavy lunge!
                    for off in (-0.55, -0.33, -0.11, 0.11, 0.33, 0.55):
                        a = ang_to_p + off
                        projectiles.append(OverworldProjectile(self.x, self.y, math.cos(a) * 144, math.sin(a) * 144, self.atk))
                    self.state = "lunge"
                    self.state_timer = 0.28
        elif self.state == "lunge":
            self.state_timer -= dt
            vx, vy = self.lunge_vx, self.lunge_vy
            if self.state_timer <= 0:
                self.state = "recover"
                self.state_timer = 0.34
                self.attack_cd = 1.00
        elif self.state == "recover":
            self.state_timer -= dt
            if self.state_timer <= 0:
                self.state = "chase"

        vx += self.kb_vx
        vy += self.kb_vy
        self.kb_vx *= max(0.0, 1.0 - 10.0 * dt)
        self.kb_vy *= max(0.0, 1.0 - 10.0 * dt)
        self.x, self.y = move_rect_with_collisions(
            self.x, self.y, vx * dt, vy * dt, self.half_w, self.half_h, grid, gates_open
        )

    def draw(self, surf, cam_x, cam_y, sprites):
        if self.dead:
            return
        frames = sprites.enemies.get(self.kind, sprites.enemies["hollow_scourer"])
        frame = frames[int(self.anim_t * 4.5) % len(frames)]
        sx = int(self.x - cam_x - frame.get_width() // 2)
        sy = int(self.y - cam_y - frame.get_height() + 6)

        # Telegraph danger pulse
        if self.state == "telegraph":
            pygame.draw.circle(surf, (242, 74, 82), (int(self.x - cam_x), int(self.y - cam_y - 6)), 14, 1)
            sx += random.randint(-1, 1)

        if self.hit_flash > 0:
            fl = frame.copy()
            fl.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGB_ADD)
            surf.blit(fl, (sx, sy))
        else:
            surf.blit(frame, (sx, sy))

        # Subtle mini HP bar once damaged
        if self.hp < self.max_hp:
            bw = 22
            bx = int(self.x - cam_x - bw // 2)
            by = sy - 5
            pygame.draw.rect(surf, (18, 18, 24), (bx, by, bw, 3))
            fill_w = max(1, int(bw * (self.hp / self.max_hp)))
            pygame.draw.rect(surf, (230, 74, 80), (bx, by, fill_w, 3))
