"""Automated verification & visual capture for MUFFLED (Main Game + Boss Rush)."""

import os
import shutil
import sys
import pygame

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

from muffled.config import INTERNAL_W, INTERNAL_H, TILE_SIZE, ITEMS, OST_DIR, SAVE_PATH, SACRIFICE_MEMORIES
from muffled.audio_manager import OST_CATALOG
from muffled.entities import SOLID_TILES
from muffled.battle import BossBattle, BOSS_CONFIGS, Bullet, FINAL_GIVE_UP_TURN
from muffled.intro import IntroSequence, FinalMonologueSequence
from muffled.ui import SacrificeCutscene
from muffled.world_data import MEMORY_ECHOES
from main import MuffledGame, BOSS_INTRO_MONOLOGUES
from boss_rush import BossRushApp


def _save_shot(canvas: pygame.Surface, out_dir: str, name: str):
    os.makedirs(out_dir, exist_ok=True)
    big = pygame.transform.scale(canvas, (INTERNAL_W * 2, INTERNAL_H * 2))
    pygame.image.save(big, os.path.join(out_dir, name))


def run_verification(shot_dir: str):
    game = MuffledGame(headless=True)
    errors = []

    assert len(OST_CATALOG) == 38
    assert len(MEMORY_ECHOES) == 14
    assert len(game.world) == 50, f"Expected 50 rooms, got {len(game.world)}"

    # Verify ALL 38 OST slots resolve to REAL existing audio files AND load in pygame.mixer.music!
    used_files = set()
    for tid, _, _, _, _ in OST_CATALOG:
        resolved = game.audio.resolve_ost_path(tid)
        assert resolved and os.path.isfile(resolved), f"OST slot {tid} failed to resolve to a real audio file!"
        used_files.add(os.path.basename(resolved))
        pygame.mixer.music.load(resolved)
    # Verify ZERO orphaned/unused MP3/OGG files left in assets/audio/ost/!
    on_disk = {f for f in os.listdir(OST_DIR) if f.lower().endswith((".mp3", ".ogg", ".wav", ".flac"))}
    unused = on_disk - used_files
    assert not unused, f"Unused OST files found in assets/audio/ost/: {unused}"
    print(f"[OK] Verified all {len(OST_CATALOG)} OST slots & all {len(on_disk)} real audio files load cleanly in Pygame (zero unused tracks).")

    # Verify all 50 rooms, portals, walkable spawns, and Rule A (ZERO interactable fallen_husks!)
    total_enemies = 0
    zero_enemy_rooms = 0
    for rid, rm in game.world.items():
        grid = rm["grid"]
        h = len(grid)
        w = len(grid[0])
        if len(rm.get("enemies", [])) == 0:
            zero_enemy_rooms += 1
        total_enemies += len(rm.get("enemies", []))

        for fh in rm.get("fallen_husks", []):
            if fh.get("text"):
                errors.append(f"Rule A violated: Room {rid} fallen_husk still has text={fh.get('text')!r}")

        for row in grid:
            if len(row) != w:
                errors.append(f"Room {rid} has non-uniform row width!")
        for port in rm.get("portals", []):
            tgt = port["target"]
            if tgt not in game.world:
                errors.append(f"Room {rid} portal points to missing room {tgt}")
                continue
            tg = game.world[tgt]["grid"]
            tx = int(port["tx"] // TILE_SIZE)
            ty = int(port["ty"] // TILE_SIZE)
            if not (0 <= ty < len(tg) and 0 <= tx < len(tg[0])):
                errors.append(f"Portal {rid}->{tgt} spawns out of bounds ({tx},{ty})")
            elif tg[ty][tx] in SOLID_TILES:
                errors.append(f"Portal {rid}->{tgt} spawns on solid tile '{tg[ty][tx]}' at ({tx},{ty})")

        for grp in ("enemies", "chests", "memories", "npcs"):
            for obj in rm.get(grp, []):
                ox, oy = obj["pos"]
                tx, ty = int(ox // TILE_SIZE), int(oy // TILE_SIZE)
                if not (0 <= ty < h and 0 <= tx < w):
                    errors.append(f"Room {rid} {grp} out of bounds at ({tx},{ty})")
                elif grid[ty][tx] in SOLID_TILES:
                    errors.append(f"Room {rid} {grp} placed on solid tile '{grid[ty][tx]}' at ({tx},{ty})")
        if rm.get("puzzle"):
            for sw in rm["puzzle"]["switches"]:
                tx, ty = int(sw["pos"][0] // TILE_SIZE), int(sw["pos"][1] // TILE_SIZE)
                if grid[ty][tx] in SOLID_TILES:
                    errors.append(f"Room {rid} switch {sw['id']} on solid tile '{grid[ty][tx]}'")

    if errors:
        print("WORLD VALIDATION ERRORS:")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    assert zero_enemy_rooms >= 28
    assert total_enemies <= 28
    print(f"[OK] Verified all 50 rooms ({zero_enemy_rooms} quiet rooms, {total_enemies} Static Manifestations, zero interactable fallen husks).")

    # Verify silent spawn after intro
    game.intro_seq = IntroSequence(game.audio, game.sprites, reprise=False)
    game.state = "INTRO"
    game.intro_seq.done = True
    game.update(0.05)
    assert game.state == "OVERWORLD" and not game.dialogue.active

    # Rule A: Stand directly on Silent Viaduct fallen_husk -> NO interact prompt & NO dialogue!
    game.enter_room("out_01b_long_bridge", 38 * TILE_SIZE + 12, 8 * TILE_SIZE + 12, play_music=False)
    assert not game._has_nearby_interactable(), "Fallen husk must NOT show [E]!"
    game._try_interact()
    assert not game.dialogue.active, "Fallen husk must NOT trigger dialogue!"
    print("[OK] Verified Rule A (chopped-up bleeding corpses cannot be interacted with).")

    # Rule B: First Lamppost-Man is UNKILLABLE + FOV-exit CRUNCH -> chopped-up bleeding dead guy!
    game.save_data["flags"].pop("first_lamppost_crunched", None)
    game.enter_room("out_01_horizon", 96, 192, play_music=False)
    lp_spawn = game.room["lamppost_men"][0]
    assert not game._can_kill_npc(lp_spawn, False), "First Lamppost-Man MUST be unkillable!"
    assert not game.spawn_lp_seen

    # Walk into sight of lp_spawn (tile 24 = x 588)
    game.player.x = 22 * TILE_SIZE
    game.player.y = 7 * TILE_SIZE + 18
    game.cam_x = game.player.x - INTERNAL_W * 0.5
    game.update(0.05)
    assert game.spawn_lp_seen, "First Lamppost-Man should be marked seen once in FOV!"
    assert not game.save_data["flags"].get("first_lamppost_crunched")
    game.player.facing = "right"
    game.render_frame(1200)
    _save_shot(game.canvas, shot_dir, "v4_01_spawn_before_crunch.png")

    # Continue walking east until lp_spawn exits FOV -> CRUNCH triggers!
    game.player.x = 42 * TILE_SIZE
    game.cam_x = game.player.x - INTERNAL_W * 0.5
    game.update(0.05)
    assert game.save_data["flags"].get("first_lamppost_crunched"), "FOV exit must trigger crunch!"
    assert game._is_npc_dead(lp_spawn), "Crunched Lamppost-Man must now be dead!"

    # Walk back to inspect his chopped-up bleeding body under the lamppost -> NO [E] prompt!
    game.player.x = 22 * TILE_SIZE
    game.cam_x = game.player.x - INTERNAL_W * 0.5
    game.player.facing = "right"
    assert not game._has_nearby_interactable(), "Crunched first Lamppost-Man must NOT be interactable!"
    game._try_interact()
    assert not game.dialogue.active
    game.render_frame(1600)
    _save_shot(game.canvas, shot_dir, "v4_02_spawn_after_crunch.png")
    print("[OK] Verified Rule B (unkillable first Lamppost-Man + FOV-exit crunch -> bleeding dead guy).")

    # Rule C & D: Talking NPCs take 3 hits at start of game + display health bar + die into chopped-up bleeding corpse!
    game.save_data["killed_npcs"] = []
    game.save_data["cleared_regions"] = []
    game.save_data["weapon"] = "rusty_dagger"
    game.enter_room("out_01c_ash_road", 10 * TILE_SIZE, 9 * TILE_SIZE + 12, play_music=False)
    lp_causeway = game.room["lamppost_men"][0]
    assert game._can_kill_npc(lp_causeway, False)

    # Hit 1 -> alive (33/50 HP), health bar visible!
    game._hit_talking_npc(lp_causeway, False)
    assert not game._is_npc_dead(lp_causeway)
    assert game.npc_hp[lp_causeway["id"]] == 33
    game.npc_flash.clear()
    game.render_frame(2000)
    _save_shot(game.canvas, shot_dir, "v4_03a_lp_healthbar_hit1.png")

    # Hit 2 -> still alive (16/50 HP)!
    game._hit_talking_npc(lp_causeway, False)
    assert not game._is_npc_dead(lp_causeway)
    assert game.npc_hp[lp_causeway["id"]] == 16

    # Hit 3 -> DEAD (3-shot!) -> renders lamppost over chopped-up bleeding body + non-interactable!
    game._hit_talking_npc(lp_causeway, False)
    assert game._is_npc_dead(lp_causeway), "Talking NPC should die on exactly hit 3 at start!"
    assert not game._has_nearby_interactable(), "Killed Lamppost-Man must NOT be interactable!"
    game.npc_flash.clear()
    game.render_frame(2400)
    _save_shot(game.canvas, shot_dir, "v4_03b_lp_killed_corpse.png")

    # Also test normal talking NPC (Mara): 3-shot + health bar + chopped-up corpse + Pip bereaved dialogue!
    game.enter_room("vil_01_gate", 7 * TILE_SIZE, 8 * TILE_SIZE, play_music=False)
    mara = game.room["npcs"][0]
    game._hit_talking_npc(mara, False)
    assert not game._is_npc_dead(mara) and game.npc_hp[mara["id"]] == 33
    game.npc_flash.clear()
    game.render_frame(2600)
    _save_shot(game.canvas, shot_dir, "v4_03c_mara_healthbar.png")
    game._hit_talking_npc(mara, False)
    assert not game._is_npc_dead(mara)
    game._hit_talking_npc(mara, False)
    assert game._is_npc_dead(mara) and "mara" in game.save_data["killed_npcs"]
    game.npc_flash.clear()
    game.render_frame(2800)
    _save_shot(game.canvas, shot_dir, "v4_03d_mara_killed_corpse.png")
    print("[OK] Verified Rules C & D (3-shot NPCs at start, crimson health bars, chopped-up bleeding corpses + lamppost kept).")

    # Rule E & F: Better 16x16 pixel-art item icons + Minecraft-style hotbar slot switching & fading text!
    for iid in ITEMS:
        assert iid in game.sprites.items
        assert game.sprites.items[iid].get_size() == (16, 16)
    game.save_data["inventory"] = ["sweetroll", "warm_cider", "glow_broth", "spiced_cocoa", "starlight_fig"]
    game.enter_room("out_02_crossroads", 20 * TILE_SIZE, 14 * TILE_SIZE, play_music=False)
    game.banner_timer = 0.0
    # Switch to slot 4 (Withered Oasis Fig) via key 5 -> label pops at full opacity!
    ev_5 = pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_5, "mod": 0})
    game.handle_event(ev_5)
    assert game.selected_slot == 4
    assert "Withered Oasis Fig" in game.hotbar_label
    assert game.hotbar_label_timer > 2.5
    game.render_frame(3200)
    _save_shot(game.canvas, shot_dir, "v4_04_hotbar_icons_and_tooltip.png")

    # Verify Minecraft-style smooth fade-out over 2.6 seconds
    game.update(2.0)  # 0.6s remaining -> partially faded
    assert 0.5 < game.hotbar_label_timer < 0.7
    game.update(0.7)  # faded out completely
    assert game.hotbar_label_timer == 0.0 and game.hotbar_label == ""

    # Verify mousewheel cycling
    ev_wheel = pygame.event.Event(pygame.MOUSEWHEEL, {"x": 0, "y": -1})
    game.handle_event(ev_wheel)
    assert game.selected_slot == 0 and "Stale Hearthbread" in game.hotbar_label

    # Journal screenshot showing Blood-Stained Petal + other item icons!
    game.save_data["inventory"] = ["sweetroll", "warm_cider", "glow_broth", "spiced_cocoa", "memory_petal"]
    game.state = "JOURNAL"
    game.journal_idx = 4
    game.render_frame(3600)
    _save_shot(game.canvas, shot_dir, "v4_05_journal_item_icons.png")
    game.state = "OVERWORLD"
    print("[OK] Verified Rules E & F (16x16 hand-crafted item pixel art + Minecraft hotbar switching & fade).")

    # Verify Boss Opening Monologues + Cutscene NPC music (Patch/heya, Milo/explaining sarcasm, Pip/Swing, Otis/oh god)!
    # 1. Patch in Outskirts Crossroads -> triggers heya.mp3!
    game.save_data["killed_npcs"] = []
    game.save_data["cleared_regions"] = []
    game.enter_room("out_02_crossroads", 23 * TILE_SIZE, 16 * TILE_SIZE, play_music=True)
    assert game.audio.current_track_id == "03_outskirts_gloomy"
    patch = [n for n in game.room["npcs"] if n["id"] == "npc_patch"][0]
    game.dialogue.start(game._get_npc_lines(patch, False), ost_override=game._get_npc_ost(patch, False))
    assert game.audio.current_track_id == "36_cutscene_heya"
    game.dialogue.shown_chars = 999
    game.dialogue.typing = False
    game.render_frame(3800)
    _save_shot(game.canvas, shot_dir, "v5_01_patch_heya.png")
    game.dialogue._finish(None)
    assert game.audio.current_track_id == "03_outskirts_gloomy", "Room OST must resume after Patch dialogue!"

    # 2. Milo (explaining sarcasm) & Pip (Swing) in Restored Ashbrook!
    game.save_data["cleared_regions"] = ["village"]
    game.enter_room("vil_02_square", 14 * TILE_SIZE, 15 * TILE_SIZE, play_music=True)
    assert game.audio.current_track_id == "08_village_restored"
    milo = [n for n in game.room["npcs"] if n["id"] == "vil_milo"][0]
    pip = [n for n in game.room["npcs"] if n["id"] == "vil_pip"][0]
    assert game._get_npc_ost(pip, True) == "37_cutscene_swing"
    game.dialogue.start(game._get_npc_lines(milo, True), ost_override=game._get_npc_ost(milo, True))
    assert game.audio.current_track_id == "35_cutscene_sarcasm"
    game.dialogue.shown_chars = 999
    game.dialogue.typing = False
    game.render_frame(4000)
    _save_shot(game.canvas, shot_dir, "v5_02_milo_sarcasm.png")
    game.dialogue._finish(None)
    assert game.audio.current_track_id == "08_village_restored"

    # If Mara was killed, Pip MUST NOT play happy Swing.mp3!
    game.save_data["killed_npcs"] = ["mara"]
    assert game._get_npc_ost(pip, True) is None
    game.save_data["killed_npcs"] = []

    # 3. Otis (oh god) in Restored Deepvein Mouth!
    game.save_data["cleared_regions"] = ["village", "mines"]
    game.enter_room("min_01_mouth", 18 * TILE_SIZE, 13 * TILE_SIZE, play_music=True)
    assert game.audio.current_track_id == "12_mines_restored"
    otis = [n for n in game.room["npcs"] if n["id"] == "min_otis"][0]
    game.dialogue.start(game._get_npc_lines(otis, True), ost_override=game._get_npc_ost(otis, True))
    assert game.audio.current_track_id == "38_cutscene_oh_god"
    game.dialogue.shown_chars = 999
    game.dialogue.typing = False
    game.render_frame(4200)
    _save_shot(game.canvas, shot_dir, "v5_03_otis_oh_god.png")
    game.dialogue._finish(None)
    assert game.audio.current_track_id == "12_mines_restored"

    # 4. Pre-boss opening monologue -> seamless boss battle transition & Mourning Bliss continuity!
    for bid, intro_ost, boss_ost in (
        ("village", "31_boss_intro_village", "06_boss_village"),
        ("mines", "32_boss_intro_mines", "11_boss_mines"),
        ("mountains", "33_boss_intro_mountains", "15_boss_mountains"),
        ("desert", "34_boss_intro_desert", "19_boss_desert"),
    ):
        assert BOSS_INTRO_MONOLOGUES[bid]["ost"] == intro_ost
        game.dialogue.start(BOSS_INTRO_MONOLOGUES[bid]["pages"], on_finish=lambda _r, b=bid: game._start_boss_battle(b), ost_override=intro_ost, restore_ost=False)
        assert game.audio.current_track_id == intro_ost
        game.dialogue._finish(None)
        assert game.state == "BOSS_BATTLE" and game.audio.current_track_id == boss_ost
        game.state = "OVERWORLD"
        game.battle = None

    # Verify Mourning Bliss flows continuously from Final Boss Phase 2 into Final Monologue!
    game.audio.play_ost("27_final_boss_phase2", fade_ms=0, force_restart=True)
    p2_file = game.audio.current_file_path
    fm = FinalMonologueSequence(game.audio, game.sprites)
    assert game.audio.current_file_path == p2_file and os.path.basename(p2_file) == "Mourning Bliss.mp3"
    print("[OK] Verified all Boss Opening Monologues, Cutscene NPCs (Patch/Milo/Pip/Otis), and Mourning Bliss continuity!")

    # Verify Rule C & D + NPC Survival AI (flee / fight back), Kill-Count Wariness (15 & 25), and Dev Mode!
    game.save_data["killed_npcs"] = []
    game.save_data["npc_kills"] = 0
    game.save_data["scourers_cleared"] = 0
    game.save_data["cleared_regions"] = []
    game.save_data["weapon"] = "rusty_dagger"
    game.enter_room("vil_01_gate", 7 * TILE_SIZE, 8 * TILE_SIZE, play_music=False)
    mara = [n for n in game.room["npcs"] if n["id"] == "vil_mara"][0]
    m_x0, m_y0 = game._npc_pos(mara)
    game.player.x, game.player.y = m_x0 - 18, m_y0
    d_before = ((m_x0 - game.player.x) ** 2 + (m_y0 - game.player.y) ** 2) ** 0.5
    game._hit_talking_npc(mara, False)
    for _ in range(15):
        game.update(0.05)
    m_x1, m_y1 = game._npc_pos(mara)
    d_after = ((m_x1 - game.player.x) ** 2 + (m_y1 - game.player.y) ** 2) ** 0.5
    assert d_after > d_before + 10.0, f"Slashed runner NPC Mara should flee! before={d_before:.1f}, after={d_after:.1f}"

    # Fighter NPC (Bram) fights back when slashed, and Dev Mode prevents death!
    game.enter_room("min_01_mouth", 10 * TILE_SIZE, 10 * TILE_SIZE, play_music=False)
    bram = [n for n in game.room["npcs"] if n["id"] == "min_bram"][0]
    bx0, by0 = game._npc_pos(bram)
    game.player.x, game.player.y = bx0 - 20, by0
    game.dev_mode = True
    game.save_data["hp"] = 5
    game._hit_talking_npc(bram, False)
    assert game.npc_state[bram["id"]]["role"] == "fight" and game.npc_state[bram["id"]]["aggro"]
    for _ in range(30):
        game.update(0.05)
    assert game.save_data["hp"] == 5 and game.state == "OVERWORLD", "Dev Mode must prevent overworld damage/death!"
    game.dev_mode = False
    game.save_data["hp"] = 100

    # Kill-count wariness at 15 kills (refuse to talk, silent '...') and fleeing on sight at 25 kills!
    game.enter_room("vil_02_square", 12 * TILE_SIZE, 14 * TILE_SIZE, play_music=False)
    pip = [n for n in game.room["npcs"] if n["id"] == "vil_pip"][0]
    game.save_data["scourers_cleared"] = 15
    assert game._total_kills() == 15
    wary_lines = game._get_npc_lines(pip, True)
    assert len(wary_lines) == 1 and wary_lines[0]["text"] == "...", f"Expected silent '...' at 15 kills, got {wary_lines}"
    assert game._get_npc_ost(pip, True) is None, "Must silence NPC OST at 15+ kills!"

    # At 25 kills, NPCs flee on sight without even being hit!
    game.save_data["scourers_cleared"] = 25
    px0, py0 = game._npc_pos(pip)
    game.player.x, game.player.y = px0 - 30, py0
    d0 = ((px0 - game.player.x) ** 2 + (py0 - game.player.y) ** 2) ** 0.5
    for _ in range(18):
        game.update(0.05)
    px1, py1 = game._npc_pos(pip)
    d1 = ((px1 - game.player.x) ** 2 + (py1 - game.player.y) ** 2) ** 0.5
    assert d1 > d0 + 18.0, f"At 25 kills, living NPC should run away on sight! d0={d0:.1f}, d1={d1:.1f}"
    game.save_data["scourers_cleared"] = 0
    print("[OK] Verified NPC flee/fight AI, 15-kill silence/wariness, 25-kill flee-on-sight, and Overworld Dev Mode!")

    # Verify Pause Menu + Dev Mode HUD screenshot!
    game.dev_mode = True
    game.state = "PAUSE"
    game.pause_idx = 5
    game.render_frame(4400)
    _save_shot(game.canvas, shot_dir, "v6_10_pause_dev_mode.png")
    game.state = "OVERWORLD"
    game.dev_mode = False

    # Verify SacrificeCutscene crash fix (advancing past last line + calling update & draw!) + NO early spoilers!
    for bid in ("village", "mines", "mountains", "desert", "broken_hearth"):
        spec = SACRIFICE_MEMORIES[bid]
        for ln in spec["lines"]:
            low = ln.lower()
            assert "max hp" not in low and "sacrificed" not in low, f"Early spoiler leaked in {bid}: {ln}"
        sc = SacrificeCutscene(bid, 0, 1, game.audio, game.sprites)
        for _ in range(len(sc.lines) + 3):
            sc.typing = False
            sc.handle_event(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_RETURN, "mod": 0}))
            sc.update(0.05)  # Must NEVER raise IndexError even after done=True!
            sc.draw(game.canvas, 5000)
        assert sc.done
    sc_shot = SacrificeCutscene("village", 0, 1, game.audio, game.sprites)
    sc_shot.line_idx = 1
    sc_shot.blooming = True
    sc_shot.bloom_radius = 120.0
    sc_shot.char_float = float(len(sc_shot.lines[1]))
    sc_shot.typing = False
    sc_shot.draw(game.canvas, 5100)
    _save_shot(game.canvas, shot_dir, "v6_09_sacrifice_no_spoiler.png")
    print("[OK] Verified SacrificeCutscene crash fix (no IndexError on finish) and zero early sacrifice spoilers!")

    # Verify ALL 6 reworked bosses: swapped OSTs, >= 15 hits at MAX dmg, no GIVE cheese, Gravity/Blackout/Rings, 12-turn Static + Mourning Bliss ONLY at GIVE UP!
    assert os.path.basename(game.audio.resolve_ost_path("31_boss_intro_village")) == "Clarity.mp3"
    assert os.path.basename(game.audio.resolve_ost_path("06_boss_village")) == "tick tock.mp3"
    assert os.path.basename(game.audio.resolve_ost_path("25_static_threshold")) == "the sheer luxuries.mp3"
    assert os.path.basename(game.audio.resolve_ost_path("26_final_boss_phase1")) == "A Sweet Calamity.mp3"
    assert os.path.basename(game.audio.resolve_ost_path("24_the_beginning_walk")) != "Mourning Bliss.mp3"
    assert os.path.basename(game.audio.resolve_ost_path("27_final_boss_phase2")) == "Mourning Bliss.mp3"

    dummy_keys = pygame.key.get_pressed()
    regional_attacks = set()
    for bid in ("village", "mines", "mountains", "desert"):
        regional_attacks.update(BOSS_CONFIGS[bid]["attacks"])
    assert not (set(BOSS_CONFIGS["final"]["attacks"]) & regional_attacks), "THE STATIC must NOT reuse other bosses' attacks!"
    assert BOSS_CONFIGS["final"]["atk"] == 9
    assert BOSS_CONFIGS["broken_hearth"]["hp"] == 10000 and BOSS_CONFIGS["broken_hearth"]["atk"] == 40
    assert FINAL_GIVE_UP_TURN >= 12

    # 1. Verify >= 15 hits at MAX crit damage AND zero GIVE cheese on every non-final boss!
    weapon_loadouts = [
        ("village", [], "rusty_dagger"),
        ("village", [], "sunstone_edge"),  # even with endgame weapon, village must still be >= 15 hits!
        ("mines", ["village"], "pickblade"),
        ("mountains", ["village", "mines"], "frost_glaive"),
        ("desert", ["village", "mines", "mountains"], "sunstone_edge"),
        ("broken_hearth", [], "sunstone_edge"),
    ]
    for bid, cleared_b, wpn in weapon_loadouts:
        d = dict(game.save_data)
        d["cleared_regions"] = list(cleared_b)
        d["weapon"] = wpn
        d["hp"] = 80
        b = BossBattle(bid, d, game.audio, game.sprites, dev_mode=True)
        # Pressing GIVE 8 times at full HP must do ZERO damage & NEVER allow winning!
        for _ in range(8):
            b._do_give()
            assert b.boss_hp == BOSS_CONFIGS[bid]["hp"], f"GIVE dealt damage on {bid}!"
            assert not b._can_cleanse_now(), f"GIVE unlocked win before 0 HP on {bid}!"
        # Count exact MAX-crit hits to reach 0 HP
        hits = 0
        while b.boss_hp > 0:
            b.bar_pos = 0.0  # absolute perfect center crit!
            b._resolve_fight_bar()
            hits += 1
            assert hits < 80
        assert hits >= 15, f"{bid} ({wpn}) died in only {hits} max crits (must be >= 15)!"
        assert b._can_cleanse_now(), f"{bid} must unlock GIVE once HP reaches 0!"
        if bid == "village" and wpn == "rusty_dagger":
            b.bar_result_timer = 0.01
            b.state = "FIGHT_BAR"
            b.update(0.05, dummy_keys)
            b.msg_chars = 999
            b.draw(game.canvas, 6050)
            _save_shot(game.canvas, shot_dir, "v7_07_boss_0hp_give_ready.png")
        b._do_give()
        assert b.msg_next_state == "VICTORY_FADE", f"GIVE at 0 HP on {bid} must trigger VICTORY_FADE!"
    print("[OK] Verified >= 15 hits at MAX crit on every boss & GIVE requires 0 HP first!")

    # 2. Exercise EVERY attack pattern of ALL 6 bosses + capture v7 showcase shots!
    for bid in ("village", "mines", "mountains", "desert", "final", "broken_hearth"):
        assert BOSS_CONFIGS[bid]["hp"] >= 1000
        game.save_data["hp"] = 50
        game.save_data["cleared_regions"] = [] if bid != "final" else ["village", "mines", "mountains", "desert"]
        b = BossBattle(bid, game.save_data, game.audio, game.sprites, dev_mode=True)
        for atk_idx in range(len(BOSS_CONFIGS[bid]["attacks"])):
            b.turn = atk_idx
            b._start_dodge_phase()
            b.bullets.append(Bullet(b.soul_x, b.soul_y, 0, 0, radius=6, life=1.0))
            steps = 36
            for _ in range(steps):
                b.update(0.05, dummy_keys)
            assert game.save_data["hp"] >= 50 and b.result != "defeat", f"Dev Mode failed on {bid} (hp={game.save_data['hp']})!"
            if bid == "village" and atk_idx == 0:
                b.draw(game.canvas, 6100)
                _save_shot(game.canvas, shot_dir, "v7_02_hollow_hearth_clock_beam.png")
            elif bid == "village" and atk_idx == 1:
                assert b.gravity_mode and len(b.platforms) >= 2
                b.draw(game.canvas, 6200)
                _save_shot(game.canvas, shot_dir, "v7_01_hollow_hearth_gravity.png")
            elif bid == "mines" and atk_idx == 0:
                assert b.blackout_mode
                b.draw(game.canvas, 6300)
                _save_shot(game.canvas, shot_dir, "v7_03_sunken_chorus_blackout.png")
            elif bid == "mines" and atk_idx == 4:
                assert b.gravity_mode and len(b.platforms) >= 2
                b.draw(game.canvas, 6400)
                _save_shot(game.canvas, shot_dir, "v7_04_sunken_chorus_carts.png")
            elif bid == "mountains" and atk_idx == 0:
                b.draw(game.canvas, 6500)
                _save_shot(game.canvas, shot_dir, "v7_05_shivering_peak_gale.png")
            elif bid == "desert" and atk_idx == 0:
                b.draw(game.canvas, 6600)
                _save_shot(game.canvas, shot_dir, "v7_06_blinding_mirage_rings.png")

    # 3. Verify THE STATIC keeps A Sweet Calamity through turn 11 and plays Mourning Bliss ONLY when GIVE UP appears!
    game.save_data["cleared_regions"] = ["village", "mines", "mountains", "desert"]
    game.save_data["hp"] = 50
    fb = BossBattle("final", game.save_data, game.audio, game.sprites, dev_mode=True)
    assert os.path.basename(game.audio.current_file_path) == "A Sweet Calamity.mp3"
    for t_i in range(FINAL_GIVE_UP_TURN - 1):
        fb._start_dodge_phase()
        fb._end_dodge_phase()
        assert not fb.give_up_ready, f"GIVE UP appeared too early on turn {fb.turn}!"
        assert os.path.basename(game.audio.current_file_path) == "A Sweet Calamity.mp3", "Mourning Bliss must NOT play before GIVE UP!"
    # 12th turn finishes -> triggers GIVE_UP_TRANSFORM -> Mourning Bliss begins ONLY now!
    fb._start_dodge_phase()
    fb._end_dodge_phase()
    assert fb.msg_next_state == "GIVE_UP_TRANSFORM"
    fb.msg_chars = 999
    fb.handle_event(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_RETURN, "mod": 0}))
    assert fb.state == "GIVE_UP_TRANSFORM"
    for _ in range(50):
        fb.update(0.05, dummy_keys)
    assert fb.give_up_ready is True
    assert os.path.basename(game.audio.current_file_path) == "Mourning Bliss.mp3", "Mourning Bliss MUST start when GIVE UP appears!"
    fb.draw(game.canvas, 6900)
    _save_shot(game.canvas, shot_dir, "v7_08_static_give_up_mourning.png")
    print("[OK] Verified 12-turn Static endurance, Mourning Bliss strictly on GIVE UP, and all reworked boss mechanics!")

    # Rule G: Clean macOS Cmd+Q and pygame.QUIT handling + orderly shutdown!
    game.running = True
    ev_cmd_q = pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_q, "mod": pygame.KMOD_LMETA})
    res = game.handle_event(ev_cmd_q)
    assert res is False and game.running is False, "Cmd+Q must cleanly terminate the game loop!"
    game.running = True
    assert game.handle_event(pygame.event.Event(pygame.QUIT)) is False and game.running is False
    game.shutdown()
    assert game._shut_down and not game.audio.enabled

    # Verify BossRushApp standalone (menu, Broken Hearth secret boss, Dev Mode F9, Sacrifice finish -> MENU!)
    rush = BossRushApp(headless=True)
    rush.render_frame(7000)
    _save_shot(rush.canvas, shot_dir, "v6_08_boss_rush_menu.png")
    rush.handle_event(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_F9, "mod": 0}))
    assert rush.dev_mode is True
    rush.start_secret_boss()
    assert rush.state == "BOSS_INTRO" and rush.active_boss_id == "broken_hearth"
    rush.dialogue.shown_chars = 999
    rush.dialogue.typing = False
    rush.render_frame(7200)
    _save_shot(rush.canvas, shot_dir, "v6_11_broken_hearth_intro.png")
    rush.dialogue._finish(None)
    assert rush.state == "BOSS_BATTLE" and rush.battle.boss_id == "broken_hearth" and rush.battle.dev_mode is True
    rush.battle.result = "victory"
    rush.update(0.05)
    assert rush.state == "SACRIFICE"
    for _ in range(10):
        if rush.state != "SACRIFICE":
            break
        rush.sacrifice.typing = False
        rush.handle_event(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_RETURN, "mod": 0}))
        rush.update(0.05)
    assert rush.state == "MENU", f"Secret boss victory should return to Boss Rush MENU, got {rush.state}"
    rush.shutdown()
    print("[OK] Verified BossRushApp (menu, F9 Dev Mode, Broken Hearth secret superboss, zero-crash Sacrifice transition)!")
    print("[SUCCESS] All v6 checks & screenshots completed cleanly!")


if __name__ == "__main__":
    out = "/Users/rliang30/.gemini/antigravity/brain/901ccd1b-a6b4-4338-97e4-cbda8744681e/scratch/screenshots_v7"
    backup = SAVE_PATH + ".test_bak"
    had_save = os.path.exists(SAVE_PATH)
    if had_save:
        shutil.copy2(SAVE_PATH, backup)
    try:
        run_verification(out)
    finally:
        if had_save and os.path.exists(backup):
            shutil.move(backup, SAVE_PATH)
        elif not had_save and os.path.exists(SAVE_PATH):
            os.remove(SAVE_PATH)
