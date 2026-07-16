"""Procedural sound effects and lightweight generated music."""
from __future__ import annotations

import math
import random
from array import array

import pygame


class NullSound:
    def play(self) -> None:  # pragma: no cover - fallback object
        return

    def set_volume(self, _volume: float) -> None:  # pragma: no cover
        return


class AudioManager:
    """Creates short synthesized effects so the project has no asset dependency."""

    def __init__(self, settings: dict):
        self.available = False
        self.sounds: dict[str, pygame.mixer.Sound | NullSound] = {}
        self.settings = settings
        self.music_timer = 0.0
        self.music_step = 0
        self.music_notes = [220, 277, 330, 392, 330, 277, 247, 196]
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.pre_init(44100, -16, 1, 512)
                pygame.mixer.init()
            self.available = True
        except Exception:
            self.available = False
        self._build_sounds()

    def _tone(self, frequency: float, duration: float, volume: float = 0.5, wave: str = "sine"):
        if not self.available:
            return NullSound()
        sample_rate = 44100
        total = max(1, int(sample_rate * duration))
        buf = array("h")
        for i in range(total):
            t = i / sample_rate
            env = min(1.0, i / max(1, total * 0.08)) * max(0.0, 1.0 - i / total)
            if wave == "square":
                sample = 1.0 if math.sin(math.tau * frequency * t) >= 0 else -1.0
            elif wave == "noise":
                sample = random.uniform(-1.0, 1.0)
            else:
                sample = math.sin(math.tau * frequency * t)
            buf.append(int(sample * env * volume * 32767))
        try:
            return pygame.mixer.Sound(buffer=buf.tobytes())
        except Exception:
            return NullSound()

    def _sweep(self, start: float, end: float, duration: float, volume: float = 0.5):
        if not self.available:
            return NullSound()
        sample_rate = 44100
        total = max(1, int(sample_rate * duration))
        buf = array("h")
        phase = 0.0
        for i in range(total):
            prog = i / total
            freq = start + (end - start) * prog
            phase += math.tau * freq / sample_rate
            env = min(1.0, i / max(1, total * 0.03)) * max(0.0, 1.0 - prog)
            sample = math.sin(phase) + 0.25 * random.uniform(-1, 1)
            buf.append(int(sample * env * volume * 32767))
        try:
            return pygame.mixer.Sound(buffer=buf.tobytes())
        except Exception:
            return NullSound()

    def _build_sounds(self) -> None:
        self.sounds = {
            "shoot": self._sweep(840, 520, 0.08, 0.30),
            "hit": self._tone(140, 0.08, 0.35, "square"),
            "player_hit": self._sweep(240, 90, 0.18, 0.45),
            "explosion": self._sweep(190, 35, 0.42, 0.55),
            "power": self._sweep(420, 920, 0.16, 0.42),
            "button": self._tone(650, 0.06, 0.24, "sine"),
            "warning": self._tone(110, 0.25, 0.52, "square"),
            "level_complete": self._sweep(340, 980, 0.45, 0.45),
            "game_over": self._sweep(300, 70, 0.65, 0.52),
            "bomb": self._sweep(80, 460, 0.55, 0.65),
            "music_ping": self._tone(220, 0.16, 0.16, "sine"),
        }
        self.apply_settings(self.settings)

    def apply_settings(self, settings: dict) -> None:
        self.settings = settings
        sfx_volume = 0.0 if settings.get("muted") else float(settings.get("sfx_volume", 0.7))
        for name, sound in self.sounds.items():
            if name == "music_ping":
                sound.set_volume((0.0 if settings.get("muted") else float(settings.get("music_volume", 0.45))) * 0.35)
            else:
                sound.set_volume(sfx_volume)

    def play(self, name: str) -> None:
        if self.settings.get("muted"):
            return
        sound = self.sounds.get(name)
        if sound:
            try:
                sound.play()
            except Exception:
                pass

    def update_music(self, dt: float, intense: bool = False) -> None:
        """Simple low-volume procedural backing pulse."""
        if self.settings.get("muted") or not self.available:
            return
        self.music_timer -= dt
        interval = 0.46 if intense else 0.72
        if self.music_timer <= 0.0:
            self.music_timer = interval
            freq = self.music_notes[self.music_step % len(self.music_notes)]
            self.music_step += 1
            self.sounds["music_ping"] = self._tone(freq, 0.18, 0.20, "sine")
            self.sounds["music_ping"].set_volume(float(self.settings.get("music_volume", 0.45)) * 0.35)
            self.play("music_ping")
