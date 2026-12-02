"""MUFFLED — 30-Track OST Manager + Procedural Undertale SFX & Synth Music Fallback.

Drop your 30 OST files (.ogg, .mp3, .wav, .flac) into:
    assets/audio/ost/
Either name them using the slot prefixes (01_..., 02_..., ..., 30_...) OR
put your custom filenames in assets/audio/ost/ost_manifest.json.
"""

import json
import math
import os
import numpy as np
import pygame

from muffled.config import OST_DIR, OST_MANIFEST_PATH

AUDIO_EXTS = (".ogg", ".mp3", ".wav", ".flac")

# Canonical 30 OST track definitions
OST_CATALOG = [
    ("01_intro_once_upon_a_time", "Once Upon a Time (Intro)", "Opening 8-slide storybook intro (drowned by static on slides 6-7)", "Nostalgic, tender, bittersweet music box / solo piano", "intro"),
    ("02_main_menu", "MUFFLED (Title Screen)", "Main Menu screen", "Quiet, lonely, muffled distant piano & soft vinyl hush", "menu"),
    ("03_outskirts_gloomy", "Over the Horizon (Outskirts)", "The Outskirts before restoration", "Empty wind, hollow acoustic/synth loneliness, solemn", "gloomy_outskirts"),
    ("04_village_gloomy", "Ashbrook in Ash (Village — Muffled)", "The Village before defeating its boss", "Weird, sorrowful, detuned music-box lullaby, uncanny stillness", "gloomy_village"),
    ("05_village_dungeon", "The Silent Chapel (Village Dungeon)", "Silent Chapel & Belltower approach", "Haunting, creeping church bells, aching dread", "dungeon_village"),
    ("06_boss_village", "The Hollow Hearth (Village Boss)", "Boss 1: Manifestation of Village Static", "Frantic, mournful waltz of broken bells & urgent strings", "boss_village"),
    ("07_sacrifice_ritual", "Thread by Thread (The Sacrifice)", "Post-boss memory sacrifice & Color Bloom cutscene", "Heartbreakingly tender swelling strings/piano, bittersweet release", "sacrifice"),
    ("08_village_restored", "Morning in Ashbrook (Village — Restored)", "The Village after boss defeat", "Warm, sunny, joyful folk melody, cozy homecoming", "restored_village"),
    ("09_mines_gloomy", "Deepvein Silence (Mines — Muffled)", "The Mines before defeating its boss", "Cold, echoing metallic drips, hollow underground sorrow", "gloomy_mines"),
    ("10_mines_dungeon", "The Sunken Foundry (Mines Dungeon)", "Crystal Chasm, Sunken Foundry & Deep Lift", "Oppressive, heavy subterranean pulse & distant static hum", "dungeon_mines"),
    ("11_boss_mines", "The Sunken Chorus (Mines Boss)", "Boss 2: Manifestation of Mine Static", "Heavy rhythmic anvil percussion, tragic echoing choir, fierce", "boss_mines"),
    ("12_mines_restored", "Lanterns of Deepvein (Mines — Restored)", "The Mines after boss defeat", "Sparkling crystal marimba/chimes, cheerful rhythmic warmth", "restored_mines"),
    ("13_mountains_gloomy", "Whiteout (Mountains — Muffled)", "The Mountains before defeating its boss", "Freezing wind, fragile lonely high notes, numb sorrow", "gloomy_mountains"),
    ("14_mountains_dungeon", "Mirror Lake & Bell Bridge (Mountains Dungeon)", "Frozen Mirror Lake, Bell Bridge & Summit Steps", "Vertiginous, eerie crystalline tension, haunting altitude", "dungeon_mountains"),
    ("15_boss_mountains", "The Shivering Peak (Mountains Boss)", "Boss 3: Manifestation of Mountain Static", "Soaring, ferocious blizzard tempo, desperate tragic intensity", "boss_mountains"),
    ("16_mountains_restored", "Aurora Over Frostspire (Mountains — Restored)", "The Mountains after boss defeat", "Breathtaking, airy sunrise pads, warm chimes, peaceful awe", "restored_mountains"),
    ("17_desert_gloomy", "Bone-White Sand (Desert — Muffled)", "The Desert before defeating its boss", "Disorienting, hollow mirage drone, dry wandering grief", "gloomy_desert"),
    ("18_desert_dungeon", "The Buried Observatory (Desert Dungeon)", "Buried Observatory & Whispering Canyon", "Ancient, mysterious celestial melancholy, ticking astrolabe", "dungeon_desert"),
    ("19_boss_desert", "The Blinding Mirage (Desert Boss)", "Boss 4: Manifestation of Desert Static", "Blazing, disorienting polyrhythm, cosmic radiant terror", "boss_desert"),
    ("20_desert_restored", "Starlight Oasis (Desert — Restored)", "The Desert after boss defeat", "Warm twilight oasis groove, gentle plucked strings, serene joy", "restored_desert"),
    ("21_memory_echo", "Faint Keepsake (Memory Echo)", "Playing while reading discovered Memory Echoes", "Intimate, fragile solo piano/harp, tear-jerking warmth", "memory"),
    ("22_scourer_ambush", "Static Swarm (Scourer Ambush)", "Overworld mini-boss & ambush waves", "Fast, gritty, chiptune/rock adrenaline", "ambush"),
    ("23_secret_shrine", "The Forgotten Weaver (Secret Monument)", "Hidden Quiet Overlook / Secret Shrine", "Ethereal, timeless, mysterious wonder", "secret"),
    ("24_the_beginning_walk", "The Beginning (Final Walk)", "Returning to Outskirts renamed 'The Beginning' as everyone cheers for monochrome Loom", "Devastatingly emotional Undertale 'New Home' vibe: warm acoustic guitar/piano swelling into grief-tinged pride", "beginning_walk"),
    ("25_static_threshold", "Where Color Ends (Static Threshold)", "Pre-final-boss sanctum bridge", "Hollow humming stillness, heartbeat pulse, chilling inevitability", "threshold"),
    ("26_final_boss_phase1", "THE STATIC (Final Boss — Phase 1)", "Final Boss opening struggle against THE STATIC", "Titanic, overwhelming, reality-tearing motifs from all 4 regions", "final_p1"),
    ("27_final_boss_phase2", "Nothing Left to Give (Final Boss — Phase 2)", "Final Boss emotional climax as Loom breaks down & GIVE turns to GIVE UP", "Tragic, crumbling, weeping melody fighting through roaring static", "final_p2"),
    ("28_give_up_monologue", "But At What Cost? (Final Monologue)", "Played softly during the 'You have nothing to give...' final monologue", "Devastatingly sparse, fragile fading notes in the dark, near-silence", "monologue"),
    ("29_game_over", "Don't Fade Yet (Game Over)", "Played on defeat / retry screen", "Quiet, somber, gently urging Loom to rise again", "gameover"),
    ("30_intro_reprise", "Once Upon a Time — Unmuffled (Ending Reprise)", "Uninterrupted final replay of the 8 intro slides before 3s black screen & force quit", "Full emotional reprise of Intro (overloom)", "reprise"),
    ("31_boss_intro_village", "The Sheer Luxuries (Village Boss Opening)", "Pre-boss monologue before THE HOLLOW HEARTH", "Uncanny, ominous theatrical prelude", "dungeon_village"),
    ("32_boss_intro_mines", "Overdramatic Lights (Mines Boss Opening)", "Pre-boss monologue before THE SUNKEN CHORUS", "Headlamps snapping on in the dark shaft", "dungeon_mines"),
    ("33_boss_intro_mountains", "It's Time (Mountains Boss Opening)", "Pre-boss monologue before THE SHIVERING PEAK", "Quiet high-altitude inevitability", "dungeon_mountains"),
    ("34_boss_intro_desert", "He Has Arrived (Desert Boss Opening)", "Pre-boss monologue before THE BLINDING MIRAGE", "Heavy solar-eclipse arrival", "dungeon_desert"),
    ("35_cutscene_sarcasm", "Explaining Sarcasm (Milo's Theme)", "Played when talking with deadpan NPC Milo", "Playful jolly casual groove with dry kick", "restored_village"),
    ("36_cutscene_heya", "Heya (Patch's Theme)", "Played when talking with weirdly cheerful stray Patch", "Deceptively playful 'Your Best Friend' energy", "restored_village"),
    ("37_cutscene_swing", "Swing (Pip's Restored Theme)", "Played when talking to happy restored Pip", "Pure blunt playfulness, happiness & innocence", "restored_village"),
    ("38_cutscene_oh_god", "Oh God (Unnecessary Tension)", "Played during Otis's wildly overdramatic mine encounter", "Intense, playfully unnecessary drama", "ambush"),
]

SAMPLE_RATE = 44100


def _adsr(n: int, a: float, d: float, s_lvl: float, r: float) -> np.ndarray:
    env = np.ones(n, dtype=np.float32)
    na = max(1, int(n * a))
    nd = max(1, int(n * d))
    nr = max(1, int(n * r))
    if na < n:
        env[:na] = np.linspace(0.0, 1.0, na, dtype=np.float32)
    d_end = min(n, na + nd)
    if d_end > na:
        env[na:d_end] = np.linspace(1.0, s_lvl, d_end - na, dtype=np.float32)
    r_start = max(d_end, n - nr)
    if r_start > d_end:
        env[d_end:r_start] = s_lvl
    if n > r_start:
        env[r_start:] = np.linspace(env[r_start - 1] if r_start > 0 else s_lvl, 0.0, n - r_start, dtype=np.float32)
    return env


def _to_sound(mono: np.ndarray, volume: float = 0.7) -> pygame.mixer.Sound:
    clipped = np.clip(mono * volume, -0.95, 0.95)
    pcm = (clipped * 32767.0).astype(np.int16)
    stereo = np.column_stack((pcm, pcm))
    return pygame.sndarray.make_sound(np.ascontiguousarray(stereo))


def _midi_hz(midi: float) -> float:
    return 440.0 * (2.0 ** ((midi - 69.0) / 12.0))


class AudioManager:
    """Manages 30 OST tracks (custom files + procedural synth fallback) and all Undertale SFX."""

    def __init__(self):
        self.enabled = False
        self.master_volume = 0.85
        self.music_volume = 0.80
        self.sfx_volume = 0.90

        self.manifest = {}
        self.current_track_id = None
        self.current_file_path = None
        self.using_mixer_music = False
        self._synth_music_channel = None
        self._static_channel = None
        self._synth_cache = {}
        self.sfx = {}
        self._music_duck = 1.0

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=2, buffer=1024)
            pygame.mixer.set_num_channels(16)
            self._synth_music_channel = pygame.mixer.Channel(0)
            self._static_channel = pygame.mixer.Channel(1)
            self.enabled = True
        except pygame.error:
            self.enabled = False

        self._load_manifest()
        if self.enabled:
            self._build_sfx()

    def _load_manifest(self):
        self.manifest = {}
        if os.path.exists(OST_MANIFEST_PATH):
            try:
                with open(OST_MANIFEST_PATH, "r", encoding="utf-8") as f:
                    raw = json.load(f)
                if isinstance(raw, dict):
                    tracks = raw.get("tracks", raw)
                    if isinstance(tracks, dict):
                        self.manifest = tracks
            except (OSError, json.JSONDecodeError):
                pass

    def resolve_ost_path(self, track_id: str):
        """Find a real user OST file for track_id if placed in assets/audio/ost/."""
        if not os.path.isdir(OST_DIR):
            return None

        # 1. Explicit manifest mapping
        mapped = self.manifest.get(track_id)
        if isinstance(mapped, dict):
            mapped = mapped.get("file", "")
        if isinstance(mapped, str) and mapped.strip():
            cand = os.path.join(OST_DIR, mapped.strip())
            if os.path.isfile(cand):
                return cand
            for ext in AUDIO_EXTS:
                if os.path.isfile(cand + ext):
                    return cand + ext

        # 2. Exact stem match (01_intro_once_upon_a_time.ogg/.mp3/.wav/.flac)
        for ext in AUDIO_EXTS:
            cand = os.path.join(OST_DIR, track_id + ext)
            if os.path.isfile(cand):
                return cand

        # 3. Numeric prefix match (e.g. "01_" or "01." or "01 ")
        prefix = track_id.split("_")[0]
        try:
            for fname in sorted(os.listdir(OST_DIR)):
                low = fname.lower()
                if not low.endswith(AUDIO_EXTS):
                    continue
                if low.startswith(prefix + "_") or low.startswith(prefix + ".") or low.startswith(prefix + " ") or low.startswith(prefix + "-"):
                    return os.path.join(OST_DIR, fname)
        except OSError:
            pass
        return None

    def set_volumes(self, master=None, music=None, sfx=None):
        if master is not None:
            self.master_volume = max(0.0, min(1.0, float(master)))
        if music is not None:
            self.music_volume = max(0.0, min(1.0, float(music)))
        if sfx is not None:
            self.sfx_volume = max(0.0, min(1.0, float(sfx)))
        self._apply_music_volume()

    def set_music_duck(self, factor: float):
        self._music_duck = max(0.0, min(1.0, float(factor)))
        self._apply_music_volume()

    def _apply_music_volume(self):
        if not self.enabled:
            return
        vol = self.master_volume * self.music_volume * self._music_duck
        try:
            pygame.mixer.music.set_volume(vol)
        except pygame.error:
            pass
        if self._synth_music_channel is not None:
            self._synth_music_channel.set_volume(vol * 0.72)

    def play_ost(self, track_id: str, fade_ms: int = 600, loops: int = -1, force_restart: bool = False):
        if not self.enabled:
            return
        path = self.resolve_ost_path(track_id)
        if not force_restart:
            if track_id == self.current_track_id:
                return
            # Seamless continuity when adjacent tracks share the same audio file (e.g. Phase 2 -> Final Monologue or room -> dungeon)!
            if path and self.using_mixer_music and path == self.current_file_path:
                self.current_track_id = track_id
                self._music_duck = 1.0
                self._apply_music_volume()
                return
        self.current_track_id = track_id
        self._music_duck = 1.0

        # Stop previous playback cleanly
        try:
            if self.using_mixer_music:
                pygame.mixer.music.fadeout(min(fade_ms, 350))
        except pygame.error:
            pass
        if self._synth_music_channel is not None:
            self._synth_music_channel.fadeout(min(fade_ms, 350))

        if path:
            try:
                pygame.mixer.music.load(path)
                self._apply_music_volume()
                pygame.mixer.music.play(loops=loops, fade_ms=fade_ms)
                self.using_mixer_music = True
                self.current_file_path = path
                return
            except pygame.error:
                self.using_mixer_music = False
                self.current_file_path = None

        # Procedural atmospheric fallback synth track
        self.using_mixer_music = False
        self.current_file_path = None
        snd = self._get_synth_track(track_id)
        if snd and self._synth_music_channel is not None:
            self._apply_music_volume()
            self._synth_music_channel.play(snd, loops=loops, fade_ms=fade_ms)

    def stop_music(self, fade_ms: int = 500):
        if not self.enabled:
            return
        self.current_track_id = None
        self.current_file_path = None
        try:
            pygame.mixer.music.fadeout(fade_ms)
        except pygame.error:
            pass
        if self._synth_music_channel is not None:
            self._synth_music_channel.fadeout(fade_ms)

    def shutdown(self):
        """Immediately halt all channels, release Sound buffers, and quit mixer cleanly (prevents macOS Cmd+Q hang)."""
        if not self.enabled:
            return
        self.enabled = False
        self.current_track_id = None
        self.current_file_path = None
        try:
            if pygame.mixer.get_init():
                pygame.mixer.music.stop()
                pygame.mixer.stop()
        except pygame.error:
            pass
        self._synth_music_channel = None
        self._static_channel = None
        self.sfx.clear()
        self._synth_cache.clear()
        try:
            if pygame.mixer.get_init():
                pygame.mixer.quit()
        except pygame.error:
            pass

    def start_static_noise(self, volume: float = 0.65):
        if not self.enabled or self._static_channel is None:
            return
        snd = self.sfx.get("static_loop")
        if snd:
            self._static_channel.set_volume(self.master_volume * self.sfx_volume * volume)
            if not self._static_channel.get_busy():
                self._static_channel.play(snd, loops=-1)

    def stop_static_noise(self, fade_ms: int = 120):
        if not self.enabled or self._static_channel is None:
            return
        self._static_channel.fadeout(fade_ms)

    def play_sfx(self, name: str, volume: float = 1.0):
        if not self.enabled:
            return
        snd = self.sfx.get(name)
        if snd is None:
            return
        snd.set_volume(self.master_volume * self.sfx_volume * volume)
        # Play on channels >= 2 so music (0) and static (1) are never interrupted
        ch = pygame.mixer.find_channel(True)
        if ch is not None:
            ch.play(snd)

    def _build_sfx(self):
        sr = SAMPLE_RATE

        def tone(freq, dur, wave="tri", pitch_end=None, vol=0.6):
            n = int(sr * dur)
            t = np.linspace(0, dur, n, endpoint=False, dtype=np.float32)
            if pitch_end is not None:
                freqs = np.linspace(freq, pitch_end, n, dtype=np.float32)
                phase = 2.0 * np.pi * np.cumsum(freqs) / sr
            else:
                phase = 2.0 * np.pi * freq * t
            if wave == "sine":
                sig = np.sin(phase)
            elif wave == "square":
                sig = np.sign(np.sin(phase)) * 0.65
            elif wave == "saw":
                sig = 2.0 * ((phase / (2 * np.pi)) % 1.0) - 1.0
            else:  # triangle
                sig = 2.0 * np.abs(2.0 * ((phase / (2 * np.pi)) % 1.0) - 1.0) - 1.0
            env = _adsr(n, 0.04, 0.25, 0.55, 0.35)
            return _to_sound(sig * env, vol)

        # Undertale-style distinct voice blips
        self.sfx["voice_narrator"] = tone(310, 0.045, "square", 295, 0.26)
        self.sfx["voice_loom"] = tone(392, 0.045, "tri", 415, 0.30)
        self.sfx["voice_loom_faded"] = tone(255, 0.055, "sine", 240, 0.22)
        self.sfx["voice_hollow"] = tone(175, 0.06, "saw", 140, 0.24)
        self.sfx["voice_warm"] = tone(480, 0.045, "tri", 525, 0.30)
        self.sfx["voice_child"] = tone(620, 0.04, "tri", 680, 0.28)
        self.sfx["voice_boss"] = tone(118, 0.075, "saw", 88, 0.36)
        self.sfx["voice_monologue"] = tone(210, 0.07, "sine", 198, 0.24)
        self.sfx["voice_static"] = self._make_noise(0.055, 0.38, bandpass=True)

        # Menu & UI
        self.sfx["blip_move"] = tone(520, 0.045, "square", 560, 0.28)
        self.sfx["blip_select"] = tone(660, 0.09, "square", 880, 0.34)
        self.sfx["blip_cancel"] = tone(340, 0.07, "square", 220, 0.28)

        # Combat SFX
        n_sl = int(sr * 0.13)
        t_sl = np.linspace(0, 0.13, n_sl, dtype=np.float32)
        noise = np.random.uniform(-1, 1, n_sl).astype(np.float32)
        sweep = np.sin(2 * np.pi * np.cumsum(np.linspace(900, 180, n_sl)) / sr)
        slash_sig = (noise * 0.45 + sweep * 0.55) * _adsr(n_sl, 0.05, 0.3, 0.35, 0.55)
        self.sfx["slash"] = _to_sound(slash_sig, 0.55)

        self.sfx["slash_hit"] = tone(190, 0.11, "saw", 62, 0.55)
        self.sfx["crit_slash"] = tone(780, 0.16, "square", 180, 0.52)
        self.sfx["enemy_die"] = self._make_dissolve(0.32)
        self.sfx["player_hit"] = tone(140, 0.18, "saw", 52, 0.62)
        self.sfx["dash"] = self._make_noise(0.10, 0.32, bandpass=True)
        self.sfx["graze"] = tone(980, 0.035, "sine", 1240, 0.22)

        # World / story SFX
        self.sfx["heal"] = self._make_arpeggio([523.25, 659.25, 783.99, 1046.5], 0.065, "tri", 0.40)
        self.sfx["save_chime"] = self._make_arpeggio([440.0, 554.37, 659.25, 880.0], 0.09, "sine", 0.38)
        self.sfx["puzzle_chime"] = tone(587.33, 0.16, "sine", 622.25, 0.42)
        self.sfx["puzzle_solve"] = self._make_arpeggio([392.0, 493.88, 587.33, 783.99], 0.11, "tri", 0.46)
        self.sfx["door_open"] = tone(110, 0.35, "tri", 70, 0.48)
        self.sfx["boss_intro"] = self._make_boss_boom()
        self.sfx["title_boom"] = self._make_title_boom()
        self.sfx["color_bloom"] = self._make_arpeggio([261.63, 329.63, 392.0, 523.25, 659.25, 783.99], 0.12, "sine", 0.44)
        self.sfx["soul_crack"] = tone(280, 0.28, "saw", 95, 0.52)
        self.sfx["crunch"] = self._make_crunch()
        self.sfx["static_burst"] = self._make_noise(0.35, 0.58, bandpass=False)
        self.sfx["static_loop"] = self._make_static_loop(1.6)

    def _make_crunch(self):
        """Visceral multi-snap bone & tearing crunch for the off-screen spawn Lamppost-Man event."""
        sr = SAMPLE_RATE
        dur = 0.44
        n = int(sr * dur)
        t = np.linspace(0, dur, n, endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(707)

        # Layered white noise + spiky crackle impulses
        white = rng.uniform(-1.0, 1.0, n).astype(np.float32)
        # Band-accentuated grit (diff emphasizes crisp woody/bone snap frequencies)
        high_snap = np.diff(white, prepend=0.0) * 0.72
        low_grit = np.convolve(white, np.ones(9, dtype=np.float32) / 9.0, mode="same")

        # Three jagged crunch transients (snap -> bigger crush -> wet fracture tail)
        env = (
            0.85 * np.exp(-((t - 0.028) / 0.014) ** 2)
            + 1.15 * np.exp(-((t - 0.095) / 0.022) ** 2)
            + 0.78 * np.exp(-((t - 0.175) / 0.032) ** 2)
            + 0.32 * np.exp(-np.maximum(0.0, t - 0.18) * 9.5) * (t >= 0.14)
        ).astype(np.float32)

        # Random sharp micro-cracks sprinkled across the crunch window
        cracks = np.where((t < 0.28) & (rng.random(n) > 0.986), rng.uniform(-1.0, 1.0, n), 0.0).astype(np.float32)
        # Heavy meaty sub-thump on the main crush peak
        sub_phase = 2.0 * np.pi * np.cumsum(np.linspace(145.0, 42.0, n)) / sr
        thump = np.sin(sub_phase).astype(np.float32) * np.exp(-np.maximum(0.0, t - 0.08) * 14.0) * (t >= 0.06)

        sig = (high_snap * 0.65 + low_grit * 0.55 + cracks * 0.85) * env + thump * 0.50
        # Soft clip for raw tactile crunch punch
        sig = np.tanh(sig * 1.45)
        return _to_sound(sig, 0.85)

    def _make_noise(self, dur: float, vol: float, bandpass: bool = False):
        n = int(SAMPLE_RATE * dur)
        sig = np.random.uniform(-1.0, 1.0, n).astype(np.float32)
        if bandpass:
            # Simple smoothing for softer whoosh/crackle
            kernel = np.ones(5, dtype=np.float32) / 5.0
            sig = np.convolve(sig, kernel, mode="same")
        sig *= _adsr(n, 0.05, 0.2, 0.6, 0.4)
        return _to_sound(sig, vol)

    def _make_static_loop(self, dur: float):
        n = int(SAMPLE_RATE * dur)
        t = np.linspace(0, dur, n, endpoint=False, dtype=np.float32)
        white = np.random.uniform(-1.0, 1.0, n).astype(np.float32)
        # Authentic CRT hum (60Hz + 120Hz) + crackling white noise
        hum = 0.25 * np.sin(2 * np.pi * 60 * t) + 0.12 * np.sin(2 * np.pi * 120 * t)
        crackle = np.where(np.random.random(n) > 0.992, np.random.uniform(-1, 1, n), 0.0).astype(np.float32)
        sig = white * 0.45 + hum + crackle * 0.65
        return _to_sound(sig, 0.55)

    def _make_dissolve(self, dur: float):
        n = int(SAMPLE_RATE * dur)
        t = np.linspace(0, dur, n, endpoint=False, dtype=np.float32)
        noise = np.random.uniform(-1.0, 1.0, n).astype(np.float32)
        freqs = np.linspace(640, 120, n, dtype=np.float32)
        sweep = np.sin(2 * np.pi * np.cumsum(freqs) / SAMPLE_RATE)
        sig = (noise * 0.55 + sweep * 0.45) * np.linspace(1.0, 0.0, n, dtype=np.float32) ** 1.4
        return _to_sound(sig, 0.48)

    def _make_arpeggio(self, freqs, note_dur, wave="tri", vol=0.4):
        parts = []
        n = int(SAMPLE_RATE * note_dur)
        t = np.linspace(0, note_dur, n, endpoint=False, dtype=np.float32)
        for f in freqs:
            p = 2 * np.pi * f * t
            if wave == "sine":
                s = np.sin(p) + 0.25 * np.sin(2 * p)
            else:
                s = 2.0 * np.abs(2.0 * ((p / (2 * np.pi)) % 1.0) - 1.0) - 1.0
            s *= _adsr(n, 0.06, 0.25, 0.55, 0.4)
            parts.append(s)
        return _to_sound(np.concatenate(parts), vol)

    def _make_title_boom(self):
        dur = 1.65
        n = int(SAMPLE_RATE * dur)
        t = np.linspace(0, dur, n, endpoint=False, dtype=np.float32)
        sub = np.sin(2 * np.pi * np.cumsum(np.linspace(98, 42, n)) / SAMPLE_RATE)
        chord = 0.35 * np.sin(2 * np.pi * 130.81 * t) + 0.25 * np.sin(2 * np.pi * 196.0 * t)
        thump = np.random.uniform(-0.35, 0.35, n).astype(np.float32) * np.exp(-t * 14.0)
        env = np.exp(-t * 2.1) * np.minimum(1.0, t / 0.015)
        return _to_sound((sub * 0.75 + chord * 0.4 + thump) * env, 0.72)

    def _make_boss_boom(self):
        dur = 0.7
        n = int(SAMPLE_RATE * dur)
        t = np.linspace(0, dur, n, endpoint=False, dtype=np.float32)
        sub = np.sin(2 * np.pi * np.cumsum(np.linspace(140, 48, n)) / SAMPLE_RATE)
        grit = np.random.uniform(-0.4, 0.4, n).astype(np.float32) * np.exp(-t * 6.0)
        return _to_sound((sub * 0.8 + grit) * np.exp(-t * 3.0), 0.65)

    def _get_synth_track(self, track_id: str):
        if track_id in self._synth_cache:
            return self._synth_cache[track_id]

        # Build a clean 8-to-12 second musical loop matched to the track's emotional profile
        style = "gloomy"
        for tid, _, _, _, st in OST_CATALOG:
            if tid == track_id:
                style = st
                break

        snd = self._synthesize_loop(style)
        self._synth_cache[track_id] = snd
        return snd

    def _synthesize_loop(self, style: str) -> pygame.mixer.Sound:
        sr = SAMPLE_RATE

        # Musical recipes: (bpm, root_midi, progression_chords, melody_pattern, mode)
        recipes = {
            "intro": (76, 60, [[0, 4, 7], [-3, 0, 4], [-7, -3, 0], [-5, -1, 2]], [12, 11, 7, 4, 9, 7, 4, 2, 7, 5, 4, 0, 2, 4, 7, 4], "musicbox"),
            "reprise": (72, 60, [[0, 4, 7, 11], [-3, 0, 4, 7], [-7, -3, 0, 4], [-5, -1, 2, 7]], [12, 11, 7, 4, 9, 12, 11, 7, 5, 9, 7, 4, 2, 7, 11, 12], "warm_pad"),
            "menu": (62, 57, [[0, 3, 7], [-4, 0, 3], [-2, 2, 5], [-5, -1, 2]], [12, None, 7, None, 10, None, 7, 5, 3, None, 7, None, 5, None, 2, None], "gloomy"),
            "gloomy_outskirts": (58, 55, [[0, 3, 7], [-2, 2, 5], [-4, 0, 3], [-5, -2, 2]], [7, None, 3, None, 5, None, 2, None, 3, None, 0, None, 2, None, None, None], "gloomy"),
            "gloomy_village": (68, 62, [[0, 3, 7], [-1, 3, 6], [-4, 0, 3], [-5, -1, 2]], [12, 10, 7, None, 11, 7, 3, None, 8, 7, 3, 2, 7, None, 2, None], "eerie_box"),
            "dungeon_village": (74, 58, [[0, 3, 6], [-2, 1, 5], [-4, -1, 3], [-5, -2, 2]], [6, 3, 0, None, 5, 1, 0, None, 6, 7, 3, None, 2, None, 0, None], "dread"),
            "restored_village": (108, 65, [[0, 4, 7], [5, 9, 12], [7, 11, 14], [0, 4, 7]], [7, 9, 12, 14, 12, 9, 7, 4, 5, 7, 9, 12, 11, 9, 7, 12], "bright"),
            "gloomy_mines": (60, 50, [[0, 3, 7], [-2, 3, 7], [-5, 0, 3], [-5, -1, 2]], [0, None, 7, None, 3, None, 10, None, 7, None, 3, 2, 0, None, None, None], "dread"),
            "dungeon_mines": (80, 48, [[0, 3, 6], [1, 4, 7], [0, 3, 6], [-2, 1, 5]], [0, 3, 6, 3, 1, 4, 7, 4, 0, 6, 3, 0, -2, 1, 5, 1], "dread"),
            "restored_mines": (116, 62, [[0, 4, 7], [2, 5, 9], [4, 7, 11], [7, 11, 14]], [12, 7, 9, 12, 14, 12, 9, 7, 11, 7, 9, 11, 14, 12, 11, 7], "crystal"),
            "gloomy_mountains": (56, 64, [[0, 3, 7], [-4, 0, 3], [-2, 2, 5], [-5, -2, 2]], [12, None, None, 10, 7, None, 3, None, 5, None, 7, None, 2, None, None, None], "gloomy"),
            "dungeon_mountains": (78, 61, [[0, 3, 7], [-1, 2, 6], [-4, 0, 3], [-5, -1, 2]], [12, 7, 6, 3, 11, 6, 2, 0, 8, 7, 3, 0, 7, 6, 2, None], "eerie_box"),
            "restored_mountains": (96, 67, [[0, 4, 7, 11], [-3, 0, 4, 7], [5, 9, 12, 16], [7, 11, 14, 16]], [12, 14, 16, 12, 11, 9, 7, 11, 12, 14, 16, 19, 16, 14, 12, 11], "warm_pad"),
            "gloomy_desert": (64, 57, [[0, 1, 7], [-2, 1, 5], [0, 1, 7], [-5, -1, 2]], [7, 8, 7, None, 5, 1, 0, None, 7, 8, 12, 8, 7, 5, 1, None], "eerie_box"),
            "dungeon_desert": (84, 53, [[0, 1, 7], [3, 7, 10], [1, 5, 8], [-1, 2, 7]], [12, 8, 7, 1, 10, 7, 3, 1, 8, 5, 1, 0, 7, 5, 2, 1], "dread"),
            "restored_desert": (102, 64, [[0, 4, 7], [2, 6, 9], [5, 9, 12], [7, 11, 14]], [12, 11, 9, 7, 9, 11, 12, 14, 12, 9, 7, 4, 6, 7, 9, 12], "bright"),
            "boss_village": (132, 57, [[0, 3, 7], [-2, 2, 5], [-4, 0, 3], [-5, -1, 2]], [12, 10, 7, 12, 10, 7, 5, 7, 8, 7, 5, 3, 7, 5, 2, 3], "boss"),
            "boss_mines": (138, 52, [[0, 3, 7], [1, 4, 8], [0, 3, 7], [-2, 1, 5]], [0, 7, 6, 7, 8, 7, 6, 3, 0, 12, 10, 7, 6, 3, 1, 0], "boss"),
            "boss_mountains": (148, 60, [[0, 3, 7], [-4, 0, 3], [-2, 2, 5], [-1, 2, 7]], [12, 15, 14, 12, 10, 12, 14, 10, 8, 10, 12, 8, 7, 10, 11, 14], "boss"),
            "boss_desert": (152, 55, [[0, 1, 7], [3, 7, 10], [1, 5, 8], [-1, 3, 7]], [12, 13, 12, 7, 10, 12, 13, 15, 13, 12, 8, 7, 5, 7, 8, 13], "boss"),
            "ambush": (142, 54, [[0, 3, 7], [3, 6, 10], [5, 8, 12], [2, 5, 9]], [12, 7, 10, 7, 12, 15, 14, 10, 12, 8, 5, 8, 10, 7, 5, 2], "boss"),
            "sacrifice": (66, 60, [[0, 4, 7, 11], [-3, 0, 4, 7], [-7, -3, 0, 4], [-5, -1, 2, 7]], [7, 11, 12, None, 11, 7, 4, None, 5, 9, 12, None, 11, 7, 4, 2], "warm_pad"),
            "memory": (64, 65, [[0, 4, 7], [-3, 0, 4], [-5, -1, 2], [-7, -3, 0]], [12, None, 9, 7, 4, None, 7, 9, 7, None, 4, 2, 0, None, None, None], "musicbox"),
            "secret": (60, 62, [[0, 7, 11], [2, 9, 12], [4, 11, 14], [0, 7, 11]], [14, None, 11, 7, 12, None, 9, 7, 14, 16, 11, None, 7, None, None, None], "crystal"),
            "beginning_walk": (78, 60, [[0, 4, 7, 11], [-3, 0, 4, 7], [5, 9, 12, 16], [7, 11, 14, 16]], [12, 11, 9, 7, 9, 11, 12, 7, 14, 12, 11, 9, 7, 9, 11, 12], "beginning"),
            "threshold": (52, 48, [[0, 7], [0, 6], [0, 7], [-1, 6]], [0, None, None, None, 6, None, None, None, 7, None, None, None, None, None, None, None], "dread"),
            "final_p1": (156, 57, [[0, 3, 7], [-2, 2, 5], [-4, 0, 3], [-1, 3, 6]], [12, 15, 14, 12, 10, 12, 7, 10, 8, 12, 15, 14, 12, 11, 8, 7], "final"),
            "final_p2": (132, 57, [[0, 3, 7], [-4, 0, 3], [-7, -3, 0], [-5, -1, 2]], [12, 11, 7, 12, 15, 14, 12, 10, 8, 7, 5, 8, 7, 5, 3, 2], "final"),
            "monologue": (48, 57, [[0, 7], [-4, 3], [-5, 2], [-7, 0]], [12, None, None, None, None, None, 7, None, None, None, None, None, 3, None, None, None], "monologue"),
            "gameover": (64, 57, [[0, 3, 7], [-4, 0, 3], [-2, 2, 5], [-5, -1, 2]], [7, 5, 3, None, 5, 3, 0, None, 2, 3, 5, None, 3, None, 0, None], "musicbox"),
        }

        bpm, root, chords, mel, mode = recipes.get(style, recipes["gloomy_outskirts"])
        step_dur = 60.0 / bpm / 2.0  # 8th-note grid (16 steps = 2 bars of 4/4)
        n_steps = len(mel)
        total_dur = step_dur * n_steps
        total_samples = int(sr * total_dur)
        buf = np.zeros(total_samples, dtype=np.float32)

        # Layer 1: Chords / Pad (4 steps per chord)
        steps_per_chord = max(1, n_steps // len(chords))
        for ci, chord in enumerate(chords):
            start_s = int(ci * steps_per_chord * step_dur * sr)
            end_s = min(total_samples, int((ci + 1) * steps_per_chord * step_dur * sr))
            seg_n = end_s - start_s
            if seg_n <= 0:
                continue
            t = np.linspace(0, seg_n / sr, seg_n, endpoint=False, dtype=np.float32)
            chord_sig = np.zeros(seg_n, dtype=np.float32)
            for interval in chord:
                f = _midi_hz(root - 12 + interval)
                if mode in ("eerie_box", "dread"):
                    # Subtle uncanny detuning
                    chord_sig += 0.5 * np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * (f * 1.006) * t)
                elif mode in ("boss", "final"):
                    chord_sig += 0.5 * np.sign(np.sin(2 * np.pi * f * t)) * 0.4 + 0.5 * np.sin(2 * np.pi * f * t)
                else:
                    chord_sig += np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)
            chord_sig /= max(1, len(chord))
            env = _adsr(seg_n, 0.12, 0.2, 0.72, 0.22)
            pad_gain = 0.22 if mode == "monologue" else (0.34 if mode in ("warm_pad", "beginning") else 0.26)
            buf[start_s:end_s] += chord_sig * env * pad_gain

        # Layer 2: Bass / Rhythm for bosses & bright themes
        if mode in ("boss", "final", "bright", "crystal", "beginning"):
            for i in range(n_steps):
                s0 = int(i * step_dur * sr)
                s1 = min(total_samples, int((i + 0.9) * step_dur * sr))
                sn = s1 - s0
                if sn <= 0:
                    continue
                t = np.linspace(0, sn / sr, sn, endpoint=False, dtype=np.float32)
                ci = (i // steps_per_chord) % len(chords)
                bass_note = root - 24 + chords[ci][0]
                f = _midi_hz(bass_note)
                if mode in ("boss", "final"):
                    bass = (0.65 * np.sin(2 * np.pi * f * t) + 0.35 * np.sign(np.sin(2 * np.pi * f * t))) * _adsr(sn, 0.02, 0.3, 0.4, 0.35)
                    buf[s0:s1] += bass * (0.28 if i % 2 == 0 else 0.16)
                    if i % 4 == 0:
                        kick = np.sin(2 * np.pi * np.cumsum(np.linspace(110, 38, sn)) / sr) * np.exp(-t * 22.0)
                        buf[s0:s1] += kick * 0.35
                elif i % 2 == 0:
                    bass = np.sin(2 * np.pi * f * t) * _adsr(sn, 0.05, 0.3, 0.5, 0.4)
                    buf[s0:s1] += bass * 0.22

        # Layer 3: Lead melody
        for i, note_off in enumerate(mel):
            if note_off is None:
                continue
            s0 = int(i * step_dur * sr)
            note_len = step_dur * (1.8 if mode in ("gloomy", "monologue", "musicbox", "warm_pad", "beginning") else 0.95)
            s1 = min(total_samples, int((i * step_dur + note_len) * sr))
            sn = s1 - s0
            if sn <= 0:
                continue
            t = np.linspace(0, sn / sr, sn, endpoint=False, dtype=np.float32)
            f = _midi_hz(root + note_off)
            if mode in ("musicbox", "eerie_box", "crystal"):
                det = 1.008 if mode == "eerie_box" else 1.001
                sig = 0.7 * np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * det * t)
                env = np.exp(-t * 4.5) * np.minimum(1.0, t / 0.008)
                gain = 0.34
            elif mode in ("boss", "final"):
                sig = 0.55 * np.sign(np.sin(2 * np.pi * f * t)) + 0.45 * (2.0 * np.abs(2.0 * ((f * t) % 1.0) - 1.0) - 1.0)
                env = _adsr(sn, 0.03, 0.25, 0.55, 0.3)
                gain = 0.26
            elif mode == "monologue":
                sig = np.sin(2 * np.pi * f * t)
                env = np.exp(-t * 2.2) * np.minimum(1.0, t / 0.03)
                gain = 0.22
            else:
                sig = 0.75 * np.sin(2 * np.pi * f * t) + 0.25 * (2.0 * np.abs(2.0 * ((f * t) % 1.0) - 1.0) - 1.0)
                env = _adsr(sn, 0.04, 0.3, 0.5, 0.35)
                gain = 0.32
            buf[s0:s1] += sig * env * gain

        # Smooth loop edges to avoid clicks
        fade_n = min(400, total_samples // 10)
        buf[:fade_n] *= np.linspace(0.0, 1.0, fade_n, dtype=np.float32)
        buf[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)
        return _to_sound(buf, 0.80)


def write_default_ost_manifest():
    """Creates assets/audio/ost/ost_manifest.json if missing."""
    os.makedirs(OST_DIR, exist_ok=True)
    if os.path.exists(OST_MANIFEST_PATH):
        return
    data = {
        "_instructions": (
            "Drop your 30 OST audio files (.ogg, .mp3, .wav, or .flac) into this folder "
            "(assets/audio/ost/). Either name them starting with '01_', '02_', ..., '30_' OR "
            "set the 'file' value for each slot below to your exact filename."
        ),
        "tracks": {},
    }
    for tid, title, where, mood, _ in OST_CATALOG:
        data["tracks"][tid] = {
            "file": f"{tid}.ogg",
            "title": title,
            "where": where,
            "mood": mood,
        }
    with open(OST_MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
