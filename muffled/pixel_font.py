"""100% original crisp pixel bitmap font renderer with Undertale/Deltarune rich text tags.

Supports:
  {gold}...{/}  {red}...{/}  {cyan}...{/}  {orange}...{/}  {green}...{/}
  {gray}...{/}  {purple}...{/}  {white}...{/}
  {shake}...{/}  {wave}...{/}  {glitch}...{/}
"""

import math
import random
import re
import pygame

# 6x9 crisp bitmap glyphs (variable advance width computed automatically for clean kerning!)
_RAW_GLYPHS = {
    "A": [
        " #### ",
        "#    #",
        "#    #",
        "######",
        "#    #",
        "#    #",
        "#    #",
        "      ",
        "      ",
    ],
    "B": [
        "##### ",
        "#    #",
        "#    #",
        "##### ",
        "#    #",
        "#    #",
        "##### ",
        "      ",
        "      ",
    ],
    "C": [
        " #### ",
        "#    #",
        "#     ",
        "#     ",
        "#     ",
        "#    #",
        " #### ",
        "      ",
        "      ",
    ],
    "D": [
        "##### ",
        "#    #",
        "#    #",
        "#    #",
        "#    #",
        "#    #",
        "##### ",
        "      ",
        "      ",
    ],
    "E": [
        "######",
        "#     ",
        "#     ",
        "##### ",
        "#     ",
        "#     ",
        "######",
        "      ",
        "      ",
    ],
    "F": [
        "######",
        "#     ",
        "#     ",
        "##### ",
        "#     ",
        "#     ",
        "#     ",
        "      ",
        "      ",
    ],
    "G": [
        " #### ",
        "#    #",
        "#     ",
        "#  ###",
        "#    #",
        "#    #",
        " #### ",
        "      ",
        "      ",
    ],
    "H": [
        "#    #",
        "#    #",
        "#    #",
        "######",
        "#    #",
        "#    #",
        "#    #",
        "      ",
        "      ",
    ],
    "I": [
        "##### ",
        "  #   ",
        "  #   ",
        "  #   ",
        "  #   ",
        "  #   ",
        "##### ",
        "      ",
        "      ",
    ],
    "J": [
        "  ####",
        "    # ",
        "    # ",
        "    # ",
        "#   # ",
        "#   # ",
        " ###  ",
        "      ",
        "      ",
    ],
    "K": [
        "#    #",
        "#   # ",
        "#  #  ",
        "###   ",
        "#  #  ",
        "#   # ",
        "#    #",
        "      ",
        "      ",
    ],
    "L": [
        "#     ",
        "#     ",
        "#     ",
        "#     ",
        "#     ",
        "#     ",
        "######",
        "      ",
        "      ",
    ],
    "M": [
        "#    #",
        "##  ##",
        "# ## #",
        "#    #",
        "#    #",
        "#    #",
        "#    #",
        "      ",
        "      ",
    ],
    "N": [
        "#    #",
        "##   #",
        "# #  #",
        "#  # #",
        "#   ##",
        "#    #",
        "#    #",
        "      ",
        "      ",
    ],
    "O": [
        " #### ",
        "#    #",
        "#    #",
        "#    #",
        "#    #",
        "#    #",
        " #### ",
        "      ",
        "      ",
    ],
    "P": [
        "##### ",
        "#    #",
        "#    #",
        "##### ",
        "#     ",
        "#     ",
        "#     ",
        "      ",
        "      ",
    ],
    "Q": [
        " #### ",
        "#    #",
        "#    #",
        "#    #",
        "#  # #",
        "#   # ",
        " ### #",
        "      ",
        "      ",
    ],
    "R": [
        "##### ",
        "#    #",
        "#    #",
        "##### ",
        "#  #  ",
        "#   # ",
        "#    #",
        "      ",
        "      ",
    ],
    "S": [
        " #### ",
        "#    #",
        "#     ",
        " #### ",
        "     #",
        "#    #",
        " #### ",
        "      ",
        "      ",
    ],
    "T": [
        "######",
        "  #   ",
        "  #   ",
        "  #   ",
        "  #   ",
        "  #   ",
        "  #   ",
        "      ",
        "      ",
    ],
    "U": [
        "#    #",
        "#    #",
        "#    #",
        "#    #",
        "#    #",
        "#    #",
        " #### ",
        "      ",
        "      ",
    ],
    "V": [
        "#    #",
        "#    #",
        "#    #",
        "#    #",
        " #  # ",
        " #  # ",
        "  ##  ",
        "      ",
        "      ",
    ],
    "W": [
        "#    #",
        "#    #",
        "#    #",
        "#    #",
        "# ## #",
        "##  ##",
        "#    #",
        "      ",
        "      ",
    ],
    "X": [
        "#    #",
        " #  # ",
        "  ##  ",
        "  ##  ",
        " #  # ",
        "#    #",
        "#    #",
        "      ",
        "      ",
    ],
    "Y": [
        "#    #",
        " #  # ",
        "  ##  ",
        "  ##  ",
        "  ##  ",
        "  ##  ",
        "  ##  ",
        "      ",
        "      ",
    ],
    "Z": [
        "######",
        "    # ",
        "   #  ",
        "  #   ",
        " #    ",
        "#     ",
        "######",
        "      ",
        "      ",
    ],
    "a": [
        "      ",
        "      ",
        " #### ",
        "     #",
        " #####",
        "#    #",
        " #####",
        "      ",
        "      ",
    ],
    "b": [
        "#     ",
        "#     ",
        "##### ",
        "#    #",
        "#    #",
        "#    #",
        "##### ",
        "      ",
        "      ",
    ],
    "c": [
        "      ",
        "      ",
        " #### ",
        "#    #",
        "#     ",
        "#    #",
        " #### ",
        "      ",
        "      ",
    ],
    "d": [
        "     #",
        "     #",
        " #####",
        "#    #",
        "#    #",
        "#    #",
        " #####",
        "      ",
        "      ",
    ],
    "e": [
        "      ",
        "      ",
        " #### ",
        "#    #",
        "######",
        "#     ",
        " #### ",
        "      ",
        "      ",
    ],
    "f": [
        "  ### ",
        " #    ",
        "####  ",
        " #    ",
        " #    ",
        " #    ",
        " #    ",
        "      ",
        "      ",
    ],
    "g": [
        "      ",
        "      ",
        " #####",
        "#    #",
        "#    #",
        " #####",
        "     #",
        "#    #",
        " #### ",
    ],
    "h": [
        "#     ",
        "#     ",
        "##### ",
        "#    #",
        "#    #",
        "#    #",
        "#    #",
        "      ",
        "      ",
    ],
    "i": [
        "  #   ",
        "      ",
        " ##   ",
        "  #   ",
        "  #   ",
        "  #   ",
        " ###  ",
        "      ",
        "      ",
    ],
    "j": [
        "   #  ",
        "      ",
        "  ##  ",
        "   #  ",
        "   #  ",
        "   #  ",
        "   #  ",
        "#  #  ",
        " ##   ",
    ],
    "k": [
        "#     ",
        "#     ",
        "#   # ",
        "#  #  ",
        "###   ",
        "#  #  ",
        "#   # ",
        "      ",
        "      ",
    ],
    "l": [
        " ##   ",
        "  #   ",
        "  #   ",
        "  #   ",
        "  #   ",
        "  #   ",
        " ###  ",
        "      ",
        "      ",
    ],
    "m": [
        "      ",
        "      ",
        "## ## ",
        "# # # ",
        "# # # ",
        "# # # ",
        "#   # ",
        "      ",
        "      ",
    ],
    "n": [
        "      ",
        "      ",
        "##### ",
        "#    #",
        "#    #",
        "#    #",
        "#    #",
        "      ",
        "      ",
    ],
    "o": [
        "      ",
        "      ",
        " #### ",
        "#    #",
        "#    #",
        "#    #",
        " #### ",
        "      ",
        "      ",
    ],
    "p": [
        "      ",
        "      ",
        "##### ",
        "#    #",
        "#    #",
        "##### ",
        "#     ",
        "#     ",
        "#     ",
    ],
    "q": [
        "      ",
        "      ",
        " #####",
        "#    #",
        "#    #",
        " #####",
        "     #",
        "     #",
        "     #",
    ],
    "r": [
        "      ",
        "      ",
        "# ### ",
        "##   #",
        "#     ",
        "#     ",
        "#     ",
        "      ",
        "      ",
    ],
    "s": [
        "      ",
        "      ",
        " #### ",
        "#     ",
        " #### ",
        "     #",
        "##### ",
        "      ",
        "      ",
    ],
    "t": [
        "  #   ",
        "  #   ",
        "####  ",
        "  #   ",
        "  #   ",
        "  #  #",
        "   ## ",
        "      ",
        "      ",
    ],
    "u": [
        "      ",
        "      ",
        "#    #",
        "#    #",
        "#    #",
        "#    #",
        " #####",
        "      ",
        "      ",
    ],
    "v": [
        "      ",
        "      ",
        "#    #",
        "#    #",
        " #  # ",
        " #  # ",
        "  ##  ",
        "      ",
        "      ",
    ],
    "w": [
        "      ",
        "      ",
        "#    #",
        "#    #",
        "# ## #",
        "##  ##",
        "#    #",
        "      ",
        "      ",
    ],
    "x": [
        "      ",
        "      ",
        "#    #",
        " #  # ",
        "  ##  ",
        " #  # ",
        "#    #",
        "      ",
        "      ",
    ],
    "y": [
        "      ",
        "      ",
        "#    #",
        "#    #",
        "#    #",
        " #####",
        "     #",
        "#    #",
        " #### ",
    ],
    "z": [
        "      ",
        "      ",
        "######",
        "    # ",
        "  ##  ",
        " #    ",
        "######",
        "      ",
        "      ",
    ],
    "0": [
        " #### ",
        "#   ##",
        "#  # #",
        "# #  #",
        "##   #",
        "#    #",
        " #### ",
        "      ",
        "      ",
    ],
    "1": [
        "  ##  ",
        " ###  ",
        "  ##  ",
        "  ##  ",
        "  ##  ",
        "  ##  ",
        "######",
        "      ",
        "      ",
    ],
    "2": [
        " #### ",
        "#    #",
        "     #",
        "  ### ",
        " #    ",
        "#     ",
        "######",
        "      ",
        "      ",
    ],
    "3": [
        " #### ",
        "#    #",
        "     #",
        "  ### ",
        "     #",
        "#    #",
        " #### ",
        "      ",
        "      ",
    ],
    "4": [
        "   ## ",
        "  # # ",
        " #  # ",
        "#   # ",
        "######",
        "    # ",
        "    # ",
        "      ",
        "      ",
    ],
    "5": [
        "######",
        "#     ",
        "##### ",
        "     #",
        "     #",
        "#    #",
        " #### ",
        "      ",
        "      ",
    ],
    "6": [
        " #### ",
        "#     ",
        "##### ",
        "#    #",
        "#    #",
        "#    #",
        " #### ",
        "      ",
        "      ",
    ],
    "7": [
        "######",
        "     #",
        "    # ",
        "   #  ",
        "  #   ",
        "  #   ",
        "  #   ",
        "      ",
        "      ",
    ],
    "8": [
        " #### ",
        "#    #",
        "#    #",
        " #### ",
        "#    #",
        "#    #",
        " #### ",
        "      ",
        "      ",
    ],
    "9": [
        " #### ",
        "#    #",
        "#    #",
        " #####",
        "     #",
        "#    #",
        " #### ",
        "      ",
        "      ",
    ],
    ".": [
        "      ",
        "      ",
        "      ",
        "      ",
        "      ",
        " ##   ",
        " ##   ",
        "      ",
        "      ",
    ],
    ",": [
        "      ",
        "      ",
        "      ",
        "      ",
        "      ",
        "  ##  ",
        "  ##  ",
        "  #   ",
        " #    ",
    ],
    "!": [
        "  ##  ",
        "  ##  ",
        "  ##  ",
        "  ##  ",
        "      ",
        "  ##  ",
        "  ##  ",
        "      ",
        "      ",
    ],
    "?": [
        " #### ",
        "#    #",
        "    # ",
        "   #  ",
        "   #  ",
        "      ",
        "   #  ",
        "      ",
        "      ",
    ],
    "'": [
        "  ##  ",
        "  ##  ",
        "  #   ",
        "      ",
        "      ",
        "      ",
        "      ",
        "      ",
        "      ",
    ],
    '"': [
        " #  # ",
        " #  # ",
        " #  # ",
        "      ",
        "      ",
        "      ",
        "      ",
        "      ",
        "      ",
    ],
    "-": [
        "      ",
        "      ",
        "      ",
        " #### ",
        "      ",
        "      ",
        "      ",
        "      ",
        "      ",
    ],
    "_": [
        "      ",
        "      ",
        "      ",
        "      ",
        "      ",
        "      ",
        "######",
        "      ",
        "      ",
    ],
    ":": [
        "      ",
        "      ",
        "  ##  ",
        "  ##  ",
        "      ",
        "  ##  ",
        "  ##  ",
        "      ",
        "      ",
    ],
    ";": [
        "      ",
        "      ",
        "  ##  ",
        "  ##  ",
        "      ",
        "  ##  ",
        "  ##  ",
        "  #   ",
        " #    ",
    ],
    "/": [
        "     #",
        "    # ",
        "   #  ",
        "  #   ",
        " #    ",
        "#     ",
        "#     ",
        "      ",
        "      ",
    ],
    "\\": [
        "#     ",
        " #    ",
        "  #   ",
        "   #  ",
        "    # ",
        "     #",
        "     #",
        "      ",
        "      ",
    ],
    "(": [
        "   ## ",
        "  #   ",
        " #    ",
        " #    ",
        " #    ",
        "  #   ",
        "   ## ",
        "      ",
        "      ",
    ],
    ")": [
        " ##   ",
        "   #  ",
        "    # ",
        "    # ",
        "    # ",
        "   #  ",
        " ##   ",
        "      ",
        "      ",
    ],
    "[": [
        " ###  ",
        " #    ",
        " #    ",
        " #    ",
        " #    ",
        " #    ",
        " ###  ",
        "      ",
        "      ",
    ],
    "]": [
        " ###  ",
        "   #  ",
        "   #  ",
        "   #  ",
        "   #  ",
        "   #  ",
        " ###  ",
        "      ",
        "      ",
    ],
    "*": [
        "      ",
        "  #   ",
        "# # # ",
        " ###  ",
        "# # # ",
        "  #   ",
        "      ",
        "      ",
        "      ",
    ],
    "+": [
        "      ",
        "  #   ",
        "  #   ",
        "##### ",
        "  #   ",
        "  #   ",
        "      ",
        "      ",
        "      ",
    ],
    "=": [
        "      ",
        "      ",
        "##### ",
        "      ",
        "##### ",
        "      ",
        "      ",
        "      ",
        "      ",
    ],
    "&": [
        " ###  ",
        "#   # ",
        " ###  ",
        "#  #  ",
        "#   # ",
        "#  # #",
        " ##  #",
        "      ",
        "      ",
    ],
    "%": [
        "##   #",
        "##  # ",
        "   #  ",
        "  #   ",
        " #    ",
        "#  ## ",
        "#  ## ",
        "      ",
        "      ",
    ],
    "<": [
        "    # ",
        "   #  ",
        "  #   ",
        " #    ",
        "  #   ",
        "   #  ",
        "    # ",
        "      ",
        "      ",
    ],
    ">": [
        " #    ",
        "  #   ",
        "   #  ",
        "    # ",
        "   #  ",
        "  #   ",
        " #    ",
        "      ",
        "      ",
    ],
    "~": [
        "      ",
        "      ",
        " ##  #",
        "#  ## ",
        "      ",
        "      ",
        "      ",
        "      ",
        "      ",
    ],
    "#": [
        " #  # ",
        "######",
        " #  # ",
        " #  # ",
        "######",
        " #  # ",
        "      ",
        "      ",
        "      ",
    ],
    "|": [
        "  #   ",
        "  #   ",
        "  #   ",
        "  #   ",
        "  #   ",
        "  #   ",
        "  #   ",
        "      ",
        "      ",
    ],
    "—": [
        "      ",
        "      ",
        "      ",
        "######",
        "      ",
        "      ",
        "      ",
        "      ",
        "      ",
    ],
    "…": [
        "      ",
        "      ",
        "      ",
        "      ",
        "      ",
        "# # # ",
        "# # # ",
        "      ",
        "      ",
    ],
    " ": [
        "      ",
        "      ",
        "      ",
        "      ",
        "      ",
        "      ",
        "      ",
        "      ",
        "      ",
    ],
}

# Normalize Unicode punctuation into supported glyphs
_CHAR_MAP = {
    "’": "'",
    "‘": "'",
    "“": '"',
    "”": '"',
    "–": "-",
}

TAG_COLORS = {
    "white": (245, 243, 238),
    "gold": (248, 210, 96),
    "red": (232, 74, 78),
    "cyan": (96, 220, 242),
    "orange": (250, 152, 62),
    "green": (112, 218, 128),
    "gray": (140, 138, 148),
    "purple": (192, 132, 244),
    "blue": (110, 168, 246),
}

_TAG_RE = re.compile(r"\{([a-zA-Z/]+)\}")


def strip_tags(text: str) -> str:
    return _TAG_RE.sub("", text)


def parse_rich_text(text: str, default_color=(245, 243, 238)):
    """Returns list of dicts: {'ch': char, 'color': rgb, 'shake': bool, 'wave': bool, 'glitch': bool}."""
    tokens = []
    color_stack = [default_color]
    shake = False
    wave = False
    glitch = False
    i = 0
    n = len(text)
    while i < n:
        if text[i] == "{":
            m = _TAG_RE.match(text, i)
            if m:
                tag = m.group(1).lower()
                if tag == "/":
                    if len(color_stack) > 1:
                        color_stack.pop()
                    shake = False
                    wave = False
                    glitch = False
                elif tag in TAG_COLORS:
                    color_stack.append(TAG_COLORS[tag])
                elif tag == "shake":
                    shake = True
                elif tag == "wave":
                    wave = True
                elif tag == "glitch":
                    glitch = True
                i = m.end()
                continue
        ch = _CHAR_MAP.get(text[i], text[i])
        tokens.append({
            "ch": ch,
            "color": color_stack[-1],
            "shake": shake,
            "wave": wave,
            "glitch": glitch,
        })
        i += 1
    return tokens


class PixelFont:
    """Crisp pixel-perfect bitmap font with caching and rich text effects."""

    def __init__(self):
        self._cache = {}
        self._glyph_widths = {}
        for ch, rows in _RAW_GLYPHS.items():
            if ch == " ":
                self._glyph_widths[ch] = 4
            else:
                max_x = 0
                for row in rows:
                    for idx, px in enumerate(row):
                        if px == "#":
                            max_x = max(max_x, idx + 1)
                self._glyph_widths[ch] = max(3, max_x) + 1  # +1px crisp kerning

    def _get_glyph_surface(self, ch: str, color, scale: int) -> pygame.Surface:
        ch = _CHAR_MAP.get(ch, ch)
        if ch not in _RAW_GLYPHS:
            ch = "?"
        key = (ch, color, scale)
        surf = self._cache.get(key)
        if surf is not None:
            return surf
        rows = _RAW_GLYPHS[ch]
        w = 6 * scale
        h = 9 * scale
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        for y, row in enumerate(rows):
            for x, px in enumerate(row):
                if px == "#":
                    if scale == 1:
                        surf.set_at((x, y), color)
                    else:
                        pygame.draw.rect(surf, color, (x * scale, y * scale, scale, scale))
        self._cache[key] = surf
        return surf

    def char_width(self, ch: str, scale: int = 1) -> int:
        ch = _CHAR_MAP.get(ch, ch)
        return self._glyph_widths.get(ch, 6) * scale

    def line_height(self, scale: int = 1) -> int:
        return 11 * scale

    def measure_plain(self, text: str, scale: int = 1) -> int:
        plain = strip_tags(text)
        return sum(self.char_width(c, scale) for c in plain)

    def wrap_tokens(self, tokens, max_width: int, scale: int = 1):
        """Word-wrap rich tokens into lines while preserving tags and newlines."""
        lines = []
        current_line = []
        current_w = 0

        # Split into explicit lines first
        paragraphs = []
        para = []
        for tok in tokens:
            if tok["ch"] == "\n":
                paragraphs.append(para)
                para = []
            else:
                para.append(tok)
        paragraphs.append(para)

        for para in paragraphs:
            if not para:
                lines.append([])
                continue
            # Group into words (spaces separate words)
            words = []
            word = []
            for tok in para:
                if tok["ch"] == " ":
                    if word:
                        words.append(word)
                        word = []
                    words.append([tok])
                else:
                    word.append(tok)
            if word:
                words.append(word)

            current_line = []
            current_w = 0
            for w_toks in words:
                w_px = sum(self.char_width(t["ch"], scale) for t in w_toks)
                if w_toks[0]["ch"] == " " and not current_line:
                    continue
                if max_width and current_line and current_w + w_px > max_width:
                    lines.append(current_line)
                    if w_toks[0]["ch"] == " ":
                        current_line = []
                        current_w = 0
                    else:
                        current_line = list(w_toks)
                        current_w = w_px
                else:
                    current_line.extend(w_toks)
                    current_w += w_px
            lines.append(current_line)
        return lines

    def draw(
        self,
        surface: pygame.Surface,
        text: str,
        x: int,
        y: int,
        color=(245, 243, 238),
        scale: int = 1,
        max_width: int = None,
        center_x: bool = False,
        shadow: bool = True,
        max_chars: int = None,
        time_ms: int = 0,
        line_spacing: int = 2,
    ):
        tokens = parse_rich_text(text, default_color=color)
        lines = self.wrap_tokens(tokens, max_width, scale)
        lh = (9 + line_spacing) * scale
        drawn = 0
        cy = y
        glitch_chars = "!@#$%^&*?0123456789/\\~|-."
        for line_idx, line in enumerate(lines):
            line_w = sum(self.char_width(t["ch"], scale) for t in line)
            cx = (x - line_w // 2) if center_x else x
            for char_idx, tok in enumerate(line):
                if max_chars is not None and drawn >= max_chars:
                    return
                drawn += 1
                ch = tok["ch"]
                c = tok["color"]
                ox, oy = 0, 0
                if tok["shake"]:
                    ox = random.randint(-1, 1) * scale
                    oy = random.randint(-1, 1) * scale
                if tok["wave"]:
                    oy += int(round(math.sin(time_ms * 0.008 + char_idx * 0.65) * 1.5 * scale))
                if tok["glitch"]:
                    if (time_ms // 45 + char_idx * 7 + line_idx * 13) % 5 == 0:
                        ch = glitch_chars[(time_ms // 30 + char_idx * 11) % len(glitch_chars)]
                        c = (205, 205, 215) if (char_idx % 2 == 0) else (120, 120, 130)
                    ox += random.randint(-1, 1) * scale
                    oy += random.randint(-1, 1)

                if ch != " ":
                    if shadow:
                        sh = self._get_glyph_surface(ch, (10, 10, 16), scale)
                        surface.blit(sh, (cx + ox + scale, cy + oy + scale))
                    glyph = self._get_glyph_surface(ch, c, scale)
                    surface.blit(glyph, (cx + ox, cy + oy))
                cx += self.char_width(tok["ch"], scale)
            cy += lh


# Shared singleton created once pygame is initialized
_FONT_INSTANCE = None


def get_font() -> PixelFont:
    global _FONT_INSTANCE
    if _FONT_INSTANCE is None:
        _FONT_INSTANCE = PixelFont()
    return _FONT_INSTANCE
