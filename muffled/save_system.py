"""Save & load management for MUFFLED."""

import json
import os
from muffled.config import SAVE_PATH, get_player_stats


def default_save_data() -> dict:
    return {
        "room_id": "out_01_horizon",
        "spawn_x": 96,
        "spawn_y": 192,
        "checkpoint_room": "out_01_horizon",
        "checkpoint_x": 96,
        "checkpoint_y": 192,
        "hp": 100,
        "stamina": 100,
        "weapon": "rusty_dagger",
        "weapons_owned": ["rusty_dagger"],
        "inventory": ["sweetroll", "sweetroll", None, None, None],
        "cleared_regions": [],          # subset of ["village", "mines", "mountains", "desert"]
        "boss_attempts": {},            # boss_id -> attempt count (1st attempt dialogue is unskippable!)
        "memories_found": [],           # list of memory echo IDs discovered
        "killed_npcs": [],              # permanently murdered talking NPC ids & character keys
        "flags": {},                    # puzzles solved, chests opened, doors unlocked, NPC talks
        "defeated_ambushes": [],        # cleared room ambushes
        "playtime_sec": 0.0,
        "deaths": 0,
        "scourers_cleared": 0,
        "master_volume": 0.85,
        "music_volume": 0.80,
        "sfx_volume": 0.90,
        "ending_reached": False,
    }


def save_exists() -> bool:
    return os.path.exists(SAVE_PATH)


def save_game(data: dict) -> bool:
    try:
        with open(SAVE_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        return True
    except OSError:
        return False


def load_game() -> dict:
    base = default_save_data()
    if not save_exists():
        return base
    try:
        with open(SAVE_PATH, "r", encoding="utf-8") as f:
            loaded = json.load(f)
        if isinstance(loaded, dict):
            base.update(loaded)
    except (OSError, json.JSONDecodeError):
        pass
    # Clamp HP/Stamina to current cleared stage maxes
    stats = get_player_stats(len(base["cleared_regions"]), base["weapon"])
    base["hp"] = max(1, min(int(base["hp"]), stats["max_hp"]))
    base["stamina"] = max(0, min(int(base["stamina"]), stats["max_stamina"]))
    return base


def delete_save() -> None:
    if os.path.exists(SAVE_PATH):
        try:
            os.remove(SAVE_PATH)
        except OSError:
            pass
