"""MUFFLED — 50 Undertale-Style Handcrafted Rooms, Long Solemn Walkways, Killable Talking NPCs & Sparse Raw Writing."""

from muffled.config import TILE_SIZE


def _make_grid(w, h, fill=".", border="#"):
    g = [[fill for _ in range(w)] for _ in range(h)]
    if border:
        for x in range(w):
            g[0][x] = border
            g[h - 1][x] = border
        for y in range(h):
            g[y][0] = border
            g[y][w - 1] = border
    return g


def _rect(g, x0, y0, x1, y1, ch):
    h, w = len(g), len(g[0])
    for y in range(max(0, y0), min(h, y1 + 1)):
        for x in range(max(0, x0), min(w, x1 + 1)):
            g[y][x] = ch


def _line_h(g, y, x0, x1, ch, thick=1):
    for t in range(thick):
        _rect(g, x0, y + t, x1, y + t, ch)


def _line_v(g, x, y0, y1, ch, thick=1):
    for t in range(thick):
        _rect(g, x + t, y0, x + t, y1, ch)


def _open_exit(g, side, pos, width=2, ch="p"):
    h, w = len(g), len(g[0])
    if side == "east":
        _rect(g, w - 1, pos, w - 1, pos + width - 1, ch)
    elif side == "west":
        _rect(g, 0, pos, 0, pos + width - 1, ch)
    elif side == "north":
        _rect(g, pos, 0, pos + width - 1, 0, ch)
    elif side == "south":
        _rect(g, pos, h - 1, pos + width - 1, h - 1, ch)


def _sprinkle(g, coords, ch):
    h, w = len(g), len(g[0])
    for x, y in coords:
        if 0 <= y < h and 0 <= x < w:
            g[y][x] = ch


def _to_strings(g):
    return ["".join(row) for row in g]


def _px(tx, ty):
    return (tx * TILE_SIZE + TILE_SIZE // 2, ty * TILE_SIZE + TILE_SIZE // 2)


# ======================================================================
# 14 SPARSE, JAGGED, AUTHENTIC MEMORY ECHOES (No melodramatic filler!)
# ======================================================================
MEMORY_ECHOES = {
    "mem_00_postcard": {
        "title": "Postcard",
        "region": "outskirts",
        "pages": [
            {"text": "'Stop ignoring my letters. Come back to Ashbrook anyway. The sky looks wrong.'", "voice": "voice_warm"},
        ],
    },
    "mem_01_kite": {
        "title": "Wet Twine",
        "region": "village",
        "pages": [
            {"text": "'Don't look at the belltower, Pip. Keep your eyes on my shoes. Just watch my shoes.'", "speaker": "Mara", "portrait": "mara", "portrait_state": "restored", "voice": "voice_warm"},
        ],
    },
    "mem_02_supper": {
        "title": "Cold Bowl",
        "region": "village",
        "pages": [
            {"text": "'Lock it from the inside. If they knock and can't say their own name, leave them on the porch.'", "speaker": "Ellis", "portrait": "ellis", "portrait_state": "restored", "voice": "voice_warm"},
        ],
    },
    "mem_09_pantry": {
        "title": "Scratched Brick",
        "region": "village",
        "pages": [
            {"text": "Fingernail marks in dry plaster.\n'HER NAME WAS—'", "voice": "voice_hollow"},
        ],
    },
    "mem_10_toll": {
        "title": "Bell Rope",
        "region": "village",
        "pages": [
            {"text": "'Pulled it twice to warn the road. Third pull I couldn't remember why my hands were wet.'", "voice": "voice_warm"},
        ],
    },
    "mem_03_canary": {
        "title": "Bent Cage",
        "region": "mines",
        "pages": [
            {"text": "'Whistle something stupid. Anything. Just don't let it get quiet down here.'", "speaker": "Bram", "portrait": "bram", "portrait_state": "restored", "voice": "voice_warm"},
        ],
    },
    "mem_04_beam": {
        "title": "Timber Seven",
        "region": "mines",
        "pages": [
            {"text": "Initials gouged deep into rot.\n'I forgot my mother's voice at noon. Don't let me forget yours.'", "voice": "voice_warm"},
        ],
    },
    "mem_11_tally": {
        "title": "Chalk Slate",
        "region": "mines",
        "pages": [
            {"text": "'Day 3. All twelve of us still sitting here. Nobody remembers which tunnel goes up.'", "voice": "voice_hollow"},
        ],
    },
    "mem_05_letter": {
        "title": "Frozen Page",
        "region": "mountains",
        "pages": [
            {"text": "'Soren—if I don't make it off the ridge, don't climb up after me. I'm already forgetting why I came.'", "voice": "voice_warm"},
        ],
    },
    "mem_06_ribbons": {
        "title": "Knotted Cloth",
        "region": "mountains",
        "pages": [
            {"text": "'Tie one every ten steps. Even if your head goes blank, follow the knots.'", "speaker": "Soren", "portrait": "soren", "portrait_state": "restored", "voice": "voice_warm"},
        ],
    },
    "mem_12_gloves": {
        "title": "Wool Gloves",
        "region": "mountains",
        "pages": [
            {"text": "'My hands stopped hurting an hour ago. Take these if you still feel cold.'", "voice": "voice_warm"},
        ],
    },
    "mem_07_fireflies": {
        "title": "Broken Glass",
        "region": "desert",
        "pages": [
            {"text": "'We kept bugs in jars so the dark wouldn't freak us out. Eventually we stopped caring.'", "voice": "voice_warm"},
        ],
    },
    "mem_08_orion": {
        "title": "Scratched Brass",
        "region": "desert",
        "pages": [
            {"text": "'Forgot her laugh this morning. If nothing's left of me by night, look up at Orion.'", "speaker": "Nadia", "portrait": "nadia", "portrait_state": "restored", "voice": "voice_warm"},
        ],
    },
    "mem_13_waterskin": {
        "title": "Slashed Leather",
        "region": "desert",
        "pages": [
            {"text": "'Thirst only works if you still want to be alive.'", "voice": "voice_hollow"},
        ],
    },
}


def build_world():
    """Constructs all 50 sprawling, Undertale-proportioned rooms across the 5 regions."""
    rooms = {}

    # ==================================================================
    # REGION 0: THE OUTSKIRTS / THE BEGINNING (8 rooms)
    # ==================================================================
    # 1. SPAWN ROOM — Vast 56-tile pitch-black void, single stone/dirt path, unkillable Lamppost-Man under very dim light!
    g = _make_grid(56, 15, "V", "V")
    _line_h(g, 7, 2, 55, "p", 2)
    _open_exit(g, "east", 7, 2, "p")
    rooms["out_01_horizon"] = {
        "id": "out_01_horizon",
        "region": "outskirts",
        "name": "The Dark Path",
        "pitch_black": True,
        "ost_muffled": "03_outskirts_gloomy",
        "ost_restored": "24_the_beginning_walk",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (55 * TILE_SIZE - 6, 7 * TILE_SIZE, 12, 2 * TILE_SIZE), "target": "out_01b_long_bridge", "tx": 2 * TILE_SIZE, "ty": 7 * TILE_SIZE + 12},
        ],
        "save_lanterns": [],
        "lamppost_men": [
            {
                "id": "lp_spawn",
                "pos": _px(24, 6),
                "is_checkpoint": True,
                "unkillable": True,
                "muffled_lines": [
                    {"speaker": "???", "portrait": "lamppost", "portrait_state": "muffled", "voice": "voice_hollow",
                     "text": "..."},
                ],
                "restored_lines": [
                    {"speaker": "???", "portrait": "lamppost", "portrait_state": "muffled", "voice": "voice_warm",
                     "text": "The road east is so bright now. Why are you still standing in the dark with me?"},
                ],
            }
        ],
        "fallen_husks": [],
        "npcs": [],
        "enemies": [],
        "interactables": [],
        "chests": [],
        "memories": [],
    }

    # 2. LONG DARK VIADUCT (NEW — 54-tile Undertale Waterfall/Ruins style narrow walkway over black void!)
    g = _make_grid(54, 15, "V", "V")
    _line_h(g, 6, 0, 53, "r", 1)
    _line_h(g, 7, 0, 53, "p", 2)
    _line_h(g, 9, 0, 53, "w", 1)
    # Small asymmetrical viewing alcove halfway across!
    _rect(g, 24, 3, 29, 6, "p")
    _line_h(g, 2, 23, 30, "r", 1)
    _line_v(g, 23, 3, 6, "r", 1)
    _line_v(g, 30, 3, 6, "r", 1)
    _sprinkle(g, [(10, 6), (20, 6), (34, 6), (44, 6)], "L")
    _open_exit(g, "west", 7, 2, "p")
    _open_exit(g, "east", 7, 2, "p")
    rooms["out_01b_long_bridge"] = {
        "id": "out_01b_long_bridge",
        "region": "outskirts",
        "name": "Silent Viaduct",
        "ost_muffled": "03_outskirts_gloomy",
        "ost_restored": "24_the_beginning_walk",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (0, 7 * TILE_SIZE, 10, 2 * TILE_SIZE), "target": "out_01_horizon", "tx": 53 * TILE_SIZE, "ty": 7 * TILE_SIZE + 12},
            {"rect": (53 * TILE_SIZE - 6, 7 * TILE_SIZE, 12, 2 * TILE_SIZE), "target": "out_01c_ash_road", "tx": 2 * TILE_SIZE, "ty": 9 * TILE_SIZE + 12},
        ],
        "save_lanterns": [],
        "fallen_husks": [
            {"pos": _px(38, 8), "text": None},
        ],
        "npcs": [
            {
                "id": "npc_viaduct_carrier", "sprite": "carrier", "portrait": "carrier", "pos": _px(26, 4),
                "muffled_lines": [
                    {"speaker": "Scourer", "portrait": "carrier", "portrait_state": "muffled", "voice": "voice_hollow", "text": "..."},
                ],
                "restored_lines": [
                    {"speaker": "Porter", "portrait": "carrier", "portrait_state": "restored", "voice": "voice_warm",
                     "text": "I walked back and forth on this bridge carrying nothing in my basket. God, my shoulders are killing me."},
                ],
            }
        ],
        "enemies": [],  # Pure quiet Undertale atmosphere!
        "interactables": [],
        "chests": [],
        "memories": [],
    }

    # 3. Ash Causeway (46 tiles long, winding asymmetrical road, ONE lone Static Tear!)
    g = _make_grid(46, 18, "V", "V")
    _rect(g, 1, 4, 44, 14, ".")
    _line_h(g, 3, 1, 44, "w", 1)
    _line_h(g, 15, 1, 44, "w", 1)
    _rect(g, 4, 4, 12, 6, "T")
    _rect(g, 22, 12, 34, 14, "T")
    _rect(g, 32, 4, 39, 6, "T")
    # Winding asymmetrical stone road!
    _line_h(g, 9, 0, 16, "p", 2)
    _line_v(g, 15, 7, 10, "p", 2)
    _line_h(g, 7, 15, 29, "p", 2)
    _line_v(g, 28, 7, 11, "p", 2)
    _line_h(g, 10, 28, 45, "p", 2)
    _sprinkle(g, [(14, 6), (26, 6), (20, 11), (36, 9)], "P")
    _open_exit(g, "west", 9, 2, "p")
    _open_exit(g, "east", 10, 2, "p")
    rooms["out_01c_ash_road"] = {
        "id": "out_01c_ash_road",
        "region": "outskirts",
        "name": "Ash Causeway",
        "ost_muffled": "03_outskirts_gloomy",
        "ost_restored": "24_the_beginning_walk",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (0, 9 * TILE_SIZE, 10, 2 * TILE_SIZE), "target": "out_01b_long_bridge", "tx": 51 * TILE_SIZE, "ty": 7 * TILE_SIZE + 12},
            {"rect": (45 * TILE_SIZE - 6, 10 * TILE_SIZE, 12, 2 * TILE_SIZE), "target": "out_02_crossroads", "tx": 2 * TILE_SIZE, "ty": 13 * TILE_SIZE + 12},
        ],
        "save_lanterns": [],
        "lamppost_men": [
            {
                "id": "lp_causeway",
                "pos": _px(10, 8),
                "muffled_lines": [
                    {"speaker": "Scourer", "portrait": "lamppost", "portrait_state": "muffled", "voice": "voice_hollow", "text": "...don't."},
                ],
                "restored_lines": [
                    {"speaker": "Traveler", "portrait": "villager", "portrait_state": "restored", "voice": "voice_warm",
                     "text": "I sat under that busted lamp so long I forgot I had legs. Hey—are you okay? You look sick."},
                ],
            }
        ],
        "fallen_husks": [
            {"pos": _px(18, 12), "text": None},  # Completely silent corpse!
        ],
        "npcs": [],
        "enemies": [
            {"kind": "hollow_scourer", "pos": _px(34, 10)},  # Single jarring first Static Tear!
        ],
        "interactables": [
            {"kind": "sign", "pos": _px(5, 8), "text_muffled": ["CROSSROADS  -->"], "text_restored": ["CROSSROADS  -->"]},
        ],
        "chests": [
            {"id": "chest_horizon_roll", "pos": _px(22, 5), "item": "sweetroll", "msg": "Took Stale Hearthbread."},
        ],
        "memories": [],
    }

    # 4. Outskirts Crossroads (40x28 grand Undertale Ruins-style hub!)
    g = _make_grid(40, 28, "V", "V")
    _rect(g, 2, 2, 37, 25, ".")
    _line_h(g, 1, 1, 38, "w", 1)
    _line_h(g, 26, 1, 38, "w", 1)
    _line_v(g, 1, 1, 26, "#", 1)
    _line_v(g, 38, 1, 26, "#", 1)
    # Sculpted asymmetrical plaza & ruined colonnade
    _rect(g, 15, 10, 24, 17, "p")
    _line_h(g, 13, 0, 39, "p", 2)
    _line_v(g, 19, 0, 27, "p", 2)
    _line_v(g, 8, 0, 14, "p", 2)
    _line_v(g, 8, 14, 27, "p", 2)
    _line_v(g, 31, 14, 27, "p", 2)
    _rect(g, 3, 3, 6, 8, "T")
    _rect(g, 29, 3, 36, 9, "T")
    _rect(g, 2, 18, 6, 24, "T")
    _rect(g, 34, 18, 36, 24, "T")
    _sprinkle(g, [(15, 10), (24, 10), (15, 17), (24, 17), (18, 4), (21, 4), (18, 22), (21, 22)], "P")
    _sprinkle(g, [(12, 12), (27, 12), (17, 7), (22, 7)], "L")
    _open_exit(g, "west", 13, 2, "p")
    _open_exit(g, "east", 13, 2, "p")
    _open_exit(g, "south", 19, 2, "p")
    _open_exit(g, "north", 19, 2, "p")
    _open_exit(g, "south", 31, 2, "p")
    _open_exit(g, "north", 8, 2, "p")
    _open_exit(g, "south", 8, 2, "p")
    rooms["out_02_crossroads"] = {
        "id": "out_02_crossroads",
        "region": "outskirts",
        "name": "The Crossroads",
        "ost_muffled": "03_outskirts_gloomy",
        "ost_restored": "24_the_beginning_walk",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (0, 13 * TILE_SIZE, 10, 2 * TILE_SIZE), "target": "out_01c_ash_road", "tx": 43 * TILE_SIZE, "ty": 10 * TILE_SIZE + 12},
            {"rect": (39 * TILE_SIZE - 6, 13 * TILE_SIZE, 12, 2 * TILE_SIZE), "target": "vil_01_gate", "tx": 2 * TILE_SIZE, "ty": 9 * TILE_SIZE + 12},
            {"rect": (19 * TILE_SIZE, 27 * TILE_SIZE - 6, 2 * TILE_SIZE, 12), "target": "out_03_overlook", "tx": 16 * TILE_SIZE, "ty": 2 * TILE_SIZE},
            {"rect": (31 * TILE_SIZE, 27 * TILE_SIZE - 6, 2 * TILE_SIZE, 12), "target": "min_01_mouth", "tx": 14 * TILE_SIZE, "ty": 2 * TILE_SIZE,
             "req_region": "village", "locked_msg": "Blocked by static.\nASHBROOK  -->"},
            {"rect": (8 * TILE_SIZE, 0, 2 * TILE_SIZE, 10), "target": "mnt_01_foothill", "tx": 14 * TILE_SIZE, "ty": 15 * TILE_SIZE,
             "req_region": "mines", "locked_msg": "Blocked by static.\nDEEPVEIN  v"},
            {"rect": (8 * TILE_SIZE, 27 * TILE_SIZE - 6, 2 * TILE_SIZE, 12), "target": "des_01_arch", "tx": 14 * TILE_SIZE, "ty": 2 * TILE_SIZE,
             "req_region": "mountains", "locked_msg": "Blocked by static.\nFROSTSPIRE  ^"},
            {"rect": (19 * TILE_SIZE, 0, 2 * TILE_SIZE, 10), "target": "out_04_beginning_road", "tx": 13 * TILE_SIZE, "ty": 41 * TILE_SIZE,
             "req_all": True, "locked_msg": "Sealed. Four sites remain."},
        ],
        "save_lanterns": [_px(20, 13)],
        "lamppost_men": [
            {
                "id": "lp_crossroads",
                "pos": _px(16, 16),
                "muffled_lines": [
                    {"speaker": "Scourer", "portrait": "lamppost", "portrait_state": "muffled", "voice": "voice_hollow", "text": "..."},
                ],
                "restored_lines": [
                    {"speaker": "Traveler", "portrait": "villager", "portrait_state": "restored", "voice": "voice_warm",
                     "text": "The north gate cracked open on its own. Everyone went up the bridge to look for you."},
                ],
            }
        ],
        "fallen_husks": [
            {"pos": _px(23, 19), "text": None},
        ],
        "npcs": [
            {
                "id": "npc_crossroads_watcher",
                "sprite": "villager_slumped",
                "portrait": "villager_slumped",
                "pos": _px(16, 12),
                "muffled_lines": [
                    {"speaker": "Scourer", "portrait": "villager_slumped", "portrait_state": "muffled", "voice": "voice_hollow", "text": "..."},
                ],
                "restored_lines": [
                    {"speaker": "Traveler", "portrait": "villager_slumped", "portrait_state": "restored", "voice": "voice_warm",
                     "text": "My ribs stopped aching five minutes ago and I laughed so hard I nearly threw up."},
                    {"speaker": "Traveler", "portrait": "villager_slumped", "portrait_state": "restored", "voice": "voice_warm",
                     "text": "...Wait. Why don't you have any color on your face?"},
                ],
            },
            {
                "id": "npc_patch",
                "character_key": "patch",
                "sprite": "patch",
                "portrait": "patch",
                "pos": _px(23, 15),
                "ost_muffled": "36_cutscene_heya",
                "ost_restored": "36_cutscene_heya",
                "muffled_lines": [
                    {"speaker": "Patch", "portrait": "patch", "portrait_state": "muffled", "voice": "voice_child",
                     "text": "heya."},
                    {"speaker": "Patch", "portrait": "patch", "portrait_state": "muffled", "voice": "voice_child",
                     "text": "whoa, don't look so freaked out. yeah, i can still talk. everybody else forgot how to move their jaws, it's honestly embarrassing."},
                    {"speaker": "Patch", "portrait": "patch", "portrait_state": "muffled", "voice": "voice_child",
                     "text": "you're the blue one, right? walking around fixing people's heads? good luck. try not to leave pieces of yourself on the floor."},
                ],
                "muffled_lines_if_any_killed": [
                    {"speaker": "Patch", "portrait": "patch", "portrait_state": "muffled", "voice": "voice_child",
                     "text": "heya."},
                    {"speaker": "Patch", "portrait": "patch", "portrait_state": "muffled", "voice": "voice_child",
                     "text": "...hey, why are your shoes red? never mind. don't tell me. i like surprises."},
                ],
                "restored_lines": [
                    {"speaker": "Patch", "portrait": "patch", "portrait_state": "restored", "voice": "voice_child",
                     "text": "heya again. look at you—drained out like a wet photocopy."},
                    {"speaker": "Patch", "portrait": "patch", "portrait_state": "restored", "voice": "voice_child",
                     "text": "everybody's throwing a party up north and you look like you forgot your own birthday. classic."},
                ],
            },
        ],
        "enemies": [],
        "interactables": [
            {"kind": "sign", "pos": _px(23, 12), "text_muffled": ["ASHBROOK  -->\nDEEPVEIN  v (SE)\nFROSTSPIRE  ^ (NW)\nGLASSDUNE  v (SW)"], "text_restored": ["THE BEGINNING  ^"]},
            {"kind": "sign", "pos": _px(17, 3), "text_muffled": ["NORTH GATE  ^"], "text_restored": ["THE BEGINNING  ^"]},
        ],
        "chests": [],
        "memories": [],
    }

    # 5. Quiet Overlook (34x20 cliff balcony over dark water + hidden east path!)
    g = _make_grid(34, 20, "V", "V")
    _rect(g, 3, 2, 30, 12, ".")
    _rect(g, 2, 13, 31, 18, "~")
    _line_h(g, 12, 3, 30, "r", 1)
    _line_v(g, 15, 0, 11, "p", 2)
    _rect(g, 11, 8, 20, 11, "p")
    _rect(g, 3, 2, 7, 10, "T")
    _rect(g, 25, 2, 30, 10, "T")
    _rect(g, 25, 5, 33, 5, ",")  # Subtle hidden trail through dead east trees!
    _open_exit(g, "north", 15, 2, "p")
    rooms["out_03_overlook"] = {
        "id": "out_03_overlook",
        "region": "outskirts",
        "name": "Quiet Overlook",
        "ost_muffled": "03_outskirts_gloomy",
        "ost_restored": "24_the_beginning_walk",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (15 * TILE_SIZE, 0, 2 * TILE_SIZE, 10), "target": "out_02_crossroads", "tx": 20 * TILE_SIZE, "ty": 25 * TILE_SIZE},
            {"rect": (33 * TILE_SIZE - 6, 5 * TILE_SIZE, 12, TILE_SIZE), "target": "out_05_secret_shrine", "tx": 2 * TILE_SIZE, "ty": 8 * TILE_SIZE},
        ],
        "save_lanterns": [],
        "fallen_husks": [{"pos": _px(10, 10), "text": None}],
        "npcs": [],
        "enemies": [],
        "interactables": [],
        "chests": [],
        "memories": [{"id": "mem_00_postcard", "pos": _px(19, 9)}],
    }

    # 6. Secret Shrine — Forgotten Alcove
    g = _make_grid(28, 18, "V", "V")
    _rect(g, 4, 3, 23, 14, "f")
    _rect(g, 9, 4, 18, 13, "G")
    _line_h(g, 8, 0, 9, "p", 2)
    _sprinkle(g, [(9, 4), (18, 4), (9, 13), (18, 13)], "P")
    _open_exit(g, "west", 8, 2, "p")
    rooms["out_05_secret_shrine"] = {
        "id": "out_05_secret_shrine",
        "region": "outskirts",
        "name": "Forgotten Alcove",
        "ost_muffled": "23_secret_shrine",
        "ost_restored": "23_secret_shrine",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (0, 8 * TILE_SIZE, 10, 2 * TILE_SIZE), "target": "out_03_overlook", "tx": 31 * TILE_SIZE, "ty": 5 * TILE_SIZE + 12},
        ],
        "save_lanterns": [],
        "npcs": [],
        "enemies": [],
        "secret_relic_pos": _px(14, 8),
        "interactables": [
            {"kind": "sign", "pos": _px(14, 11), "text_muffled": ["'Nothing stays bright for free.'"], "text_restored": ["'Nothing stays bright for free.'"]},
        ],
        "chests": [
            {"id": "chest_secret_petal", "pos": _px(20, 8), "item": "memory_petal", "msg": "Took Blood-Stained Petal."},
        ],
        "memories": [],
    }

    # 7. THE BEGINNING — Monumental 26x44 Undertale 'New Home' Walk!
    g = _make_grid(26, 44, "V", "V")
    _rect(g, 3, 1, 22, 42, ".")
    _rect(g, 3, 1, 8, 42, "T")
    _rect(g, 17, 1, 22, 42, "T")
    _rect(g, 11, 0, 14, 43, "G")
    for py in range(4, 41, 6):
        g[py][10] = "P"
        g[py][15] = "P"
    _open_exit(g, "south", 12, 2, "G")
    _open_exit(g, "north", 12, 2, "G")
    rooms["out_04_beginning_road"] = {
        "id": "out_04_beginning_road",
        "region": "outskirts",
        "name": "Bridge of Returning Color",
        "ost_muffled": "24_the_beginning_walk",
        "ost_restored": "24_the_beginning_walk",
        "slow_walk": 0.70,
        "grid": _to_strings(g),
        "portals": [
            {"rect": (11 * TILE_SIZE, 43 * TILE_SIZE - 6, 4 * TILE_SIZE, 12), "target": "out_02_crossroads", "tx": 20 * TILE_SIZE, "ty": 2 * TILE_SIZE},
            {"rect": (11 * TILE_SIZE, 0, 4 * TILE_SIZE, 10), "target": "out_06_static_sanctum", "tx": 11 * TILE_SIZE, "ty": 31 * TILE_SIZE},
        ],
        "save_lanterns": [_px(13, 39)],
        "npcs": [
            {
                "id": "fin_mara", "character_key": "mara", "sprite": "mara", "portrait": "mara", "pos": _px(10, 33),
                "muffled_lines": [],
                "restored_lines": [
                    {"speaker": "Mara", "portrait": "mara", "portrait_state": "restored", "voice": "voice_warm",
                     "text": "I brought you a warm loaf wrapped in linen. It's already gone cold because we waited so long."},
                    {"speaker": "Mara", "portrait": "mara", "portrait_state": "restored", "voice": "voice_warm",
                     "text": "...Look at your hands. Why aren't you blinking? Please don't walk past the last gate."},
                ],
            },
            {
                "id": "fin_pip", "character_key": "pip", "sprite": "pip", "portrait": "pip", "pos": _px(15, 29),
                "muffled_lines": [],
                "restored_lines": [
                    {"speaker": "Pip", "portrait": "pip", "portrait_state": "restored", "voice": "voice_child",
                     "text": "Your coat used to be the exact color of night sky. Now I can barely see you against the stone."},
                ],
                "restored_lines_if_killed": {
                    "mara": [
                        {"speaker": "Pip", "portrait": "pip", "portrait_state": "restored", "voice": "voice_child",
                         "text": "Mama never came out of Ashbrook. Everybody else woke up. Why didn't she?"},
                    ],
                },
            },
            {
                "id": "fin_bram", "character_key": "bram", "sprite": "bram", "portrait": "bram", "pos": _px(10, 23),
                "muffled_lines": [],
                "restored_lines": [
                    {"speaker": "Bram", "portrait": "bram", "portrait_state": "restored", "voice": "voice_warm",
                     "text": "We heard the static stop down in Deepvein and everybody just sat on the tracks crying like idiots."},
                    {"speaker": "Bram", "portrait": "bram", "portrait_state": "restored", "voice": "voice_warm",
                     "text": "...You look empty, kid. Like a coat walking around with nobody inside it."},
                ],
            },
            {
                "id": "fin_soren", "character_key": "soren", "sprite": "soren", "portrait": "soren", "pos": _px(15, 15),
                "muffled_lines": [],
                "restored_lines": [
                    {"speaker": "Soren", "portrait": "soren", "portrait_state": "restored", "voice": "voice_warm",
                     "text": "I cried for three hours on the ridge. Hurting feels insane after being numb that long."},
                    {"speaker": "Soren", "portrait": "soren", "portrait_state": "restored", "voice": "voice_warm",
                     "text": "...Stop walking. You're going to disappear if you step through there."},
                ],
            },
            {
                "id": "fin_nadia", "character_key": "nadia", "sprite": "nadia", "portrait": "nadia", "pos": _px(10, 8),
                "muffled_lines": [],
                "restored_lines": [
                    {"speaker": "Nadia", "portrait": "nadia", "portrait_state": "restored", "voice": "voice_warm",
                     "text": "I remembered the rest of the verse when the stars came back."},
                    {"speaker": "Nadia", "portrait": "nadia", "portrait_state": "restored", "voice": "voice_warm",
                     "text": "{shake}Don't go in there. You already gave everything. There's nothing left of you to keep you breathing.{/}"},
                ],
            },
        ],
        "enemies": [],
        "interactables": [],
        "chests": [
            {"id": "chest_beginning_petal", "pos": _px(15, 37), "item": "memory_petal", "msg": "Took Blood-Stained Petal."},
        ],
        "memories": [],
    }

    # 8. Heart of the Static (22x34 long pitch-black void causeway to THE STATIC!)
    g = _make_grid(22, 34, "V", "V")
    _rect(g, 9, 8, 12, 33, "p")
    _line_v(g, 8, 9, 33, "r", 1)
    _line_v(g, 13, 9, 33, "r", 1)
    _rect(g, 6, 2, 15, 9, "f")
    _open_exit(g, "south", 10, 2, "p")
    rooms["out_06_static_sanctum"] = {
        "id": "out_06_static_sanctum",
        "region": "outskirts",
        "force_muffled": True,
        "pitch_black": True,
        "name": "THE BEGINNING — CORE",
        "ost_muffled": "25_static_threshold",
        "ost_restored": "25_static_threshold",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (9 * TILE_SIZE, 33 * TILE_SIZE - 6, 4 * TILE_SIZE, 12), "target": "out_04_beginning_road", "tx": 13 * TILE_SIZE, "ty": 2 * TILE_SIZE},
        ],
        "save_lanterns": [_px(10, 26)],
        "npcs": [],
        "enemies": [],
        "boss_trigger": {"boss_id": "final", "pos": _px(11, 5)},
        "interactables": [],
        "chests": [],
        "memories": [],
    }

    # ==================================================================
    # REGION 1: ASHBROOK VILLAGE (10 rooms — long lanes, quiet alleys, fewer enemies!)
    # ==================================================================
    # V1: Ashbrook Gate
    g = _make_grid(32, 19, "V", "V")
    _rect(g, 1, 2, 30, 16, ".")
    _rect(g, 4, 3, 10, 5, "H")
    _rect(g, 20, 3, 26, 5, "H")
    _rect(g, 2, 13, 10, 15, "T")
    _rect(g, 22, 13, 29, 15, "T")
    _line_h(g, 9, 0, 31, "p", 2)
    _sprinkle(g, [(12, 8), (18, 8)], "L")
    _open_exit(g, "west", 9, 2, "p")
    _open_exit(g, "east", 9, 2, "p")
    rooms["vil_01_gate"] = {
        "id": "vil_01_gate",
        "region": "village",
        "name": "Ashbrook Gate",
        "ost_muffled": "04_village_gloomy",
        "ost_restored": "08_village_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (0, 9 * TILE_SIZE, 10, 2 * TILE_SIZE), "target": "out_02_crossroads", "tx": 37 * TILE_SIZE, "ty": 13 * TILE_SIZE + 12},
            {"rect": (31 * TILE_SIZE - 6, 9 * TILE_SIZE, 12, 2 * TILE_SIZE), "target": "vil_01b_long_lane", "tx": 2 * TILE_SIZE, "ty": 8 * TILE_SIZE + 12},
        ],
        "save_lanterns": [_px(15, 8)],
        "fallen_husks": [{"pos": _px(19, 12), "text": None}],
        "npcs": [
            {
                "id": "vil_mara", "character_key": "mara", "sprite": "mara", "portrait": "mara", "pos": _px(7, 7),
                "muffled_lines": [
                    {"speaker": "Mara", "portrait": "mara", "portrait_state": "muffled", "voice": "voice_hollow", "text": "the oven's off."},
                ],
                "restored_lines": [
                    {"speaker": "Mara", "portrait": "mara", "portrait_state": "restored", "voice": "voice_warm",
                     "text": "I burned two whole trays because I couldn't stop crying over the dough. Listen to the birds. Why are they so loud?"},
                    {"speaker": "Mara", "portrait": "mara", "portrait_state": "restored", "voice": "voice_warm",
                     "text": "...Wait. Didn't your sleeves look darker blue before? You look freezing."},
                ],
            },
            {
                "id": "vil_ellis", "character_key": "ellis", "sprite": "ellis", "portrait": "ellis", "pos": _px(23, 7),
                "ost_restored": "21_memory_echo",
                "muffled_lines": [
                    {"speaker": "Ellis", "portrait": "ellis", "portrait_state": "muffled", "voice": "voice_hollow", "text": "stopped."},
                ],
                "restored_lines": [
                    {"speaker": "Ellis", "portrait": "ellis", "portrait_state": "restored", "voice": "voice_warm",
                     "text": "My hands stopped shaking forty minutes ago and I immediately dropped my best watch on the floor. Never felt better."},
                    {"speaker": "Ellis", "portrait": "ellis", "portrait_state": "restored", "voice": "voice_warm",
                     "text": "Used to wind the belfry every Sunday with my brother before all this. Funny what comes rushing back all at once."},
                ],
            },
        ],
        "enemies": [],
        "interactables": [
            {"kind": "sign", "pos": _px(11, 11), "text_muffled": ["ASHBROOK"], "text_restored": ["ASHBROOK"]},
        ],
        "chests": [],
        "memories": [],
    }

    # V1B: Long Ashbrook Lane (NEW — 48-tile winding solemn Undertale street!)
    g = _make_grid(48, 17, "V", "V")
    _rect(g, 1, 2, 46, 14, ".")
    _rect(g, 5, 2, 11, 4, "H")
    _rect(g, 20, 2, 25, 4, "H")
    _rect(g, 33, 11, 40, 13, "H")
    _rect(g, 13, 12, 22, 14, "T")
    _line_h(g, 8, 0, 18, "p", 2)
    _line_v(g, 17, 6, 9, "p", 2)
    _line_h(g, 6, 17, 32, "p", 2)
    _line_v(g, 31, 6, 9, "p", 2)
    _line_h(g, 8, 31, 47, "p", 2)
    _sprinkle(g, [(14, 7), (27, 5), (38, 7)], "L")
    _open_exit(g, "west", 8, 2, "p")
    _open_exit(g, "east", 8, 2, "p")
    rooms["vil_01b_long_lane"] = {
        "id": "vil_01b_long_lane",
        "region": "village",
        "name": "West Cobble Lane",
        "ost_muffled": "04_village_gloomy",
        "ost_restored": "08_village_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (0, 8 * TILE_SIZE, 10, 2 * TILE_SIZE), "target": "vil_01_gate", "tx": 29 * TILE_SIZE, "ty": 9 * TILE_SIZE + 12},
            {"rect": (47 * TILE_SIZE - 6, 8 * TILE_SIZE, 12, 2 * TILE_SIZE), "target": "vil_02_square", "tx": 2 * TILE_SIZE, "ty": 11 * TILE_SIZE + 12},
        ],
        "save_lanterns": [],
        "lamppost_men": [
            {
                "id": "lp_vil_lane",
                "pos": _px(25, 9),
                "muffled_lines": [{"speaker": "Scourer", "portrait": "lamppost", "portrait_state": "muffled", "voice": "voice_hollow", "text": "..."}],
                "restored_lines": [{"speaker": "Villager", "portrait": "villager", "portrait_state": "restored", "voice": "voice_warm", "text": "I can smell rain on the cobbles again. Thought I'd lost my nose forever."}],
            }
        ],
        "fallen_husks": [{"pos": _px(36, 5), "text": None}],
        "npcs": [
            {
                "id": "npc_vil_carrier", "sprite": "carrier", "portrait": "carrier", "pos": _px(12, 10),
                "muffled_lines": [{"speaker": "Scourer", "portrait": "carrier", "portrait_state": "muffled", "voice": "voice_hollow", "text": "..."}],
                "restored_lines": [{"speaker": "Peddler", "portrait": "carrier", "portrait_state": "restored", "voice": "voice_warm", "text": "I've been hauling an empty basket for weeks. Felt heavy the whole time."}],
            }
        ],
        "enemies": [],
        "interactables": [],
        "chests": [],
        "memories": [],
    }

    # V2: Ashbrook Square (36x24 asymmetrical town square!)
    g = _make_grid(36, 24, "V", "V")
    _rect(g, 1, 2, 34, 21, ".")
    _rect(g, 3, 3, 10, 5, "H")
    _rect(g, 24, 3, 32, 5, "H")
    _rect(g, 3, 17, 9, 19, "H")
    _rect(g, 25, 16, 32, 18, "H")
    _rect(g, 13, 8, 22, 15, "p")
    _line_h(g, 11, 0, 35, "p", 2)
    _line_v(g, 17, 0, 23, "p", 2)
    _rect(g, 17, 11, 18, 12, "~")
    _sprinkle(g, [(13, 8), (22, 8), (13, 15), (22, 15)], "L")
    _open_exit(g, "west", 11, 2, "p")
    _open_exit(g, "east", 11, 2, "p")
    _open_exit(g, "north", 17, 2, "p")
    _open_exit(g, "south", 17, 2, "p")
    rooms["vil_02_square"] = {
        "id": "vil_02_square",
        "region": "village",
        "name": "Ashbrook Square",
        "ost_muffled": "04_village_gloomy",
        "ost_restored": "08_village_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (0, 11 * TILE_SIZE, 10, 2 * TILE_SIZE), "target": "vil_01b_long_lane", "tx": 45 * TILE_SIZE, "ty": 8 * TILE_SIZE + 12},
            {"rect": (35 * TILE_SIZE - 6, 11 * TILE_SIZE, 12, 2 * TILE_SIZE), "target": "vil_03_orchard", "tx": 2 * TILE_SIZE, "ty": 10 * TILE_SIZE + 12},
            {"rect": (17 * TILE_SIZE, 23 * TILE_SIZE - 6, 2 * TILE_SIZE, 12), "target": "vil_02b_alley", "tx": 17 * TILE_SIZE, "ty": 2 * TILE_SIZE},
            {"rect": (17 * TILE_SIZE, 0, 2 * TILE_SIZE, 10), "target": "vil_04_chapel", "tx": 14 * TILE_SIZE, "ty": 21 * TILE_SIZE,
             "req_flag": "puzzle_vil_chimes", "locked_msg": "Locked.\nORCHARD  -->"},
        ],
        "save_lanterns": [],
        "fallen_husks": [{"pos": _px(23, 14), "text": None}],
        "npcs": [
            {
                "id": "vil_pip", "character_key": "pip", "sprite": "pip", "portrait": "pip", "pos": _px(15, 10),
                "ost_restored": "37_cutscene_swing",
                "muffled_lines": [
                    {"speaker": "Pip", "portrait": "pip", "portrait_state": "muffled", "voice": "voice_hollow", "text": "..."},
                ],
                "restored_lines": [
                    {"speaker": "Pip", "portrait": "pip", "portrait_state": "restored", "voice": "voice_child",
                     "text": "I forgot what soup tasted like! I ate three bowls and got sick and Mama laughed anyway!"},
                    {"speaker": "Pip", "portrait": "pip", "portrait_state": "restored", "voice": "voice_child",
                     "text": "Look! Look! The grass is green again! Wanna race to the bakery? Wait—why are you walking so slow?"},
                ],
                "restored_lines_if_killed": {
                    "mara": [
                        {"speaker": "Pip", "portrait": "pip", "portrait_state": "restored", "voice": "voice_child",
                         "text": "Nobody unlocked the bakery. The oven's still cold. Where did she go?"},
                    ],
                },
            },
            {
                "id": "vil_milo", "character_key": "milo", "sprite": "milo", "portrait": "milo", "pos": _px(14, 14),
                "ost_restored": "35_cutscene_sarcasm",
                "muffled_lines": [
                    {"speaker": "Milo", "portrait": "milo", "portrait_state": "muffled", "voice": "voice_hollow", "text": "..."},
                ],
                "restored_lines": [
                    {"speaker": "Milo", "portrait": "milo", "portrait_state": "restored", "voice": "voice_loom",
                     "text": "oh, fantastic. the apocalypse is over and my landlord's already awake."},
                    {"speaker": "Milo", "portrait": "milo", "portrait_state": "restored", "voice": "voice_loom",
                     "text": "no, seriously, huge fan of your work. nothing says 'heroic savior' like staring at a puddle with zero expression on your face."},
                    {"speaker": "Milo", "portrait": "milo", "portrait_state": "restored", "voice": "voice_loom",
                     "text": "that was sarcasm, by the way. you looked like you needed it labeled. ...hey, you alright? your sleeves look kinda grey."},
                ],
            },
        ],
        "enemies": [
            {"kind": "lamppost_stalker", "pos": _px(26, 11)},  # Just 1 Signal Spire!
        ],
        "interactables": [
            {"kind": "sign", "pos": _px(21, 9), "text_muffled": ["CHAPEL  ^\nORCHARD  -->\nALLEY  v"], "text_restored": ["CHAPEL  ^\nORCHARD  -->\nALLEY  v"]},
        ],
        "chests": [
            {"id": "chest_vil_roll", "pos": _px(12, 18), "item": "sweetroll", "msg": "Took Stale Hearthbread."},
        ],
        "memories": [{"id": "mem_01_kite", "pos": _px(20, 13)}],
    }

    # V2B: Backstreet Alley (36x18 winding narrow brick maze!)
    g = _make_grid(36, 18, "V", "V")
    _rect(g, 2, 2, 33, 15, ".")
    _rect(g, 3, 2, 14, 5, "H")
    _rect(g, 21, 2, 32, 5, "H")
    _rect(g, 3, 11, 12, 14, "H")
    _rect(g, 22, 11, 32, 14, "H")
    _line_v(g, 16, 0, 14, "p", 2)
    _line_h(g, 8, 4, 31, "p", 2)
    _open_exit(g, "north", 16, 2, "p")
    rooms["vil_02b_alley"] = {
        "id": "vil_02b_alley",
        "region": "village",
        "name": "Backstreet Alley",
        "ost_muffled": "04_village_gloomy",
        "ost_restored": "08_village_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (16 * TILE_SIZE, 0, 2 * TILE_SIZE, 10), "target": "vil_02_square", "tx": 18 * TILE_SIZE, "ty": 21 * TILE_SIZE},
        ],
        "save_lanterns": [],
        "lamppost_men": [
            {
                "id": "lp_vil_alley",
                "pos": _px(6, 7),
                "muffled_lines": [{"speaker": "Scourer", "portrait": "lamppost", "portrait_state": "muffled", "voice": "voice_hollow", "text": "..."}],
                "restored_lines": [{"speaker": "Villager", "portrait": "villager", "portrait_state": "restored", "voice": "voice_warm", "text": "Don't look in the corner. We haven't cleaned the bricks yet."}],
            }
        ],
        "fallen_husks": [
            {"pos": _px(26, 9), "text": None},
            {"pos": _px(13, 14), "text": None},
        ],
        "npcs": [],
        "enemies": [
            {"kind": "echo_hound", "pos": _px(24, 8)},  # 1 Sawtooth Static!
        ],
        "interactables": [],
        "chests": [
            {"id": "chest_vil_alley_cider", "pos": _px(30, 8), "item": "warm_cider", "msg": "Took Bitter Cider."},
        ],
        "memories": [{"id": "mem_09_pantry", "pos": _px(17, 14)}],
    }

    # V3: Dead Orchard (38x22 winding orchard groves + 3-Chime Order Puzzle)
    g = _make_grid(38, 22, "V", "V")
    _rect(g, 1, 2, 36, 19, ".")
    _rect(g, 4, 3, 8, 7, "T")
    _rect(g, 13, 3, 17, 6, "T")
    _rect(g, 25, 3, 31, 7, "T")
    _rect(g, 4, 14, 10, 18, "T")
    _rect(g, 26, 14, 33, 18, "T")
    _line_h(g, 10, 0, 35, "p", 2)
    _line_v(g, 19, 3, 21, "p", 2)
    _open_exit(g, "west", 10, 2, "p")
    _open_exit(g, "south", 19, 2, "p")
    rooms["vil_03_orchard"] = {
        "id": "vil_03_orchard",
        "region": "village",
        "name": "Dead Orchard",
        "ost_muffled": "04_village_gloomy",
        "ost_restored": "08_village_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (0, 10 * TILE_SIZE, 10, 2 * TILE_SIZE), "target": "vil_02_square", "tx": 33 * TILE_SIZE, "ty": 11 * TILE_SIZE + 12},
            {"rect": (19 * TILE_SIZE, 21 * TILE_SIZE - 6, 2 * TILE_SIZE, 12), "target": "vil_03b_mill", "tx": 14 * TILE_SIZE, "ty": 2 * TILE_SIZE},
        ],
        "save_lanterns": [],
        "fallen_husks": [{"pos": _px(23, 14), "text": None}],
        "npcs": [],
        "enemies": [
            {"kind": "hollow_scourer", "pos": _px(15, 11)},
            {"kind": "lamppost_stalker", "pos": _px(30, 10)},
        ],
        "puzzle": {
            "flag": "puzzle_vil_chimes",
            "mode": "order",
            "order": ["chime_west", "chime_east", "chime_north"],
            "solve_msg": "Click. The Chapel gate unlocked.",
            "switches": [
                {"id": "chime_west", "label": "West Chime", "pos": _px(10, 9)},
                {"id": "chime_east", "label": "East Chime", "pos": _px(34, 11)},
                {"id": "chime_north", "label": "North Chime", "pos": _px(20, 3)},
            ],
        },
        "interactables": [
            {"kind": "sign", "pos": _px(4, 9), "text_muffled": ["DAWN (W) - NOON (E) - DUSK (N)\nMILLHOUSE  v"], "text_restored": ["MILLHOUSE  v"]},
        ],
        "chests": [
            {"id": "chest_vil_cider", "pos": _px(34, 17), "item": "warm_cider", "msg": "Took Bitter Cider."},
        ],
        "memories": [],
    }

    # V3B: Cold Millhouse (Quiet interior with 1 dangerous Noise Cluster!)
    g = _make_grid(28, 18, "V", "V")
    _rect(g, 3, 2, 24, 15, "f")
    _rect(g, 5, 5, 8, 9, "#")
    _rect(g, 19, 5, 22, 9, "#")
    _line_v(g, 13, 0, 14, "p", 2)
    _open_exit(g, "north", 13, 2, "p")
    rooms["vil_03b_mill"] = {
        "id": "vil_03b_mill",
        "region": "village",
        "name": "Cold Millhouse",
        "ost_muffled": "05_village_dungeon",
        "ost_restored": "08_village_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (13 * TILE_SIZE, 0, 2 * TILE_SIZE, 10), "target": "vil_03_orchard", "tx": 20 * TILE_SIZE, "ty": 19 * TILE_SIZE},
        ],
        "save_lanterns": [],
        "fallen_husks": [{"pos": _px(10, 13), "text": None}],
        "npcs": [],
        "enemies": [
            {"kind": "lantern_carrier", "pos": _px(14, 9)},
        ],
        "interactables": [],
        "chests": [
            {"id": "chest_mill_roll", "pos": _px(14, 14), "item": "warm_cider", "msg": "Took Bitter Cider."},
        ],
        "memories": [],
    }

    # V4: Silent Chapel (28x24 pillared nave w/ Undertale carpet runner + 1 of only 2 ambushes!)
    g = _make_grid(28, 24, "V", "V")
    _rect(g, 3, 2, 24, 21, "f")
    _line_v(g, 13, 0, 23, "C", 2)
    for py in (5, 10, 15, 19):
        g[py][9] = "P"
        g[py][18] = "P"
    _open_exit(g, "south", 13, 2, "C")
    _open_exit(g, "north", 13, 2, "C")
    rooms["vil_04_chapel"] = {
        "id": "vil_04_chapel",
        "region": "village",
        "name": "Silent Chapel",
        "ost_muffled": "05_village_dungeon",
        "ost_restored": "08_village_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (13 * TILE_SIZE, 23 * TILE_SIZE - 6, 2 * TILE_SIZE, 12), "target": "vil_02_square", "tx": 18 * TILE_SIZE, "ty": 2 * TILE_SIZE},
            {"rect": (13 * TILE_SIZE, 0, 2 * TILE_SIZE, 10), "target": "vil_04b_crypt", "tx": 17 * TILE_SIZE, "ty": 17 * TILE_SIZE},
        ],
        "save_lanterns": [_px(14, 4)],
        "fallen_husks": [{"pos": _px(7, 12), "text": None}],
        "npcs": [],
        "enemies": [],
        "ambush": {
            "id": "ambush_vil_chapel",
            "trigger_y": 14 * TILE_SIZE,
            "intro_msg": "The doors lock.",
            "clear_msg": "Quiet again.",
            "enemies": [
                {"kind": "hollow_scourer", "pos": _px(7, 10)},
                {"kind": "lamppost_stalker", "pos": _px(20, 10)},
            ],
        },
        "interactables": [],
        "chests": [],
        "memories": [{"id": "mem_02_supper", "pos": _px(6, 16)}],
    }

    # V4B: Chapel Undercroft (36x20 long winding catacomb!)
    g = _make_grid(36, 20, "V", "V")
    _rect(g, 2, 2, 33, 17, "f")
    _rect(g, 9, 5, 13, 13, "#")
    _rect(g, 22, 5, 26, 13, "#")
    _line_v(g, 17, 0, 19, "p", 2)
    _line_h(g, 9, 3, 32, "p", 2)
    _sprinkle(g, [(16, 7), (19, 7), (16, 13), (19, 13)], "S")
    _open_exit(g, "south", 17, 2, "p")
    _open_exit(g, "north", 17, 2, "p")
    rooms["vil_04b_crypt"] = {
        "id": "vil_04b_crypt",
        "region": "village",
        "name": "Chapel Undercroft",
        "ost_muffled": "05_village_dungeon",
        "ost_restored": "08_village_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (17 * TILE_SIZE, 19 * TILE_SIZE - 6, 2 * TILE_SIZE, 12), "target": "vil_04_chapel", "tx": 14 * TILE_SIZE, "ty": 2 * TILE_SIZE},
            {"rect": (17 * TILE_SIZE, 0, 2 * TILE_SIZE, 10), "target": "vil_05_stairs", "tx": 11 * TILE_SIZE, "ty": 31 * TILE_SIZE},
        ],
        "save_lanterns": [],
        "fallen_husks": [{"pos": _px(5, 6), "text": None}],
        "npcs": [],
        "enemies": [
            {"kind": "static_crawler", "pos": _px(29, 9)},
        ],
        "interactables": [],
        "chests": [
            {"id": "chest_crypt_roll", "pos": _px(30, 15), "item": "warm_cider", "msg": "Took Bitter Cider."},
        ],
        "memories": [{"id": "mem_10_toll", "pos": _px(5, 15)}],
    }

    # V5: Belltower Long Ascent (22x34 towering vertical stairwell bordered by void!)
    g = _make_grid(22, 34, "V", "V")
    _rect(g, 6, 1, 15, 32, "f")
    _line_v(g, 5, 1, 32, "#", 1)
    _line_v(g, 16, 1, 32, "#", 1)
    _line_v(g, 10, 0, 33, "C", 2)
    for py in range(4, 31, 6):
        g[py][7] = "P"
        g[py][14] = "P"
    _sprinkle(g, [(8, 22), (9, 22), (12, 16), (13, 16), (8, 10), (9, 10)], "S")
    _open_exit(g, "south", 10, 2, "C")
    _open_exit(g, "north", 10, 2, "C")
    rooms["vil_05_stairs"] = {
        "id": "vil_05_stairs",
        "region": "village",
        "name": "Belltower Ascent",
        "ost_muffled": "05_village_dungeon",
        "ost_restored": "08_village_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (10 * TILE_SIZE, 33 * TILE_SIZE - 6, 2 * TILE_SIZE, 12), "target": "vil_04b_crypt", "tx": 18 * TILE_SIZE, "ty": 2 * TILE_SIZE},
            {"rect": (10 * TILE_SIZE, 0, 2 * TILE_SIZE, 10), "target": "vil_06_belfry", "tx": 12 * TILE_SIZE, "ty": 15 * TILE_SIZE},
        ],
        "save_lanterns": [_px(8, 28)],
        "npcs": [],
        "enemies": [
            {"kind": "lamppost_stalker", "pos": _px(11, 13)},
        ],
        "interactables": [],
        "chests": [
            {"id": "chest_vil_stairs_cider", "pos": _px(13, 6), "item": "warm_cider", "msg": "Took Bitter Cider."},
        ],
        "memories": [],
    }

    # V6: Belltower Belfry — BOSS 1: THE HOLLOW HEARTH
    g = _make_grid(24, 18, "V", "V")
    _rect(g, 4, 2, 19, 15, "f")
    _line_v(g, 11, 11, 17, "C", 2)
    _sprinkle(g, [(6, 4), (17, 4), (6, 13), (17, 13)], "P")
    _open_exit(g, "south", 11, 2, "C")
    rooms["vil_06_belfry"] = {
        "id": "vil_06_belfry",
        "region": "village",
        "name": "Belltower Belfry",
        "ost_muffled": "05_village_dungeon",
        "ost_restored": "08_village_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (11 * TILE_SIZE, 17 * TILE_SIZE - 6, 2 * TILE_SIZE, 12), "target": "vil_05_stairs", "tx": 11 * TILE_SIZE, "ty": 2 * TILE_SIZE},
        ],
        "save_lanterns": [],
        "npcs": [],
        "enemies": [],
        "boss_trigger": {"boss_id": "village", "pos": _px(12, 6)},
        "interactables": [],
        "chests": [],
        "memories": [],
    }

    # ==================================================================
    # REGION 2: DEEPVEIN MINES (11 rooms — long rail tunnels & catwalks!)
    # ==================================================================
    # M1: Deepvein Mouth
    g = _make_grid(30, 18, "V", "V")
    _rect(g, 2, 2, 27, 15, ".")
    _rect(g, 2, 2, 10, 6, "#")
    _rect(g, 19, 2, 27, 6, "#")
    _line_v(g, 14, 0, 16, "R", 2)
    _line_h(g, 10, 4, 29, "p", 2)
    _sprinkle(g, [(6, 8), (23, 8), (8, 13), (22, 13)], "T")
    _open_exit(g, "north", 14, 2, "p")
    _open_exit(g, "east", 10, 2, "p")
    rooms["min_01_mouth"] = {
        "id": "min_01_mouth",
        "region": "mines",
        "name": "Deepvein Mouth",
        "ost_muffled": "09_mines_gloomy",
        "ost_restored": "12_mines_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (14 * TILE_SIZE, 0, 2 * TILE_SIZE, 10), "target": "out_02_crossroads", "tx": 32 * TILE_SIZE, "ty": 25 * TILE_SIZE},
            {"rect": (29 * TILE_SIZE - 6, 10 * TILE_SIZE, 12, 2 * TILE_SIZE), "target": "min_01b_rail_tunnel", "tx": 2 * TILE_SIZE, "ty": 7 * TILE_SIZE + 12},
        ],
        "save_lanterns": [_px(12, 9)],
        "fallen_husks": [{"pos": _px(20, 13), "text": None}],
        "npcs": [
            {
                "id": "min_bram", "character_key": "bram", "sprite": "bram", "portrait": "bram", "pos": _px(17, 8),
                "muffled_lines": [
                    {"speaker": "Bram", "portrait": "bram", "portrait_state": "muffled", "voice": "voice_hollow", "text": "nobody came back up."},
                ],
                "restored_lines": [
                    {"speaker": "Bram", "portrait": "bram", "portrait_state": "restored", "voice": "voice_warm",
                     "text": "Half my crew started screaming when the light hit the crystals. Thought the roof was coming down. Turned out we just forgot what purple looked like."},
                    {"speaker": "Bram", "portrait": "bram", "portrait_state": "restored", "voice": "voice_warm",
                     "text": "...Hey. You're grey around the edges. Sit down for a second."},
                ],
            },
            {
                "id": "min_otis", "character_key": "otis", "sprite": "otis", "portrait": "otis", "pos": _px(18, 12),
                "ost_restored": "38_cutscene_oh_god",
                "muffled_lines": [
                    {"speaker": "Otis", "portrait": "otis", "portrait_state": "muffled", "voice": "voice_hollow", "text": "..."},
                ],
                "restored_lines": [
                    {"speaker": "Otis", "portrait": "otis", "portrait_state": "restored", "voice": "voice_child",
                     "text": "WAIT—STOP—DO NOT MOVE A MUSCLE!!"},
                    {"speaker": "Otis", "portrait": "otis", "portrait_state": "restored", "voice": "voice_child",
                     "text": "THE CRYSTALS ARE GLOWING, THE TUNNEL IS HUMMING, AND SOMETHING UNSPEAKABLE JUST HAPPENED TO MY LUNCHBOX!!"},
                    {"speaker": "Otis", "portrait": "otis", "portrait_state": "restored", "voice": "voice_child",
                     "text": "...oh. wait. it's just a sandwich. i forgot what bread smelled like for six weeks. god, my heart is pounding."},
                ],
            },
        ],
        "enemies": [],
        "interactables": [
            {"kind": "sign", "pos": _px(11, 12), "text_muffled": ["DEEPVEIN  -->"], "text_restored": ["DEEPVEIN  -->"]},
        ],
        "chests": [],
        "memories": [],
    }

    # M1B: Long Subterranean Rail Tunnel (NEW — 52-tile echoing narrow tunnel!)
    g = _make_grid(52, 15, "V", "V")
    _line_h(g, 5, 0, 51, "#", 1)
    _line_h(g, 6, 0, 51, ".", 4)
    _line_h(g, 7, 0, 51, "R", 2)
    _line_h(g, 10, 0, 51, "#", 1)
    for lx in range(8, 48, 10):
        g[6][lx] = "L"
    _open_exit(g, "west", 7, 2, "R")
    _open_exit(g, "east", 7, 2, "R")
    rooms["min_01b_rail_tunnel"] = {
        "id": "min_01b_rail_tunnel",
        "region": "mines",
        "name": "Main Haulage Tunnel",
        "ost_muffled": "09_mines_gloomy",
        "ost_restored": "12_mines_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (0, 7 * TILE_SIZE, 10, 2 * TILE_SIZE), "target": "min_01_mouth", "tx": 27 * TILE_SIZE, "ty": 10 * TILE_SIZE + 12},
            {"rect": (51 * TILE_SIZE - 6, 7 * TILE_SIZE, 12, 2 * TILE_SIZE), "target": "min_02_shafts", "tx": 2 * TILE_SIZE, "ty": 11 * TILE_SIZE + 12},
        ],
        "save_lanterns": [],
        "fallen_husks": [{"pos": _px(20, 9), "text": None}],
        "npcs": [
            {
                "id": "npc_min_carrier", "sprite": "carrier", "portrait": "carrier", "pos": _px(34, 9),
                "muffled_lines": [{"speaker": "Scourer", "portrait": "carrier", "portrait_state": "muffled", "voice": "voice_hollow", "text": "..."}],
                "restored_lines": [{"speaker": "Miner", "portrait": "carrier", "portrait_state": "restored", "voice": "voice_warm", "text": "I carried ore back and forth until my boots wore through. Never even noticed."}],
            }
        ],
        "enemies": [],  # Pure quiet long walk!
        "interactables": [],
        "chests": [],
        "memories": [],
    }

    # M2: Upper Shafts (36x24)
    g = _make_grid(36, 24, "V", "V")
    _rect(g, 1, 2, 34, 21, ".")
    _rect(g, 6, 3, 12, 8, "#")
    _rect(g, 23, 3, 29, 8, "#")
    _rect(g, 6, 15, 12, 19, "#")
    _rect(g, 23, 15, 29, 19, "#")
    _line_h(g, 11, 0, 35, "R", 2)
    _line_v(g, 17, 0, 23, "p", 2)
    _open_exit(g, "west", 11, 2, "R")
    _open_exit(g, "north", 17, 2, "p")
    _open_exit(g, "south", 17, 2, "p")
    _open_exit(g, "east", 11, 2, "R")
    rooms["min_02_shafts"] = {
        "id": "min_02_shafts",
        "region": "mines",
        "name": "Upper Shafts",
        "ost_muffled": "09_mines_gloomy",
        "ost_restored": "12_mines_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (0, 11 * TILE_SIZE, 10, 2 * TILE_SIZE), "target": "min_01b_rail_tunnel", "tx": 49 * TILE_SIZE, "ty": 7 * TILE_SIZE + 12},
            {"rect": (17 * TILE_SIZE, 0, 2 * TILE_SIZE, 10), "target": "min_03_canary", "tx": 14 * TILE_SIZE, "ty": 15 * TILE_SIZE},
            {"rect": (17 * TILE_SIZE, 23 * TILE_SIZE - 6, 2 * TILE_SIZE, 12), "target": "min_02b_collapse", "tx": 16 * TILE_SIZE, "ty": 2 * TILE_SIZE},
            {"rect": (35 * TILE_SIZE - 6, 11 * TILE_SIZE, 12, 2 * TILE_SIZE), "target": "min_04_chasm", "tx": 2 * TILE_SIZE, "ty": 8 * TILE_SIZE + 12},
        ],
        "save_lanterns": [],
        "npcs": [
            {
                "id": "min_worker1", "sprite": "miner", "portrait": "miner", "pos": _px(15, 16),
                "muffled_lines": [{"speaker": "Scourer", "portrait": "miner", "portrait_state": "muffled", "voice": "voice_hollow", "text": "..."}],
                "restored_lines": [{"speaker": "Miner", "portrait": "miner", "portrait_state": "restored", "voice": "voice_warm", "text": "Bram's already got the kettle on by the mouth. Come grab a cup if you make it back."}],
            }
        ],
        "enemies": [
            {"kind": "static_crawler", "pos": _px(26, 11)},
        ],
        "interactables": [
            {"kind": "sign", "pos": _px(15, 9), "text_muffled": ["CANARY GALLERY  ^\nSHAFT 4  v\nCHASM  -->"], "text_restored": ["CANARY GALLERY  ^\nSHAFT 4  v\nCHASM  -->"]},
        ],
        "chests": [
            {"id": "chest_min_broth1", "pos": _px(3, 18), "item": "glow_broth", "msg": "Took Cave Broth."},
        ],
        "memories": [],
    }

    # M2B: Shaft 4 Cave-In (32x18 quiet grim cave)
    g = _make_grid(32, 18, "V", "V")
    _rect(g, 3, 2, 28, 15, ".")
    _rect(g, 5, 5, 9, 12, "#")
    _rect(g, 22, 5, 26, 12, "#")
    _line_v(g, 15, 0, 14, "R", 2)
    _line_h(g, 9, 10, 21, "p", 2)
    _open_exit(g, "north", 15, 2, "R")
    rooms["min_02b_collapse"] = {
        "id": "min_02b_collapse",
        "region": "mines",
        "name": "Shaft 4 Cave-In",
        "ost_muffled": "10_mines_dungeon",
        "ost_restored": "12_mines_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (15 * TILE_SIZE, 0, 2 * TILE_SIZE, 10), "target": "min_02_shafts", "tx": 18 * TILE_SIZE, "ty": 21 * TILE_SIZE},
        ],
        "save_lanterns": [],
        "fallen_husks": [{"pos": _px(12, 10), "text": None}, {"pos": _px(19, 10), "text": None}],
        "npcs": [],
        "enemies": [
            {"kind": "lantern_carrier", "pos": _px(16, 9)},
        ],
        "interactables": [],
        "chests": [
            {"id": "chest_shaft4_broth", "pos": _px(16, 14), "item": "glow_broth", "msg": "Took Cave Broth."},
        ],
        "memories": [{"id": "mem_11_tally", "pos": _px(11, 14)}],
    }

    # M3: Canary Gallery (Weapon: Deepvein Splitting Pick + Memory Echo #3)
    g = _make_grid(28, 18, "V", "V")
    _rect(g, 4, 2, 23, 15, ".")
    _rect(g, 9, 4, 18, 12, "f")
    _line_v(g, 13, 11, 17, "p", 2)
    _sprinkle(g, [(6, 5), (21, 5), (6, 12), (21, 12)], "T")
    _open_exit(g, "south", 13, 2, "p")
    rooms["min_03_canary"] = {
        "id": "min_03_canary",
        "region": "mines",
        "name": "Canary Gallery",
        "ost_muffled": "09_mines_gloomy",
        "ost_restored": "12_mines_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (13 * TILE_SIZE, 17 * TILE_SIZE - 6, 2 * TILE_SIZE, 12), "target": "min_02_shafts", "tx": 18 * TILE_SIZE, "ty": 2 * TILE_SIZE},
        ],
        "save_lanterns": [],
        "npcs": [],
        "enemies": [],  # Solemn silent side gallery!
        "interactables": [],
        "chests": [
            {"id": "chest_weapon_pickblade", "pos": _px(16, 6), "weapon": "pickblade", "msg": "Equipped Deepvein Splitting Pick."},
        ],
        "memories": [{"id": "mem_03_canary", "pos": _px(11, 7)}],
    }

    # M4: Crystal Chasm (48-tile long wooden catwalk over abyss!)
    g = _make_grid(48, 17, "V", "V")
    _rect(g, 1, 2, 46, 14, "~")
    _rect(g, 1, 6, 8, 11, ".")
    _rect(g, 16, 4, 23, 12, ".")
    _rect(g, 31, 5, 37, 11, ".")
    _rect(g, 42, 6, 46, 11, ".")
    _line_h(g, 8, 8, 16, "b", 2)
    _line_h(g, 8, 23, 31, "b", 2)
    _line_h(g, 8, 37, 42, "b", 2)
    _sprinkle(g, [(19, 6), (20, 10)], "S")
    _open_exit(g, "west", 8, 2, "p")
    _open_exit(g, "east", 8, 2, "p")
    rooms["min_04_chasm"] = {
        "id": "min_04_chasm",
        "region": "mines",
        "name": "Crystal Chasm",
        "ost_muffled": "10_mines_dungeon",
        "ost_restored": "12_mines_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (0, 8 * TILE_SIZE, 10, 2 * TILE_SIZE), "target": "min_02_shafts", "tx": 33 * TILE_SIZE, "ty": 11 * TILE_SIZE + 12},
            {"rect": (47 * TILE_SIZE - 6, 8 * TILE_SIZE, 12, 2 * TILE_SIZE), "target": "min_04b_pump", "tx": 2 * TILE_SIZE, "ty": 9 * TILE_SIZE + 12},
        ],
        "save_lanterns": [],
        "npcs": [],
        "enemies": [
            {"kind": "echo_hound", "pos": _px(20, 8)},
            {"kind": "lantern_carrier", "pos": _px(34, 8)},
        ],
        "interactables": [],
        "chests": [
            {"id": "chest_chasm_broth", "pos": _px(21, 11), "item": "glow_broth", "msg": "Took Cave Broth."},
        ],
        "memories": [],
    }

    # M4B: Flooded Pumpworks (36x20)
    g = _make_grid(36, 20, "V", "V")
    _rect(g, 1, 2, 34, 17, "~")
    _rect(g, 1, 7, 8, 12, "f")
    _rect(g, 13, 4, 22, 15, "f")
    _rect(g, 27, 7, 34, 12, "f")
    _line_h(g, 9, 8, 13, "b", 2)
    _line_h(g, 9, 22, 27, "b", 2)
    _open_exit(g, "west", 9, 2, "p")
    _open_exit(g, "east", 9, 2, "p")
    rooms["min_04b_pump"] = {
        "id": "min_04b_pump",
        "region": "mines",
        "name": "Flooded Pumpworks",
        "ost_muffled": "10_mines_dungeon",
        "ost_restored": "12_mines_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (0, 9 * TILE_SIZE, 10, 2 * TILE_SIZE), "target": "min_04_chasm", "tx": 45 * TILE_SIZE, "ty": 8 * TILE_SIZE + 12},
            {"rect": (35 * TILE_SIZE - 6, 9 * TILE_SIZE, 12, 2 * TILE_SIZE), "target": "min_05_foundry", "tx": 2 * TILE_SIZE, "ty": 10 * TILE_SIZE + 12},
        ],
        "save_lanterns": [_px(5, 8)],
        "fallen_husks": [{"pos": _px(18, 13), "text": None}],
        "npcs": [],
        "enemies": [
            {"kind": "lamppost_stalker", "pos": _px(18, 8)},
        ],
        "interactables": [],
        "chests": [
            {"id": "chest_pump_broth", "pos": _px(17, 5), "item": "glow_broth", "msg": "Took Cave Broth."},
        ],
        "memories": [],
    }

    # M5: Sunken Foundry (34x22, 3-Valve Puzzle)
    g = _make_grid(34, 22, "V", "V")
    _rect(g, 2, 2, 31, 19, "f")
    _rect(g, 7, 5, 11, 8, "#")
    _rect(g, 22, 5, 26, 8, "#")
    _rect(g, 13, 13, 20, 15, "~")
    _line_h(g, 10, 0, 33, "p", 2)
    _open_exit(g, "west", 10, 2, "p")
    _open_exit(g, "east", 10, 2, "p")
    rooms["min_05_foundry"] = {
        "id": "min_05_foundry",
        "region": "mines",
        "name": "Sunken Foundry",
        "ost_muffled": "10_mines_dungeon",
        "ost_restored": "12_mines_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (0, 10 * TILE_SIZE, 10, 2 * TILE_SIZE), "target": "min_04b_pump", "tx": 33 * TILE_SIZE, "ty": 9 * TILE_SIZE + 12},
            {"rect": (33 * TILE_SIZE - 6, 10 * TILE_SIZE, 12, 2 * TILE_SIZE), "target": "min_05b_ore_hall", "tx": 2 * TILE_SIZE, "ty": 8 * TILE_SIZE + 12,
             "req_flag": "puzzle_min_furnaces", "locked_msg": "No pressure. 3 valves left."},
        ],
        "save_lanterns": [],
        "npcs": [],
        "enemies": [
            {"kind": "static_crawler", "pos": _px(16, 8)},
        ],
        "puzzle": {
            "flag": "puzzle_min_furnaces",
            "mode": "all",
            "solve_msg": "Pipes hiss. East gate open.",
            "switches": [
                {"id": "valve_nw", "label": "NW Valve", "pos": _px(4, 4)},
                {"id": "valve_ne", "label": "NE Valve", "pos": _px(29, 4)},
                {"id": "valve_s", "label": "South Valve", "pos": _px(17, 17)},
            ],
        },
        "interactables": [],
        "chests": [],
        "memories": [{"id": "mem_04_beam", "pos": _px(17, 6)}],
    }

    # M5B: Hollowed Ore Hall (36x18 pillared dark hall with 1 Static Warden!)
    g = _make_grid(36, 18, "V", "V")
    _rect(g, 2, 3, 33, 14, "f")
    _line_h(g, 8, 0, 35, "R", 2)
    for px in range(7, 30, 6):
        g[5][px] = "P"
        g[12][px] = "P"
    _open_exit(g, "west", 8, 2, "R")
    _open_exit(g, "east", 8, 2, "R")
    rooms["min_05b_ore_hall"] = {
        "id": "min_05b_ore_hall",
        "region": "mines",
        "name": "Hollowed Ore Hall",
        "ost_muffled": "10_mines_dungeon",
        "ost_restored": "12_mines_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (0, 8 * TILE_SIZE, 10, 2 * TILE_SIZE), "target": "min_05_foundry", "tx": 31 * TILE_SIZE, "ty": 10 * TILE_SIZE + 12},
            {"rect": (35 * TILE_SIZE - 6, 8 * TILE_SIZE, 12, 2 * TILE_SIZE), "target": "min_06_lift", "tx": 2 * TILE_SIZE, "ty": 7 * TILE_SIZE + 12},
        ],
        "save_lanterns": [],
        "npcs": [],
        "enemies": [
            {"kind": "static_sentinel", "pos": _px(20, 8)},  # One solitary terrifying Static Warden!
        ],
        "interactables": [],
        "chests": [],
        "memories": [],
    }

    # M6: Deep Lift Long Tunnel (40w quiet pre-boss walkway!)
    g = _make_grid(40, 15, "V", "V")
    _line_h(g, 5, 0, 39, "#", 1)
    _line_h(g, 6, 0, 39, "f", 4)
    _line_h(g, 7, 0, 39, "R", 2)
    _line_h(g, 10, 0, 39, "#", 1)
    _open_exit(g, "west", 7, 2, "R")
    _open_exit(g, "east", 7, 2, "R")
    rooms["min_06_lift"] = {
        "id": "min_06_lift",
        "region": "mines",
        "name": "Deep Lift Corridor",
        "ost_muffled": "10_mines_dungeon",
        "ost_restored": "12_mines_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (0, 7 * TILE_SIZE, 10, 2 * TILE_SIZE), "target": "min_05b_ore_hall", "tx": 33 * TILE_SIZE, "ty": 8 * TILE_SIZE + 12},
            {"rect": (39 * TILE_SIZE - 6, 7 * TILE_SIZE, 12, 2 * TILE_SIZE), "target": "min_07_vein", "tx": 2 * TILE_SIZE, "ty": 8 * TILE_SIZE + 12},
        ],
        "save_lanterns": [_px(22, 6)],
        "npcs": [],
        "enemies": [],
        "interactables": [],
        "chests": [
            {"id": "chest_lift_broth", "pos": _px(30, 9), "item": "glow_broth", "msg": "Took Cave Broth."},
        ],
        "memories": [],
    }

    # M7: Heart of the Vein — BOSS 2: THE SUNKEN CHORUS
    g = _make_grid(24, 18, "V", "V")
    _rect(g, 4, 2, 19, 15, "f")
    _line_h(g, 8, 0, 8, "R", 2)
    _open_exit(g, "west", 8, 2, "R")
    rooms["min_07_vein"] = {
        "id": "min_07_vein",
        "region": "mines",
        "name": "Heart of the Vein",
        "ost_muffled": "10_mines_dungeon",
        "ost_restored": "12_mines_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (0, 8 * TILE_SIZE, 10, 2 * TILE_SIZE), "target": "min_06_lift", "tx": 37 * TILE_SIZE, "ty": 7 * TILE_SIZE + 12},
        ],
        "save_lanterns": [],
        "npcs": [],
        "enemies": [],
        "boss_trigger": {"boss_id": "mines", "pos": _px(16, 8)},
        "interactables": [],
        "chests": [],
        "memories": [],
    }

    # ==================================================================
    # REGION 3: FROSTSPIRE MOUNTAINS (11 rooms — long cliff ledges & bridges!)
    # ==================================================================
    # MT1: Foothill Shrine
    g = _make_grid(30, 18, "V", "V")
    _rect(g, 2, 2, 27, 15, ".")
    _rect(g, 2, 2, 10, 6, "T")
    _rect(g, 19, 2, 27, 6, "T")
    _line_v(g, 14, 0, 17, "p", 2)
    _open_exit(g, "south", 14, 2, "p")
    _open_exit(g, "north", 14, 2, "p")
    rooms["mnt_01_foothill"] = {
        "id": "mnt_01_foothill",
        "region": "mountains",
        "name": "Foothill Shrine",
        "ost_muffled": "13_mountains_gloomy",
        "ost_restored": "16_mountains_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (14 * TILE_SIZE, 17 * TILE_SIZE - 6, 2 * TILE_SIZE, 12), "target": "out_02_crossroads", "tx": 9 * TILE_SIZE, "ty": 2 * TILE_SIZE},
            {"rect": (14 * TILE_SIZE, 0, 2 * TILE_SIZE, 10), "target": "mnt_01b_snow_trail", "tx": 2 * TILE_SIZE, "ty": 8 * TILE_SIZE + 12},
        ],
        "save_lanterns": [_px(12, 9)],
        "fallen_husks": [{"pos": _px(20, 12), "text": None}],
        "npcs": [
            {
                "id": "mnt_soren", "character_key": "soren", "sprite": "soren", "portrait": "soren", "pos": _px(17, 9),
                "muffled_lines": [
                    {"speaker": "Soren", "portrait": "soren", "portrait_state": "muffled", "voice": "voice_hollow", "text": "too cold."},
                ],
                "restored_lines": [
                    {"speaker": "Soren", "portrait": "soren", "portrait_state": "restored", "voice": "voice_warm",
                     "text": "I climbed halfway up looking for my brother before I remembered we buried him three winters ago. Funny what your head hides."},
                    {"speaker": "Soren", "portrait": "soren", "portrait_state": "restored", "voice": "voice_warm",
                     "text": "...Why aren't you shivering?"},
                ],
            }
        ],
        "enemies": [],
        "interactables": [
            {"kind": "sign", "pos": _px(11, 13), "text_muffled": ["FROSTSPIRE  ^"], "text_restored": ["FROSTSPIRE  ^"]},
        ],
        "chests": [],
        "memories": [],
    }

    # MT1B: High Cliffside Trail (NEW — 48-tile narrow snowy ledge over black drop!)
    g = _make_grid(48, 16, "V", "V")
    _line_h(g, 5, 0, 47, "#", 1)
    _line_h(g, 6, 0, 47, ".", 4)
    _line_h(g, 8, 0, 47, "p", 2)
    _line_h(g, 10, 0, 47, "r", 1)
    _line_h(g, 11, 0, 47, "w", 1)
    _sprinkle(g, [(14, 7), (26, 7), (38, 7)], "c")
    _open_exit(g, "west", 8, 2, "p")
    _open_exit(g, "east", 8, 2, "p")
    rooms["mnt_01b_snow_trail"] = {
        "id": "mnt_01b_snow_trail",
        "region": "mountains",
        "name": "Cliffside Ledge",
        "ost_muffled": "13_mountains_gloomy",
        "ost_restored": "16_mountains_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (0, 8 * TILE_SIZE, 10, 2 * TILE_SIZE), "target": "mnt_01_foothill", "tx": 15 * TILE_SIZE, "ty": 2 * TILE_SIZE},
            {"rect": (47 * TILE_SIZE - 6, 8 * TILE_SIZE, 12, 2 * TILE_SIZE), "target": "mnt_02_switchbacks", "tx": 18 * TILE_SIZE, "ty": 21 * TILE_SIZE},
        ],
        "save_lanterns": [],
        "lamppost_men": [
            {
                "id": "lp_mnt_trail",
                "pos": _px(22, 6),
                "muffled_lines": [{"speaker": "Scourer", "portrait": "lamppost", "portrait_state": "muffled", "voice": "voice_hollow", "text": "..."}],
                "restored_lines": [{"speaker": "Climber", "portrait": "climber", "portrait_state": "restored", "voice": "voice_warm", "text": "You can see the whole valley from this ledge now."}],
            }
        ],
        "fallen_husks": [{"pos": _px(34, 7), "text": None}],
        "npcs": [],
        "enemies": [],
        "interactables": [],
        "chests": [],
        "memories": [],
    }

    # MT2: Windswept Switchbacks (38x24)
    g = _make_grid(38, 24, "V", "V")
    _rect(g, 1, 2, 36, 21, ".")
    _rect(g, 1, 2, 4, 21, "~")
    _rect(g, 33, 2, 36, 21, "~")
    _line_v(g, 18, 0, 23, "p", 2)
    _line_h(g, 11, 0, 37, "b", 2)
    _rect(g, 5, 11, 32, 12, "p")
    _sprinkle(g, [(12, 16), (24, 16), (12, 6), (24, 6), (15, 11), (8, 11), (28, 11)], "c")
    _open_exit(g, "south", 18, 2, "p")
    _open_exit(g, "north", 18, 2, "p")
    _open_exit(g, "west", 11, 2, "b")
    _open_exit(g, "east", 11, 2, "b")
    rooms["mnt_02_switchbacks"] = {
        "id": "mnt_02_switchbacks",
        "region": "mountains",
        "name": "Windswept Switchbacks",
        "ost_muffled": "13_mountains_gloomy",
        "ost_restored": "16_mountains_restored",
        "wind_gusts": True,
        "grid": _to_strings(g),
        "portals": [
            {"rect": (18 * TILE_SIZE, 23 * TILE_SIZE - 6, 2 * TILE_SIZE, 12), "target": "mnt_01b_snow_trail", "tx": 45 * TILE_SIZE, "ty": 8 * TILE_SIZE + 12},
            {"rect": (0, 11 * TILE_SIZE, 10, 2 * TILE_SIZE), "target": "mnt_03_lodge", "tx": 25 * TILE_SIZE, "ty": 8 * TILE_SIZE + 12},
            {"rect": (37 * TILE_SIZE - 6, 11 * TILE_SIZE, 12, 2 * TILE_SIZE), "target": "mnt_02b_crevasse", "tx": 2 * TILE_SIZE, "ty": 7 * TILE_SIZE + 12},
            {"rect": (18 * TILE_SIZE, 0, 2 * TILE_SIZE, 10), "target": "mnt_04_mirror_lake", "tx": 16 * TILE_SIZE, "ty": 19 * TILE_SIZE},
        ],
        "save_lanterns": [],
        "npcs": [],
        "enemies": [
            {"kind": "frost_phantom", "pos": _px(23, 11)},
        ],
        "interactables": [
            {"kind": "sign", "pos": _px(21, 19), "text_muffled": ["LODGE  <--\nCREVASSE  -->\nMIRROR LAKE  ^"], "text_restored": ["LODGE  <--\nCREVASSE  -->\nMIRROR LAKE  ^"]},
        ],
        "chests": [
            {"id": "chest_mnt_cocoa1", "pos": _px(28, 6), "item": "spiced_cocoa", "msg": "Took Black Summit Coffee."},
        ],
        "memories": [],
    }

    # MT2B: Frostbite Crevasse (40w long wind gorge!)
    g = _make_grid(40, 16, "V", "V")
    _rect(g, 1, 2, 38, 13, "~")
    _rect(g, 1, 5, 36, 10, ".")
    _line_h(g, 7, 0, 35, "p", 2)
    _sprinkle(g, [(9, 7), (18, 6), (18, 9), (27, 7)], "c")
    _open_exit(g, "west", 7, 2, "p")
    rooms["mnt_02b_crevasse"] = {
        "id": "mnt_02b_crevasse",
        "region": "mountains",
        "name": "Frostbite Crevasse",
        "ost_muffled": "14_mountains_dungeon",
        "ost_restored": "16_mountains_restored",
        "wind_gusts": True,
        "grid": _to_strings(g),
        "portals": [
            {"rect": (0, 7 * TILE_SIZE, 10, 2 * TILE_SIZE), "target": "mnt_02_switchbacks", "tx": 35 * TILE_SIZE, "ty": 11 * TILE_SIZE + 12},
        ],
        "save_lanterns": [],
        "fallen_husks": [{"pos": _px(21, 9), "text": None}],
        "npcs": [],
        "enemies": [
            {"kind": "wind_wraith", "pos": _px(25, 7)},
        ],
        "interactables": [],
        "chests": [
            {"id": "chest_crevasse_coffee", "pos": _px(34, 6), "item": "spiced_cocoa", "msg": "Took Black Summit Coffee."},
        ],
        "memories": [{"id": "mem_12_gloves", "pos": _px(29, 9)}],
    }

    # MT3: Abandoned Lodge (Weapon: Frostspire Cleaver + Memory Echo #5)
    g = _make_grid(28, 18, "V", "V")
    _rect(g, 3, 2, 24, 15, "f")
    _rect(g, 9, 6, 18, 11, "C")
    _rect(g, 4, 3, 9, 5, "H")
    _rect(g, 18, 3, 23, 5, "H")
    _line_h(g, 8, 18, 27, "p", 2)
    _open_exit(g, "east", 8, 2, "p")
    rooms["mnt_03_lodge"] = {
        "id": "mnt_03_lodge",
        "region": "mountains",
        "name": "Abandoned Lodge",
        "ost_muffled": "13_mountains_gloomy",
        "ost_restored": "16_mountains_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (27 * TILE_SIZE - 6, 8 * TILE_SIZE, 12, 2 * TILE_SIZE), "target": "mnt_02_switchbacks", "tx": 3 * TILE_SIZE, "ty": 11 * TILE_SIZE + 12},
        ],
        "save_lanterns": [],
        "npcs": [
            {
                "id": "mnt_climber1", "sprite": "climber", "portrait": "climber", "pos": _px(13, 7),
                "muffled_lines": [{"speaker": "Scourer", "portrait": "climber", "portrait_state": "muffled", "voice": "voice_hollow", "text": "..."}],
                "restored_lines": [{"speaker": "Climber", "portrait": "climber", "portrait_state": "restored", "voice": "voice_warm", "text": "Got a fire going in the grate. My toes are stinging so bad I could laugh."}],
            }
        ],
        "enemies": [],
        "interactables": [],
        "chests": [
            {"id": "chest_weapon_glaive", "pos": _px(5, 11), "weapon": "frost_glaive", "msg": "Equipped Frostspire Cleaver."},
            {"id": "chest_lodge_cocoa", "pos": _px(21, 13), "item": "spiced_cocoa", "msg": "Took Black Summit Coffee."},
        ],
        "memories": [{"id": "mem_05_letter", "pos": _px(14, 11)}],
    }

    # MT4: Frozen Mirror Lake (32x22)
    g = _make_grid(32, 22, "V", "V")
    _rect(g, 2, 2, 29, 19, "i")
    _rect(g, 14, 17, 17, 19, ".")
    _rect(g, 14, 2, 17, 4, ".")
    _rect(g, 3, 3, 6, 6, ".")
    _rect(g, 25, 3, 28, 6, ".")
    _rect(g, 3, 15, 6, 18, ".")
    _rect(g, 25, 15, 28, 18, ".")
    _rect(g, 14, 9, 17, 12, ".")
    _rect(g, 27, 9, 31, 12, ".")
    _sprinkle(g, [(9, 5), (22, 5), (9, 16), (22, 16)], "c")
    _open_exit(g, "south", 15, 2, "p")
    _open_exit(g, "north", 15, 2, "p")
    _open_exit(g, "east", 10, 2, "p")
    rooms["mnt_04_mirror_lake"] = {
        "id": "mnt_04_mirror_lake",
        "region": "mountains",
        "name": "Frozen Mirror Lake",
        "ost_muffled": "14_mountains_dungeon",
        "ost_restored": "16_mountains_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (15 * TILE_SIZE, 21 * TILE_SIZE - 6, 2 * TILE_SIZE, 12), "target": "mnt_02_switchbacks", "tx": 19 * TILE_SIZE, "ty": 2 * TILE_SIZE},
            {"rect": (31 * TILE_SIZE - 6, 10 * TILE_SIZE, 12, 2 * TILE_SIZE), "target": "mnt_04b_ossuary", "tx": 2 * TILE_SIZE, "ty": 8 * TILE_SIZE + 12},
            {"rect": (15 * TILE_SIZE, 0, 2 * TILE_SIZE, 10), "target": "mnt_05_bell_bridge", "tx": 11 * TILE_SIZE, "ty": 35 * TILE_SIZE,
             "req_flag": "puzzle_mnt_braziers", "locked_msg": "Frozen shut. 4 braziers."},
        ],
        "save_lanterns": [],
        "npcs": [],
        "enemies": [
            {"kind": "frost_phantom", "pos": _px(15, 10)},
        ],
        "puzzle": {
            "flag": "puzzle_mnt_braziers",
            "mode": "all",
            "solve_msg": "Ice cracks north.",
            "switches": [
                {"id": "braz_nw", "label": "NW Brazier", "pos": _px(4, 4)},
                {"id": "braz_ne", "label": "NE Brazier", "pos": _px(27, 4)},
                {"id": "braz_sw", "label": "SW Brazier", "pos": _px(4, 17)},
                {"id": "braz_se", "label": "SE Brazier", "pos": _px(27, 17)},
            ],
        },
        "interactables": [],
        "chests": [],
        "memories": [],
    }

    # MT4B: Icebound Ossuary
    g = _make_grid(30, 18, "V", "V")
    _rect(g, 3, 2, 26, 15, "f")
    for px in (8, 15, 22):
        g[5][px] = "P"
        g[12][px] = "P"
    _line_h(g, 8, 0, 25, "p", 2)
    _open_exit(g, "west", 8, 2, "p")
    rooms["mnt_04b_ossuary"] = {
        "id": "mnt_04b_ossuary",
        "region": "mountains",
        "name": "Icebound Ossuary",
        "ost_muffled": "14_mountains_dungeon",
        "ost_restored": "16_mountains_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (0, 8 * TILE_SIZE, 10, 2 * TILE_SIZE), "target": "mnt_04_mirror_lake", "tx": 29 * TILE_SIZE, "ty": 10 * TILE_SIZE + 12},
        ],
        "save_lanterns": [],
        "fallen_husks": [{"pos": _px(14, 4), "text": None}],
        "npcs": [],
        "enemies": [
            {"kind": "static_sentinel", "pos": _px(17, 8)},
        ],
        "interactables": [],
        "chests": [
            {"id": "chest_ossuary_petal", "pos": _px(24, 8), "item": "memory_petal", "msg": "Took Blood-Stained Petal."},
        ],
        "memories": [],
    }

    # MT5: The Bell Bridge (22x38 hauntingly long narrow suspension bridge over abyss!)
    g = _make_grid(22, 38, "V", "V")
    _rect(g, 9, 0, 12, 37, "b")
    _line_v(g, 8, 0, 37, "r", 1)
    _line_v(g, 13, 0, 37, "r", 1)
    _rect(g, 6, 15, 15, 22, "f")
    _open_exit(g, "south", 10, 2, "b")
    _open_exit(g, "north", 10, 2, "b")
    rooms["mnt_05_bell_bridge"] = {
        "id": "mnt_05_bell_bridge",
        "region": "mountains",
        "name": "The Bell Bridge",
        "ost_muffled": "14_mountains_dungeon",
        "ost_restored": "16_mountains_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (10 * TILE_SIZE, 37 * TILE_SIZE - 6, 2 * TILE_SIZE, 12), "target": "mnt_04_mirror_lake", "tx": 16 * TILE_SIZE, "ty": 2 * TILE_SIZE},
            {"rect": (10 * TILE_SIZE, 0, 2 * TILE_SIZE, 10), "target": "mnt_05b_ridge_walk", "tx": 12 * TILE_SIZE, "ty": 27 * TILE_SIZE},
        ],
        "save_lanterns": [],
        "npcs": [],
        "enemies": [
            {"kind": "wind_wraith", "pos": _px(11, 18)},
        ],
        "interactables": [],
        "chests": [],
        "memories": [{"id": "mem_06_ribbons", "pos": _px(14, 17)}],
    }

    # MT5B: Knife-Edge Ridge (24x30)
    g = _make_grid(24, 30, "V", "V")
    _rect(g, 7, 1, 16, 28, ".")
    _line_v(g, 6, 1, 28, "r", 1)
    _line_v(g, 17, 1, 28, "r", 1)
    _line_v(g, 11, 0, 29, "p", 2)
    _sprinkle(g, [(9, 20), (10, 20), (13, 13), (14, 13), (9, 7), (10, 7)], "S")
    _sprinkle(g, [(14, 20), (9, 13)], "c")
    _open_exit(g, "south", 11, 2, "p")
    _open_exit(g, "north", 11, 2, "p")
    rooms["mnt_05b_ridge_walk"] = {
        "id": "mnt_05b_ridge_walk",
        "region": "mountains",
        "name": "Knife-Edge Ridge",
        "ost_muffled": "14_mountains_dungeon",
        "ost_restored": "16_mountains_restored",
        "wind_gusts": True,
        "grid": _to_strings(g),
        "portals": [
            {"rect": (11 * TILE_SIZE, 29 * TILE_SIZE - 6, 2 * TILE_SIZE, 12), "target": "mnt_05_bell_bridge", "tx": 11 * TILE_SIZE, "ty": 2 * TILE_SIZE},
            {"rect": (11 * TILE_SIZE, 0, 2 * TILE_SIZE, 10), "target": "mnt_06_approach", "tx": 11 * TILE_SIZE, "ty": 25 * TILE_SIZE},
        ],
        "save_lanterns": [],
        "npcs": [],
        "enemies": [],  # Pure wind & silence!
        "interactables": [],
        "chests": [],
        "memories": [],
    }

    # MT6: Summit Steps (22x28 long lonely stone climb!)
    g = _make_grid(22, 28, "V", "V")
    _rect(g, 6, 1, 15, 26, ".")
    _line_v(g, 5, 1, 26, "#", 1)
    _line_v(g, 16, 1, 26, "#", 1)
    _line_v(g, 10, 0, 27, "p", 2)
    for py in range(4, 25, 6):
        g[py][7] = "P"
        g[py][14] = "P"
    _open_exit(g, "south", 10, 2, "p")
    _open_exit(g, "north", 10, 2, "p")
    rooms["mnt_06_approach"] = {
        "id": "mnt_06_approach",
        "region": "mountains",
        "name": "Summit Steps",
        "ost_muffled": "14_mountains_dungeon",
        "ost_restored": "16_mountains_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (10 * TILE_SIZE, 27 * TILE_SIZE - 6, 2 * TILE_SIZE, 12), "target": "mnt_05b_ridge_walk", "tx": 12 * TILE_SIZE, "ty": 2 * TILE_SIZE},
            {"rect": (10 * TILE_SIZE, 0, 2 * TILE_SIZE, 10), "target": "mnt_07_peak", "tx": 12 * TILE_SIZE, "ty": 15 * TILE_SIZE},
        ],
        "save_lanterns": [_px(13, 21)],
        "npcs": [],
        "enemies": [],
        "interactables": [],
        "chests": [
            {"id": "chest_summit_cocoa", "pos": _px(8, 7), "item": "spiced_cocoa", "msg": "Took Black Summit Coffee."},
        ],
        "memories": [],
    }

    # MT7: Cloudbreak Peak — BOSS 3: THE SHIVERING PEAK
    g = _make_grid(24, 18, "V", "V")
    _rect(g, 4, 2, 19, 15, "f")
    _line_v(g, 11, 11, 17, "p", 2)
    _open_exit(g, "south", 11, 2, "p")
    rooms["mnt_07_peak"] = {
        "id": "mnt_07_peak",
        "region": "mountains",
        "name": "Cloudbreak Peak",
        "ost_muffled": "14_mountains_dungeon",
        "ost_restored": "16_mountains_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (11 * TILE_SIZE, 17 * TILE_SIZE - 6, 2 * TILE_SIZE, 12), "target": "mnt_06_approach", "tx": 11 * TILE_SIZE, "ty": 2 * TILE_SIZE},
        ],
        "save_lanterns": [],
        "npcs": [],
        "enemies": [],
        "boss_trigger": {"boss_id": "mountains", "pos": _px(12, 6)},
        "interactables": [],
        "chests": [],
        "memories": [],
    }

    # ==================================================================
    # REGION 4: GLASSDUNE DESERT (10 rooms — ruined aqueducts & vast dunes!)
    # ==================================================================
    # D1: Sunbleached Arch
    g = _make_grid(30, 18, "V", "V")
    _rect(g, 2, 2, 27, 15, ".")
    _rect(g, 3, 3, 9, 5, "H")
    _rect(g, 20, 3, 26, 5, "H")
    _line_v(g, 14, 0, 17, "p", 2)
    _open_exit(g, "north", 14, 2, "p")
    _open_exit(g, "south", 14, 2, "p")
    rooms["des_01_arch"] = {
        "id": "des_01_arch",
        "region": "desert",
        "name": "Sunbleached Arch",
        "ost_muffled": "17_desert_gloomy",
        "ost_restored": "20_desert_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (14 * TILE_SIZE, 0, 2 * TILE_SIZE, 10), "target": "out_02_crossroads", "tx": 9 * TILE_SIZE, "ty": 25 * TILE_SIZE},
            {"rect": (14 * TILE_SIZE, 17 * TILE_SIZE - 6, 2 * TILE_SIZE, 12), "target": "des_01b_dune_causeway", "tx": 2 * TILE_SIZE, "ty": 8 * TILE_SIZE + 12},
        ],
        "save_lanterns": [_px(12, 8)],
        "fallen_husks": [{"pos": _px(20, 12), "text": None}],
        "npcs": [
            {
                "id": "des_nadia", "character_key": "nadia", "sprite": "nadia", "portrait": "nadia", "pos": _px(17, 8),
                "muffled_lines": [
                    {"speaker": "Nadia", "portrait": "nadia", "portrait_state": "muffled", "voice": "voice_hollow", "text": "nothing up there."},
                ],
                "restored_lines": [
                    {"speaker": "Nadia", "portrait": "nadia", "portrait_state": "restored", "voice": "voice_warm",
                     "text": "I looked up and saw Orion and just sat in the dirt for twenty minutes. Thought I was losing my mind."},
                    {"speaker": "Nadia", "portrait": "nadia", "portrait_state": "restored", "voice": "voice_warm",
                     "text": "...Wait. You look like them now. The ones who didn't wake up. Go back to the Crossroads."},
                ],
            }
        ],
        "enemies": [],
        "interactables": [
            {"kind": "sign", "pos": _px(11, 13), "text_muffled": ["GLASSDUNE  v"], "text_restored": ["GLASSDUNE  v"]},
        ],
        "chests": [],
        "memories": [],
    }

    # D1B: Ruined Aqueduct Causeway (NEW — 50-tile long ancient sandstone walkway!)
    g = _make_grid(50, 16, "V", "V")
    _line_h(g, 5, 0, 49, "r", 1)
    _line_h(g, 6, 0, 49, ".", 4)
    _line_h(g, 7, 0, 49, "p", 2)
    _line_h(g, 10, 0, 49, "w", 1)
    for px in range(6, 46, 8):
        g[6][px] = "P"
    _open_exit(g, "west", 7, 2, "p")
    _open_exit(g, "east", 7, 2, "p")
    rooms["des_01b_dune_causeway"] = {
        "id": "des_01b_dune_causeway",
        "region": "desert",
        "name": "Ruined Aqueduct",
        "ost_muffled": "17_desert_gloomy",
        "ost_restored": "20_desert_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (0, 7 * TILE_SIZE, 10, 2 * TILE_SIZE), "target": "des_01_arch", "tx": 15 * TILE_SIZE, "ty": 15 * TILE_SIZE},
            {"rect": (49 * TILE_SIZE - 6, 7 * TILE_SIZE, 12, 2 * TILE_SIZE), "target": "des_02_dunes", "tx": 18 * TILE_SIZE, "ty": 2 * TILE_SIZE},
        ],
        "save_lanterns": [],
        "npcs": [
            {
                "id": "npc_des_carrier", "sprite": "carrier", "portrait": "carrier", "pos": _px(26, 9),
                "muffled_lines": [{"speaker": "Scourer", "portrait": "carrier", "portrait_state": "muffled", "voice": "voice_hollow", "text": "..."}],
                "restored_lines": [{"speaker": "Nomad", "portrait": "carrier", "portrait_state": "restored", "voice": "voice_warm", "text": "Water's running under the old stones again. Listen."}],
            }
        ],
        "enemies": [],
        "interactables": [],
        "chests": [],
        "memories": [],
    }

    # D2: Drifting Dunes (38x24)
    g = _make_grid(38, 24, "V", "V")
    _rect(g, 1, 2, 36, 21, ".")
    _line_v(g, 18, 0, 23, "p", 2)
    _line_h(g, 11, 0, 37, "p", 2)
    _line_v(g, 7, 12, 23, "p", 2)
    _sprinkle(g, [(11, 5), (25, 5), (31, 5), (12, 17), (28, 17)], "T")
    _open_exit(g, "north", 18, 2, "p")
    _open_exit(g, "west", 11, 2, "p")
    _open_exit(g, "east", 11, 2, "p")
    _open_exit(g, "south", 18, 2, "p")
    _open_exit(g, "south", 7, 2, "p")
    rooms["des_02_dunes"] = {
        "id": "des_02_dunes",
        "region": "desert",
        "name": "Drifting Dunes",
        "ost_muffled": "17_desert_gloomy",
        "ost_restored": "20_desert_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (18 * TILE_SIZE, 0, 2 * TILE_SIZE, 10), "target": "des_01b_dune_causeway", "tx": 47 * TILE_SIZE, "ty": 7 * TILE_SIZE + 12},
            {"rect": (0, 11 * TILE_SIZE, 10, 2 * TILE_SIZE), "target": "des_03_oasis", "tx": 29 * TILE_SIZE, "ty": 9 * TILE_SIZE + 12},
            {"rect": (37 * TILE_SIZE - 6, 11 * TILE_SIZE, 12, 2 * TILE_SIZE), "target": "des_04_observatory", "tx": 2 * TILE_SIZE, "ty": 10 * TILE_SIZE + 12},
            {"rect": (7 * TILE_SIZE, 23 * TILE_SIZE - 6, 2 * TILE_SIZE, 12), "target": "des_02b_salt_flats", "tx": 17 * TILE_SIZE, "ty": 2 * TILE_SIZE},
            {"rect": (18 * TILE_SIZE, 23 * TILE_SIZE - 6, 2 * TILE_SIZE, 12), "target": "des_04b_catacombs", "tx": 17 * TILE_SIZE, "ty": 2 * TILE_SIZE,
             "req_flag": "puzzle_des_lenses", "locked_msg": "Mirage barrier.\nOBSERVATORY  -->"},
        ],
        "save_lanterns": [],
        "npcs": [],
        "enemies": [],
        "interactables": [
            {"kind": "sign", "pos": _px(21, 9), "text_muffled": ["OASIS  <--\nOBSERVATORY  -->\nSALT FLATS  v (SW)\nCATACOMBS  v"], "text_restored": ["OASIS  <--\nOBSERVATORY  -->\nCATACOMBS  v"]},
        ],
        "chests": [
            {"id": "chest_des_fig1", "pos": _px(33, 18), "item": "starlight_fig", "msg": "Took Withered Oasis Fig."},
        ],
        "memories": [],
    }

    # D2B: Bleached Salt Flats (36x18)
    g = _make_grid(36, 18, "V", "V")
    _rect(g, 2, 2, 33, 15, ".")
    _line_v(g, 16, 0, 14, "p", 2)
    _sprinkle(g, [(12, 9), (21, 9)], "S")
    _open_exit(g, "north", 16, 2, "p")
    rooms["des_02b_salt_flats"] = {
        "id": "des_02b_salt_flats",
        "region": "desert",
        "name": "Bleached Salt Flats",
        "ost_muffled": "17_desert_gloomy",
        "ost_restored": "20_desert_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (16 * TILE_SIZE, 0, 2 * TILE_SIZE, 10), "target": "des_02_dunes", "tx": 8 * TILE_SIZE, "ty": 21 * TILE_SIZE},
        ],
        "save_lanterns": [],
        "fallen_husks": [{"pos": _px(10, 12), "text": None}, {"pos": _px(24, 11), "text": None}],
        "npcs": [],
        "enemies": [
            {"kind": "mirage_mimic", "pos": _px(17, 10)},
        ],
        "interactables": [],
        "chests": [
            {"id": "chest_salt_fig", "pos": _px(29, 13), "item": "starlight_fig", "msg": "Took Withered Oasis Fig."},
        ],
        "memories": [{"id": "mem_13_waterskin", "pos": _px(9, 13)}],
    }

    # D3: Glasswater Oasis (32x20)
    g = _make_grid(32, 20, "V", "V")
    _rect(g, 2, 2, 29, 17, ".")
    _rect(g, 8, 6, 19, 13, "~")
    _line_h(g, 9, 20, 31, "p", 2)
    _sprinkle(g, [(5, 5), (5, 14), (21, 4), (21, 15), (13, 4)], "T")
    _open_exit(g, "east", 9, 2, "p")
    rooms["des_03_oasis"] = {
        "id": "des_03_oasis",
        "region": "desert",
        "name": "Glasswater Oasis",
        "ost_muffled": "17_desert_gloomy",
        "ost_restored": "20_desert_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (31 * TILE_SIZE - 6, 9 * TILE_SIZE, 12, 2 * TILE_SIZE), "target": "des_02_dunes", "tx": 2 * TILE_SIZE, "ty": 11 * TILE_SIZE + 12},
        ],
        "save_lanterns": [],
        "npcs": [
            {
                "id": "des_nomad1", "sprite": "nomad", "portrait": "nomad", "pos": _px(23, 8),
                "muffled_lines": [{"speaker": "Scourer", "portrait": "nomad", "portrait_state": "muffled", "voice": "voice_hollow", "text": "..."}],
                "restored_lines": [{"speaker": "Nomad", "portrait": "nomad", "portrait_state": "restored", "voice": "voice_warm", "text": "Water came up through the cracked mud so fast I jumped straight in with my boots on."}],
            }
        ],
        "enemies": [],  # Peaceful quiet oasis!
        "interactables": [],
        "chests": [
            {"id": "chest_oasis_fig", "pos": _px(4, 10), "item": "starlight_fig", "msg": "Took Withered Oasis Fig."},
        ],
        "memories": [{"id": "mem_07_fireflies", "pos": _px(14, 5)}],
    }

    # D4: Buried Observatory (32x22 pillared star-temple w/ carpet + 3-Lens Puzzle + Glassblade)
    g = _make_grid(32, 22, "V", "V")
    _rect(g, 2, 2, 29, 19, "f")
    _rect(g, 11, 7, 20, 14, "G")
    for px, py in ((7, 5), (24, 5), (7, 16), (24, 16)):
        g[py][px] = "P"
    _line_h(g, 10, 0, 11, "C", 2)
    _open_exit(g, "west", 10, 2, "C")
    rooms["des_04_observatory"] = {
        "id": "des_04_observatory",
        "region": "desert",
        "name": "Buried Observatory",
        "ost_muffled": "18_desert_dungeon",
        "ost_restored": "20_desert_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (0, 10 * TILE_SIZE, 10, 2 * TILE_SIZE), "target": "des_02_dunes", "tx": 35 * TILE_SIZE, "ty": 11 * TILE_SIZE + 12},
        ],
        "save_lanterns": [],
        "npcs": [],
        "enemies": [
            {"kind": "mirage_mimic", "pos": _px(23, 10)},
        ],
        "puzzle": {
            "flag": "puzzle_des_lenses",
            "mode": "all",
            "solve_msg": "Lenses aligned. Catacombs open.",
            "switches": [
                {"id": "lens_n", "label": "North Lens", "pos": _px(16, 4)},
                {"id": "lens_e", "label": "East Lens", "pos": _px(27, 10)},
                {"id": "lens_s", "label": "South Lens", "pos": _px(16, 17)},
            ],
        },
        "interactables": [],
        "chests": [
            {"id": "chest_weapon_sunstone", "pos": _px(16, 10), "weapon": "sunstone_edge", "msg": "Equipped Observatory Glassblade."},
        ],
        "memories": [],
    }

    # D4B: Sunken Star-Catacombs (36x22)
    g = _make_grid(36, 22, "V", "V")
    _rect(g, 2, 2, 33, 19, "f")
    _rect(g, 7, 5, 11, 15, "#")
    _rect(g, 24, 5, 28, 15, "#")
    _line_v(g, 17, 0, 21, "p", 2)
    _sprinkle(g, [(15, 8), (16, 8), (19, 14), (20, 14)], "S")
    _open_exit(g, "north", 17, 2, "p")
    _open_exit(g, "south", 17, 2, "p")
    rooms["des_04b_catacombs"] = {
        "id": "des_04b_catacombs",
        "region": "desert",
        "name": "Sunken Star-Catacombs",
        "ost_muffled": "18_desert_dungeon",
        "ost_restored": "20_desert_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (17 * TILE_SIZE, 0, 2 * TILE_SIZE, 10), "target": "des_02_dunes", "tx": 19 * TILE_SIZE, "ty": 21 * TILE_SIZE},
            {"rect": (17 * TILE_SIZE, 21 * TILE_SIZE - 6, 2 * TILE_SIZE, 12), "target": "des_05_canyon", "tx": 13 * TILE_SIZE, "ty": 2 * TILE_SIZE},
        ],
        "save_lanterns": [_px(15, 4)],
        "fallen_husks": [{"pos": _px(20, 8), "text": None}],
        "npcs": [],
        "enemies": [
            {"kind": "static_sentinel", "pos": _px(18, 12)},
        ],
        "interactables": [],
        "chests": [
            {"id": "chest_cata_fig", "pos": _px(30, 10), "item": "starlight_fig", "msg": "Took Withered Oasis Fig."},
        ],
        "memories": [],
    }

    # D5: Whispering Canyon (26x34 long canyon + 2nd & final ambush!)
    g = _make_grid(26, 34, "V", "V")
    _rect(g, 6, 1, 19, 32, ".")
    _line_v(g, 5, 1, 32, "#", 1)
    _line_v(g, 20, 1, 32, "#", 1)
    _line_v(g, 12, 0, 33, "p", 2)
    _sprinkle(g, [(9, 10), (10, 10), (15, 22), (16, 22)], "S")
    _open_exit(g, "north", 12, 2, "p")
    _open_exit(g, "south", 12, 2, "p")
    rooms["des_05_canyon"] = {
        "id": "des_05_canyon",
        "region": "desert",
        "name": "Whispering Canyon",
        "ost_muffled": "18_desert_dungeon",
        "ost_restored": "20_desert_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (12 * TILE_SIZE, 0, 2 * TILE_SIZE, 10), "target": "des_04b_catacombs", "tx": 18 * TILE_SIZE, "ty": 19 * TILE_SIZE},
            {"rect": (12 * TILE_SIZE, 33 * TILE_SIZE - 6, 2 * TILE_SIZE, 12), "target": "des_06_monolith", "tx": 11 * TILE_SIZE, "ty": 2 * TILE_SIZE},
        ],
        "save_lanterns": [],
        "npcs": [],
        "enemies": [],
        "ambush": {
            "id": "ambush_des_canyon",
            "trigger_y": 16 * TILE_SIZE,
            "intro_msg": "Static seals the pass.",
            "clear_msg": "The air clears.",
            "enemies": [
                {"kind": "static_sentinel", "pos": _px(13, 19)},
                {"kind": "dune_lurker", "pos": _px(9, 17)},
            ],
        },
        "interactables": [],
        "chests": [],
        "memories": [{"id": "mem_08_orion", "pos": _px(9, 27)}],
    }

    # D6: Monolith Steps (22x30 long solemn descent to Solar Crucible)
    g = _make_grid(22, 30, "V", "V")
    _rect(g, 6, 1, 15, 28, "f")
    _line_v(g, 5, 1, 28, "#", 1)
    _line_v(g, 16, 1, 28, "#", 1)
    _line_v(g, 10, 0, 29, "G", 2)
    for py in range(4, 27, 6):
        g[py][7] = "P"
        g[py][14] = "P"
    _open_exit(g, "north", 10, 2, "G")
    _open_exit(g, "south", 10, 2, "G")
    rooms["des_06_monolith"] = {
        "id": "des_06_monolith",
        "region": "desert",
        "name": "Monolith Steps",
        "ost_muffled": "18_desert_dungeon",
        "ost_restored": "20_desert_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (10 * TILE_SIZE, 0, 2 * TILE_SIZE, 10), "target": "des_05_canyon", "tx": 13 * TILE_SIZE, "ty": 31 * TILE_SIZE},
            {"rect": (10 * TILE_SIZE, 29 * TILE_SIZE - 6, 2 * TILE_SIZE, 12), "target": "des_07_crucible", "tx": 12 * TILE_SIZE, "ty": 2 * TILE_SIZE},
        ],
        "save_lanterns": [_px(13, 11)],
        "npcs": [],
        "enemies": [],
        "interactables": [],
        "chests": [
            {"id": "chest_des_petal", "pos": _px(8, 22), "item": "memory_petal", "msg": "Took Blood-Stained Petal."},
        ],
        "memories": [],
    }

    # D7: Solar Crucible — BOSS 4: THE BLINDING MIRAGE
    g = _make_grid(24, 18, "V", "V")
    _rect(g, 4, 2, 19, 15, "f")
    _line_v(g, 11, 0, 5, "G", 2)
    _open_exit(g, "north", 11, 2, "G")
    rooms["des_07_crucible"] = {
        "id": "des_07_crucible",
        "region": "desert",
        "name": "Solar Crucible",
        "ost_muffled": "18_desert_dungeon",
        "ost_restored": "20_desert_restored",
        "grid": _to_strings(g),
        "portals": [
            {"rect": (11 * TILE_SIZE, 0, 2 * TILE_SIZE, 10), "target": "des_06_monolith", "tx": 11 * TILE_SIZE, "ty": 27 * TILE_SIZE},
        ],
        "save_lanterns": [],
        "npcs": [],
        "enemies": [],
        "boss_trigger": {"boss_id": "desert", "pos": _px(12, 11)},
        "interactables": [],
        "chests": [],
        "memories": [],
    }

    return rooms
