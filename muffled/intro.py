"""MUFFLED — Undertale 'Once Upon a Time' Intro (corrupted), Title Drop, Final Monologue, and Uninterrupted Ending Reprise."""

import math
import random
import pygame

from muffled.config import (
    INTERNAL_W, INTERNAL_H, COL_BLACK, COL_WHITE, COL_GOLD, COL_GRAY,
    INTRO_SLIDES_CORRUPTED, INTRO_SLIDES_REPRISE, FINAL_MONOLOGUE_PAGES,
)
from muffled.pixel_font import get_font, strip_tags
from muffled.sprites import generate_tv_static_surface


class IntroSequence:
    """Plays the 8-slide Undertale storybook intro (corrupted on start; crystal-clear on ending reprise)."""

    def __init__(self, audio, sprites, reprise: bool = False):
        self.audio = audio
        self.sprites = sprites
        self.reprise = reprise
        self.texts = INTRO_SLIDES_REPRISE if reprise else INTRO_SLIDES_CORRUPTED
        self.slides = sprites.slides_reprise if reprise else sprites.slides

        # Phases: "PRE_BLACK" -> "SLIDES" -> ("TITLE_DROP" if opening else "END_BLACK") -> "DONE"
        self.phase = "PRE_BLACK"
        self.phase_t = 0.0
        self.slide_idx = 0
        self.char_float = 0.0
        self.typing = True
        self.dot_pause_t = 0.0
        self.ellipsis_dots = 0
        self.hold_t = 0.0
        self.title_boom_played = False
        self.done = False
        self.force_quit = False
        self._static_playing = False

        self.audio.stop_music(300)

    def _start_slides(self):
        self.phase = "SLIDES"
        self.slide_idx = 0
        self.char_float = 0.0
        self.typing = True
        self.dot_pause_t = 0.0
        self.ellipsis_dots = 0
        self.hold_t = 0.0
        ost = "30_intro_reprise" if self.reprise else "01_intro_once_upon_a_time"
        self.audio.play_ost(ost, fade_ms=500, force_restart=True)

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        # Ending Reprise is completely unskippable — let every single word & slide land!
        if self.reprise:
            return
        if self.phase == "SLIDES":
            # Allow skipping the opening intro with SPACE
            if event.key == pygame.K_SPACE:
                self._stop_static()
                self.audio.stop_music(500)
                self.phase = "TITLE_DROP"
                self.phase_t = 0.0
                return
            if event.key in (pygame.K_RETURN, pygame.K_z, pygame.K_e):
                plain = strip_tags(self.texts[self.slide_idx])
                if self.typing:
                    self.char_float = float(len(plain))
                    self.typing = False
                    self.hold_t = 0.0
                else:
                    self._advance_slide()

    def _stop_static(self):
        if self._static_playing:
            self.audio.stop_static_noise(100)
            self.audio.set_music_duck(1.0)
            self._static_playing = False

    def _advance_slide(self):
        self.slide_idx += 1
        self.char_float = 0.0
        self.typing = True
        self.dot_pause_t = 0.0
        self.ellipsis_dots = 0
        self.hold_t = 0.0
        if self.slide_idx >= len(self.texts):
            self._stop_static()
            if self.reprise:
                # Fade music out cleanly, then hold pure black screen for 3.0 seconds, then FORCE QUIT!
                self.audio.stop_music(1800)
                self.phase = "END_BLACK"
                self.phase_t = 0.0
            else:
                self.audio.stop_music(700)
                self.phase = "TITLE_DROP"
                self.phase_t = 0.0

    def update(self, dt: float):
        if self.done:
            return
        self.phase_t += dt

        if self.phase == "PRE_BLACK":
            wait = 1.6 if not self.reprise else 2.0
            if self.phase_t >= wait:
                self._start_slides()

        elif self.phase == "SLIDES":
            # Static corruption ONLY during Opening slides 6 & 7 (indices 5 & 6)!
            corrupted_now = (not self.reprise) and (self.slide_idx in (5, 6))
            if corrupted_now:
                if not self._static_playing:
                    self.audio.set_music_duck(0.08)
                    self.audio.start_static_noise(0.75)
                    self._static_playing = True
            else:
                self._stop_static()

            plain = strip_tags(self.texts[self.slide_idx])
            if self.typing:
                if self.dot_pause_t > 0.0:
                    self.dot_pause_t -= dt
                    return

                prev = int(self.char_float)
                # Detect spaced Undertale ellipsis ". . . . ." on Slide 3 & Slide 8!
                in_ellipsis = (
                    (self.slide_idx == 7 and prev >= 64)
                    or (self.slide_idx == 2 and 16 <= prev <= 44)
                )
                if in_ellipsis:
                    # Snappier Undertale slowdown during ". . . . . ." (still slows down, without dragging)
                    cps = 14.5 if self.slide_idx == 2 else max(7.2, 14.0 - self.ellipsis_dots * 0.30)
                elif self.reprise and self.slide_idx == 6:
                    cps = 16.0
                else:
                    cps = 22.0 if self.reprise else 24.0

                self.char_float = min(float(len(plain)), self.char_float + cps * dt)
                cur = int(self.char_float)
                if cur > prev:
                    # Advance one character at a time during ellipsis so every dot lands cleanly
                    if in_ellipsis and cur > prev + 1:
                        cur = prev + 1
                        self.char_float = float(cur)
                    ch = plain[cur - 1]
                    if ch not in (" ", "\n"):
                        voice = "voice_static" if corrupted_now else ("voice_monologue" if self.reprise else "voice_narrator")
                        if in_ellipsis and ch == ".":
                            self.ellipsis_dots += 1
                            vol = max(0.20, 0.50 - self.ellipsis_dots * 0.020)
                            self.audio.play_sfx(voice, vol)
                            if self.slide_idx == 7:
                                self.dot_pause_t = 0.072 + min(0.11, self.ellipsis_dots * 0.008)
                            else:
                                self.dot_pause_t = 0.055
                        elif cur % 2 == 1:
                            self.audio.play_sfx(voice, 0.55)
                    elif ch == " " and self.slide_idx == 2 and cur == 44:
                        # Short breath before "the static."
                        self.dot_pause_t = 0.25
                if cur >= len(plain):
                    self.typing = False
                    self.hold_t = 0.0
            else:
                self.hold_t += dt
                # Extra lingering hold on the devastating Slide 7 reveal & Slide 8 trail-off!
                wait = 3.8 if (self.reprise and self.slide_idx in (6, 7)) else (2.8 if self.slide_idx == 7 else 2.1)
                if self.hold_t >= wait:
                    self._advance_slide()

        elif self.phase == "TITLE_DROP":
            if self.phase_t >= 1.2 and not self.title_boom_played:
                self.audio.play_sfx("title_boom", 0.90)
                self.title_boom_played = True
            if self.phase_t >= 5.2:
                self.done = True

        elif self.phase == "END_BLACK":
            # EXACTLY 3.0 seconds of black screen after the uninterrupted reprise, then FORCE QUIT!
            if self.phase_t >= 3.0:
                self.force_quit = True
                self.done = True

    def draw(self, surf: pygame.Surface, time_ms: int):
        font = get_font()
        surf.fill(COL_BLACK)

        if self.phase in ("PRE_BLACK", "END_BLACK"):
            return

        if self.phase == "TITLE_DROP":
            if 1.2 <= self.phase_t < 4.2:
                logo = self.sprites.title_logo
                surf.blit(logo, (INTERNAL_W // 2 - logo.get_width() // 2, INTERNAL_H // 2 - logo.get_height() // 2 - 6))
                if self.phase_t >= 1.7:
                    font.draw(surf, "A Story of What Remains", INTERNAL_W // 2, INTERNAL_H // 2 + 28, color=COL_GRAY, scale=1, center_x=True)
            return

        if self.phase == "SLIDES" and self.slide_idx < len(self.texts):
            art_rect = pygame.Rect((INTERNAL_W - 280) // 2, 18, 280, 136)
            corrupted_now = (not self.reprise) and (self.slide_idx in (5, 6))

            if corrupted_now:
                # Real-time CRT TV static completely engulfing the illustration!
                static_img = generate_tv_static_surface(art_rect.width, art_rect.height, 3)
                surf.blit(static_img, art_rect.topleft)
                # Horizontal CRT glitch tears
                for _ in range(4):
                    gy = random.randint(art_rect.top, art_rect.bottom - 4)
                    pygame.draw.rect(surf, (10, 10, 14), (art_rect.x, gy, art_rect.width, random.randint(1, 3)))
            else:
                surf.blit(self.slides[self.slide_idx], art_rect.topleft)

            border_col = COL_GOLD if (self.reprise and self.slide_idx == 6) else COL_WHITE
            pygame.draw.rect(surf, border_col, art_rect.inflate(4, 4), 2)

            # Story text underneath (classic Undertale intro presentation!)
            text_box = pygame.Rect(42, 174, INTERNAL_W - 84, 72)
            txt = self.texts[self.slide_idx]
            text_col = COL_GOLD if (self.reprise and self.slide_idx == 6) else COL_WHITE
            font.draw(
                surf,
                txt,
                text_box.x + 8,
                text_box.y + 6,
                color=text_col,
                scale=1,
                max_width=text_box.width - 16,
                max_chars=int(self.char_float),
                time_ms=time_ms,
                line_spacing=5,
            )

            if not self.reprise:
                hint = "[SPACE] Skip   [ENTER] Faster"
                hw = font.measure_plain(hint, 1)
                font.draw(surf, hint, INTERNAL_W - hw - 10, INTERNAL_H - 14, color=(86, 86, 98), scale=1)


class FinalMonologueSequence:
    """Plays the exact final monologue after clicking 'GIVE UP', then dissolves Loom into light."""

    def __init__(self, audio, sprites):
        self.audio = audio
        self.sprites = sprites
        self.page_idx = 0
        self.char_float = 0.0
        self.typing = True
        self.pause_t = 0.70
        self.done_hold_t = 0.0
        self.dissolve_t = 0.0
        self.phase = "MONOLOGUE"  # "MONOLOGUE" -> "DISSOLVE" -> "DONE"
        self.done = False
        self.embers = []
        self.bg_dust = [
            [random.uniform(0, INTERNAL_W), random.uniform(0, INTERNAL_H), random.uniform(4.0, 12.0)]
            for _ in range(22)
        ]

        self.audio.play_ost("28_give_up_monologue", fade_ms=900, force_restart=False)

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN or self.phase != "MONOLOGUE":
            return
        # Final ending monologue text is NEVER skippable while typing!
        if self.typing or self.done_hold_t < 0.65:
            return
        if event.key in (pygame.K_RETURN, pygame.K_z, pygame.K_e, pygame.K_SPACE):
            self.page_idx += 1
            if self.page_idx >= len(FINAL_MONOLOGUE_PAGES):
                self.phase = "DISSOLVE"
                self.dissolve_t = 0.0
                self.audio.stop_music(2600)
                # Spawn gentle rising monochrome light pixels from Loom's silhouette!
                for _ in range(72):
                    self.embers.append([
                        INTERNAL_W * 0.5 + random.uniform(-14, 14),
                        94 + random.uniform(-16, 16),
                        random.uniform(-8, 8),
                        random.uniform(-22, -7),
                        random.uniform(1.4, 3.1),
                    ])
            else:
                self.char_float = 0.0
                self.typing = True
                is_last = (self.page_idx == len(FINAL_MONOLOGUE_PAGES) - 1)
                self.pause_t = 0.85 if is_last else 0.45
                self.done_hold_t = 0.0

    def update(self, dt: float):
        if self.done:
            return
        for d in self.bg_dust:
            d[1] -= d[2] * dt
            if d[1] < -2:
                d[1] = INTERNAL_H + 2
                d[0] = random.uniform(0, INTERNAL_W)

        if self.phase == "MONOLOGUE":
            if self.pause_t > 0:
                self.pause_t -= dt
                return
            plain = FINAL_MONOLOGUE_PAGES[self.page_idx]
            if self.typing:
                prev = int(self.char_float)
                # Weighted, emotional character-by-character pacing (slower, lets every line breathe without dragging)
                is_last = (self.page_idx == len(FINAL_MONOLOGUE_PAGES) - 1)
                cps = 11.2 if is_last else 13.8
                self.char_float = min(float(len(plain)), self.char_float + cps * dt)
                cur = int(self.char_float)
                if cur > prev:
                    if cur > prev + 1:
                        cur = prev + 1
                        self.char_float = float(cur)
                    ch = plain[cur - 1]
                    if ch not in (" ", "\n"):
                        self.audio.play_sfx("voice_monologue", 0.54 if is_last else 0.58)
                    if ch == ".":
                        # Ellipsis dots pause slightly shorter than full-stop sentences
                        is_dot_run = (cur >= 2 and plain[cur - 2] == ".") or (cur < len(plain) and plain[cur] == ".")
                        self.pause_t = 0.20 if is_dot_run else 0.46
                    elif ch in ("?", "!"):
                        self.pause_t = 0.52
                    elif ch == ",":
                        self.pause_t = 0.22
                    elif ch == "\n":
                        self.pause_t = 0.58
                if cur >= len(plain):
                    self.typing = False
                    self.done_hold_t = 0.0
            else:
                self.done_hold_t += dt
        elif self.phase == "DISSOLVE":
            self.dissolve_t += dt
            for e in self.embers:
                e[0] += e[2] * dt
                e[1] += e[3] * dt
                e[4] -= dt
            self.embers = [e for e in self.embers if e[4] > 0]
            if self.dissolve_t >= 3.4:
                self.done = True

    def draw(self, surf: pygame.Surface, time_ms: int):
        font = get_font()
        surf.fill(COL_BLACK)

        # Sparse silent light motes drifting upward through the dark
        for dx, dy, _ in self.bg_dust:
            surf.fill((36, 36, 44), (int(dx), int(dy), 1, 1))

        # Loom's completely monochrome black-and-white sprite floating quietly in the dark
        loom_bw = pygame.transform.scale(self.sprites.loom[4]["down"][0], (48, 68))
        if self.phase == "MONOLOGUE":
            base_alpha = max(56, 235 - self.page_idx * 32)
            pulse = int(math.sin(time_ms * 0.0022) * 14)
            loom_bw.set_alpha(max(36, min(255, base_alpha + pulse)))
            surf.blit(loom_bw, (INTERNAL_W // 2 - 24, 52))
        elif self.phase == "DISSOLVE":
            alpha = max(0, int((1.0 - self.dissolve_t / 1.9) * 130))
            if alpha > 0:
                loom_bw.set_alpha(alpha)
                surf.blit(loom_bw, (INTERNAL_W // 2 - 24, 52))
            for ex, ey, _, _, life in self.embers:
                v = max(40, min(245, int(life / 3.1 * 245)))
                pygame.draw.rect(surf, (v, v, v), (int(ex), int(ey), 2, 2))
            return

        # Crisp Undertale dialogue box centered below
        box = pygame.Rect(38, 152, INTERNAL_W - 76, 86)
        pygame.draw.rect(surf, COL_BLACK, box)
        pygame.draw.rect(surf, COL_WHITE, box, 2)

        page_txt = FINAL_MONOLOGUE_PAGES[self.page_idx]
        font.draw(
            surf,
            page_txt,
            box.x + 16,
            box.y + 14,
            color=COL_WHITE,
            scale=1,
            max_width=box.width - 32,
            max_chars=int(self.char_float),
            time_ms=time_ms,
            line_spacing=6,
        )
        if not self.typing and self.done_hold_t >= 0.65:
            bob = 1 if (time_ms // 380) % 2 == 0 else 0
            pygame.draw.polygon(
                surf,
                COL_WHITE,
                [(box.right - 14, box.bottom - 12 + bob), (box.right - 8, box.bottom - 12 + bob), (box.right - 11, box.bottom - 8 + bob)],
            )
