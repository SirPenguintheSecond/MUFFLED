"""MUFFLED — Undertale/Deltarune character-by-character Dialogue & Memory Echo system."""

import math
import pygame
from muffled.config import INTERNAL_W, INTERNAL_H, COL_BLACK, COL_WHITE, COL_GOLD, COL_GRAY
from muffled.pixel_font import get_font, strip_tags


class DialogueSystem:
    """Handles character-by-character dialogue boxes, Deltarune portraits, choices, and Memory Echoes."""

    def __init__(self, audio, sprites):
        self.audio = audio
        self.sprites = sprites
        self.active = False
        self.pages = []          # list of dicts: text, speaker, portrait, portrait_state, voice, choices
        self.page_idx = 0
        self.char_float = 0.0
        self.shown_chars = 0
        self.total_chars = 0
        self.typing = False
        self.pause_timer = 0.0
        self.choice_idx = 0
        self.on_finish = None
        self.is_memory = False
        self.memory_title = ""
        self._prev_ost = None
        self._restore_ost = True
        self.allow_skip = True
        self.chars_per_sec = 40.0

    def start(self, pages, on_finish=None, is_memory=False, memory_title="", chars_per_sec=40.0, ost_override=None, restore_ost=True, allow_skip=True):
        """pages: list of strings or dicts with keys (text, speaker, portrait, portrait_state, voice, choices)."""
        norm = []
        for p in pages:
            if isinstance(p, str):
                norm.append({"text": p})
            else:
                norm.append(dict(p))
        if not norm:
            if on_finish:
                on_finish(None)
            return
        self.pages = norm
        self.page_idx = 0
        self.on_finish = on_finish
        self.is_memory = is_memory
        self.memory_title = memory_title
        self.chars_per_sec = chars_per_sec
        self.allow_skip = allow_skip
        self.active = True
        target_ost = ost_override or ("21_memory_echo" if is_memory else None)
        if target_ost:
            self._prev_ost = self.audio.current_track_id
            self._restore_ost = restore_ost
            self.audio.play_ost(target_ost, fade_ms=420)
        else:
            self._prev_ost = None
            self._restore_ost = True
        self._begin_page()

    def _begin_page(self):
        page = self.pages[self.page_idx]
        plain = strip_tags(page.get("text", ""))
        self.total_chars = len(plain)
        self.char_float = 0.0
        self.shown_chars = 0
        self.typing = self.total_chars > 0
        self.pause_timer = 0.0
        self.choice_idx = 0

    def handle_event(self, event) -> bool:
        if not self.active or event.type != pygame.KEYDOWN:
            return False
        page = self.pages[self.page_idx]
        choices = page.get("choices")

        # Skip typing with X / Backspace (only when allow_skip is True!)
        if event.key in (pygame.K_x, pygame.K_BACKSPACE):
            if self.typing and self.allow_skip:
                self.shown_chars = self.total_chars
                self.typing = False
            return True

        # Navigate choices once typing completes
        if choices and not self.typing:
            if event.key in (pygame.K_LEFT, pygame.K_a, pygame.K_UP, pygame.K_w):
                self.choice_idx = (self.choice_idx - 1) % len(choices)
                self.audio.play_sfx("blip_move")
                return True
            if event.key in (pygame.K_RIGHT, pygame.K_d, pygame.K_DOWN, pygame.K_s):
                self.choice_idx = (self.choice_idx + 1) % len(choices)
                self.audio.play_sfx("blip_move")
                return True

        # Confirm / advance
        if event.key in (pygame.K_RETURN, pygame.K_z, pygame.K_e, pygame.K_SPACE):
            if self.typing:
                if self.allow_skip:
                    self.shown_chars = self.total_chars
                    self.typing = False
                return True
            if choices:
                self.audio.play_sfx("blip_select")
                chosen = choices[self.choice_idx]
                self._finish(chosen)
                return True
            self.page_idx += 1
            if self.page_idx >= len(self.pages):
                self._finish(None)
            else:
                self._begin_page()
            return True
        return True

    def _finish(self, choice_result):
        self.active = False
        prev_ost = self._prev_ost
        restore_ost = self._restore_ost
        cb = self.on_finish
        self.is_memory = False
        self._prev_ost = None
        self._restore_ost = True
        self.on_finish = None
        if restore_ost and prev_ost:
            self.audio.play_ost(prev_ost, fade_ms=550)
        if cb:
            cb(choice_result)

    def update(self, dt: float):
        if not self.active or not self.typing:
            return
        if self.pause_timer > 0.0:
            self.pause_timer -= dt
            return

        page = self.pages[self.page_idx]
        plain = strip_tags(page.get("text", ""))
        prev = self.shown_chars
        speed = page.get("speed", self.chars_per_sec)
        self.char_float += speed * dt
        new_count = min(self.total_chars, int(self.char_float))
        if new_count > prev:
            ch = plain[new_count - 1]
            self.shown_chars = new_count
            if ch not in (" ", "\n", "\t"):
                voice = page.get("voice", "voice_narrator")
                if new_count % 2 == 1 or voice in ("voice_boss", "voice_monologue"):
                    self.audio.play_sfx(voice, 0.72)
            # Undertale punctuation micro-pauses for dramatic rhythm!
            if ch in (".", "!", "?"):
                self.pause_timer = 0.16
            elif ch in (",", ";", ":"):
                self.pause_timer = 0.09
            if self.shown_chars >= self.total_chars:
                self.typing = False

    def draw(self, surf: pygame.Surface, time_ms: int, fade_stage: int = 0):
        if not self.active:
            return
        font = get_font()
        page = self.pages[self.page_idx]

        # Memory Echo ethereal vignette backdrop
        if self.is_memory:
            ov = pygame.Surface((INTERNAL_W, INTERNAL_H), pygame.SRCALPHA)
            ov.fill((10, 8, 18, 155))
            surf.blit(ov, (0, 0))
            # Drifting golden memory motes
            for i in range(18):
                mx = int((i * 37 + time_ms * 0.014 * (1 + (i % 3) * 0.3)) % INTERNAL_W)
                my = int((i * 29 - time_ms * 0.018) % (INTERNAL_H - 90))
                alpha = 90 + int(60 * math.sin(time_ms * 0.004 + i))
                pygame.draw.circle(surf, (248, 214, 112), (mx, my), 1 if i % 2 else 2)
            if self.memory_title:
                banner = pygame.Rect(70, 26, INTERNAL_W - 140, 24)
                pygame.draw.rect(surf, (16, 14, 24), banner)
                pygame.draw.rect(surf, COL_GOLD, banner, 1)
                font.draw(
                    surf,
                    f"MEMORY ECHO — {self.memory_title}",
                    INTERNAL_W // 2,
                    33,
                    color=COL_GOLD,
                    scale=1,
                    center_x=True,
                    time_ms=time_ms,
                )

        # Undertale/Deltarune classic bottom dialogue frame
        box = pygame.Rect(14, INTERNAL_H - 80, INTERNAL_W - 28, 70)
        pygame.draw.rect(surf, COL_BLACK, box)
        border_col = COL_GOLD if self.is_memory else COL_WHITE
        pygame.draw.rect(surf, border_col, box, 2)
        pygame.draw.rect(surf, (46, 44, 54), box.inflate(-6, -6), 1)

        # Speaker nameplate tab
        speaker = page.get("speaker")
        if speaker:
            tw = font.measure_plain(speaker, 1) + 14
            tab = pygame.Rect(box.x + 8, box.y - 15, tw, 15)
            pygame.draw.rect(surf, COL_BLACK, tab)
            pygame.draw.rect(surf, border_col, tab, 1)
            font.draw(surf, speaker, tab.x + 7, tab.y + 3, color=COL_GOLD if self.is_memory else COL_WHITE, scale=1)

        # Portrait (Deltarune-style 44x44 framed mugshot!)
        text_x = box.x + 12
        text_w = box.width - 24
        portrait_id = page.get("portrait")
        if portrait_id and portrait_id in self.sprites.portraits:
            pstate = page.get("portrait_state", "muffled")
            pimg = self.sprites.portraits[portrait_id].get(pstate, self.sprites.portraits[portrait_id]["muffled"])
            surf.blit(pimg, (box.x + 10, box.y + 13))
            text_x = box.x + 62
            text_w = box.width - 74

        # Undertale asterisk prefix & typed rich text
        raw_text = page.get("text", "")
        prefix = "* " if not raw_text.startswith("*") else ""
        font.draw(
            surf,
            prefix + raw_text,
            text_x,
            box.y + 11,
            color=COL_WHITE,
            scale=1,
            max_width=text_w,
            max_chars=self.shown_chars + len(prefix),
            time_ms=time_ms,
            line_spacing=3,
        )

        # Choices bar
        choices = page.get("choices")
        if choices and not self.typing:
            cy = box.bottom - 18
            spacing = max(90, text_w // max(1, len(choices)))
            for idx, ch_label in enumerate(choices):
                cx = text_x + 12 + idx * spacing
                if idx == self.choice_idx:
                    soul = self.sprites.souls[min(fade_stage, 4)]
                    surf.blit(soul, (cx - 14, cy - 1))
                    col = COL_GOLD
                else:
                    col = COL_WHITE
                font.draw(surf, ch_label, cx, cy, color=col, scale=1, time_ms=time_ms)
        elif not self.typing:
            # Subtle bouncing continue caret
            bob = 1 if (time_ms // 300) % 2 == 0 else 0
            pygame.draw.polygon(
                surf,
                border_col,
                [(box.right - 14, box.bottom - 12 + bob), (box.right - 8, box.bottom - 12 + bob), (box.right - 11, box.bottom - 8 + bob)],
            )
