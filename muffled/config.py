"""MUFFLED — Core configuration, palettes, constants, and item/weapon definitions."""

import os

# Paths
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(PROJECT_ROOT, "assets")
OST_DIR = os.path.join(ASSETS_DIR, "audio", "ost")
OST_MANIFEST_PATH = os.path.join(OST_DIR, "ost_manifest.json")
SAVE_PATH = os.path.join(PROJECT_ROOT, "save_data.json")

# Display (crisp Deltarune-like 16:9 pixel canvas integer-scaled cleanly)
INTERNAL_W = 480
INTERNAL_H = 270
DEFAULT_SCALE = 2
FPS = 60
TILE_SIZE = 24

# Core UI Colors (moody, mature high-contrast palette)
COL_BLACK = (6, 6, 10)
COL_WHITE = (238, 236, 234)
COL_GRAY = (126, 124, 134)
COL_DARK_GRAY = (42, 42, 52)
COL_GOLD = (224, 186, 104)
COL_BLUE = (96, 128, 238)
COL_RED = (196, 44, 52)
COL_DARK_RED = (62, 16, 22)
COL_BLOOD = (138, 18, 24)
COL_CYAN = (86, 198, 226)
COL_ORANGE = (228, 134, 54)
COL_GREEN = (92, 178, 114)
COL_PURPLE = (158, 108, 212)

# Region IDs in canonical story order
REGIONS = ["outskirts", "village", "mines", "mountains", "desert"]
DUNGEON_REGIONS = ["village", "mines", "mountains", "desert"]

REGION_TITLES = {
    "outskirts": ("THE OUTSKIRTS", "THE BEGINNING"),
    "village": ("ASHBROOK", "ASHBROOK — AWAKENED"),
    "mines": ("DEEPVEIN HOLLOW", "DEEPVEIN — UNBURIED"),
    "mountains": ("FROSTSPIRE RIDGE", "FROSTSPIRE — THAWED"),
    "desert": ("GLASSDUNE EXPANSE", "GLASSDUNE — CLEAR"),
}

# Post-boss restoration cutscenes (never tell the player why stats/color drop — let them mull over it!)
SACRIFICE_MEMORIES = {
    "village": {
        "title": "ASHBROOK",
        "lines": [
            "Yellow light spills out across the brickwork.",
            "Bells start ringing down in the square. Almost too loud.",
            "Your hands feel cold.",
        ],
    },
    "mines": {
        "title": "DEEPVEIN HOLLOW",
        "lines": [
            "Violet light runs back up the wet shaft walls.",
            "Voices carry up from the lower tunnels.",
            "Your chest feels weirdly quiet.",
        ],
    },
    "mountains": {
        "title": "FROSTSPIRE RIDGE",
        "lines": [
            "The whiteout breaks all at once. Pale morning hits the ridge.",
            "Someone is shouting a name down the switchbacks.",
            "Wind hits your coat, though you barely feel it.",
        ],
    },
    "desert": {
        "title": "GLASSDUNE EXPANSE",
        "lines": [
            "The glare splits into clear dusk.",
            "Lanterns come on one by one down in the oasis.",
            "You look at your sleeves. Just black and white.",
        ],
    },
    "broken_hearth": {
        "title": "BROKEN HEARTH",
        "lines": [
            "The last spring snaps. Every gear stops dead.",
            "Both bells hang still.",
            "Nothing ticks anymore.",
        ],
    },
}


def get_player_stats(cleared_count: int, weapon_id: str = "rusty_dagger"):
    c = max(0, min(4, cleared_count))
    max_hp = 100 - c * 10           # 100 -> 90 -> 80 -> 70 -> 60
    max_stamina = 100 - c * 10      # 100 -> 90 -> 80 -> 70 -> 60
    # Subtle hidden speed decay (1.0 -> 0.96 -> 0.92 -> 0.88 -> 0.84)
    speed_mult = 1.0 - c * 0.04
    # Hidden attack decay (-6% per dungeon), offset by finding sharper weapons
    atk_mult = 1.0 - c * 0.06
    weapon_bonus = WEAPONS.get(weapon_id, WEAPONS["rusty_dagger"])["atk"]
    effective_atk = max(7, int(round((13 + weapon_bonus) * atk_mult)))
    sat_table = [1.0, 0.70, 0.44, 0.18, 0.0]
    return {
        "max_hp": max_hp,
        "max_stamina": max_stamina,
        "move_speed": 108.0 * speed_mult,
        "attack": effective_atk,
        "speed_mult": speed_mult,
        "atk_mult": atk_mult,
        "saturation": sat_table[c],
        "fade_stage": c,
    }


WEAPONS = {
    "rusty_dagger": {
        "name": "Notched Iron Shiv",
        "atk": 4,
        "range": 28,
        "desc": "A pitted iron blade wrapped in dark blue cloth. Dried rust clings to the tang.",
        "faded_desc": "A dull shard of iron. You cannot recall why you wrapped the hilt.",
    },
    "pickblade": {
        "name": "Deepvein Splitting Pick",
        "atk": 9,
        "range": 33,
        "desc": "Heavy miner's iron ground down to a cruel edge. Bites cleanly through static.",
        "faded_desc": "Cold iron. Heavy in colorless fingers.",
    },
    "frost_glaive": {
        "name": "Frostspire Cleaver",
        "atk": 15,
        "range": 37,
        "desc": "A long steel mountaineer's ice-blade stained with old frost and grit.",
        "faded_desc": "Sharp steel. You cannot feel the freeze on the grip.",
    },
    "sunstone_edge": {
        "name": "Observatory Glassblade",
        "atk": 22,
        "range": 39,
        "desc": "Forged from fractured starlight lens-glass. Cuts raw silence apart.",
        "faded_desc": "A pale prism held by someone who casts no color.",
    },
}

ITEMS = {
    "sweetroll": {
        "name": "Stale Hearthbread",
        "heal": 26,
        "desc": "Dry crust from a cold oven. Still keeps you standing. (+26 HP)",
        "faded_desc": "Tastes like dry ash. Mends 26 HP.",
        "color": (196, 152, 98),
    },
    "warm_cider": {
        "name": "Bitter Cider",
        "heal": 36,
        "desc": "Sharp, dark apple cider salvaged from Ashbrook's cellars. (+36 HP)",
        "faded_desc": "Cold liquid in dark glass. Restores 36 HP.",
        "color": (176, 98, 56),
    },
    "glow_broth": {
        "name": "Cave Broth",
        "heal": 44,
        "desc": "Salty miner's ration boiled over a lamp flame. (+44 HP)",
        "faded_desc": "Warmth in a dented tin you barely feel. (+44 HP)",
        "color": (96, 178, 158),
    },
    "spiced_cocoa": {
        "name": "Black Summit Coffee",
        "heal": 54,
        "desc": "Bitter, scalding mountain brew that forces exhausted lungs awake. (+54 HP)",
        "faded_desc": "Dark water. Keeps the heart beating. (+54 HP)",
        "color": (132, 86, 68),
    },
    "starlight_fig": {
        "name": "Withered Oasis Fig",
        "heal": 64,
        "desc": "Sun-dried desert fruit preserved inside waxed cloth. (+64 HP)",
        "faded_desc": "Pale pulp. Holds your fractures together. (+64 HP)",
        "color": (158, 102, 192),
    },
    "memory_petal": {
        "name": "Blood-Stained Petal",
        "heal": 85,
        "desc": "A pressed dark-blue blossom that refuses to lose its pigment. (+85 HP)",
        "faded_desc": "The last sharp pulse of color against your grey palm. (+85 HP)",
        "color": (118, 152, 242),
    },
}

# Exact story text for the Undertale-style "Once Upon a Time" Intro & Final Reprise
INTRO_SLIDES_CORRUPTED = [
    "There was once a world where all lived happily.",
    "A joyful, colourful world where everyone made vibrant, beautiful memories.",
    "It was all until . . . . . . . . . . . . . the static.",
    "It began leaping from soul to soul, erasing all life and memories in an instant.",
    "And at the end, all that was left was a monotone society of lost souls.",
    "Yet there wa{glitch}uejf9-13-23-1-20-3-8-9-14-7eefswR{/} of these souls...",
    "{glitch}..   .-- .. .-.. .-..   - .- -.- . Wp-t9d30!LZf{/}",
    "One day, there was one that appeared over the horizon. His name was . . . . . . . . . . . . . . . . .",
]

INTRO_SLIDES_REPRISE = [
    "There was once a world where all lived happily.",
    "A joyful, colourful world where everyone made vibrant, beautiful memories.",
    "It was all until . . . . . . . . . . . . . the static.",
    "It began leaping from soul to soul, erasing all life and memories in an instant.",
    "And at the end, all that was left was a monotone society of lost souls.",
    "Yet there was only one way to recover the memories of these souls...",
    "To sacrifice one's own memories in hope of another's revival.",
    "One day, there was one that appeared over the horizon. His name was . . . . . . . . . . . . . . . . .",
]

# Exact Final Monologue after clicking "GIVE UP" against THE STATIC
FINAL_MONOLOGUE_PAGES = [
    "You have nothing to give. You have nothing to lose.\nYou have done well.\nYou have done well.",
    "What is the beginning for them\nIs the end for you.",
    "What you have given them.\nWas not any possession of yours.\nBut your own passion and sentience.",
    "You may turn yourself in now.\nYou did your job well.",
    "Let the static take you.\nYou have achieved what you wanted...",
    "But at what cost?",
]
