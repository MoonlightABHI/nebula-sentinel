"""Main game object and state router."""
from __future__ import annotations

import sys

import pygame

from .audio import AudioManager
from .config import GAME_TITLE, FPS, SCREEN_HEIGHT, SCREEN_WIDTH
from .save_system import SaveSystem
from .states import (
    CreditsState,
    GameOverState,
    GameplayState,
    IntroState,
    LevelCompleteState,
    LevelSelectState,
    MainMenuState,
    SettingsState,
    Starfield,
    UpgradeState,
    VictoryState,
)
from .ui import FontBook


class Game:
    def __init__(self):
        pygame.mixer.pre_init(44100, -16, 1, 512)
        pygame.init()
        self.save = SaveSystem()
        self.flags = pygame.FULLSCREEN if self.save.data["settings"].get("fullscreen") else 0
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), self.flags)
        pygame.display.set_caption(GAME_TITLE)
        self.clock = pygame.time.Clock()
        self.fonts = FontBook()
        self.starfield = Starfield()
        self.audio = AudioManager(self.save.data["settings"])
        self.running = True
        self.state = None
        self.switch_state("main_menu")

    def switch_state(self, name: str, **kwargs) -> None:
        if name == "main_menu":
            self.state = MainMenuState(self)
        elif name == "level_select":
            self.state = LevelSelectState(self)
        elif name == "settings":
            self.state = SettingsState(self)
        elif name == "credits":
            self.state = CreditsState(self)
        elif name == "gameplay":
            self.state = IntroState(self, int(kwargs.get("level", 1)))
        elif name == "gameplay_live":
            self.state = GameplayState(self, int(kwargs.get("level", 1)))
        elif name == "level_complete":
            self.state = LevelCompleteState(self, int(kwargs["level"]), int(kwargs["score"]), int(kwargs["tokens"]))
        elif name == "upgrade":
            self.state = UpgradeState(self, kwargs.get("next_level"))
        elif name == "game_over":
            self.state = GameOverState(self, int(kwargs["level"]), int(kwargs["score"]))
        elif name == "victory":
            self.state = VictoryState(self, int(kwargs["score"]), int(kwargs["tokens"]))
        else:
            raise ValueError(f"Unknown state: {name}")
        self.state.enter()

    def toggle_mute(self) -> None:
        settings = self.save.data["settings"]
        settings["muted"] = not bool(settings.get("muted"))
        self.save.save()
        self.audio.apply_settings(settings)
        self.audio.play("button")

    def toggle_fullscreen(self) -> None:
        settings = self.save.data["settings"]
        settings["fullscreen"] = not bool(settings.get("fullscreen"))
        self.flags = pygame.FULLSCREEN if settings["fullscreen"] else 0
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), self.flags)
        self.save.save()
        self.audio.play("button")

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            dt = min(dt, 1 / 20)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif self.state is not None:
                    self.state.handle_event(event)
            if self.state is not None:
                self.state.update(dt)
                self.state.draw(self.screen)
            pygame.display.flip()
        self.shutdown()

    def shutdown(self) -> None:
        try:
            self.save.save()
        except Exception:
            pass
        pygame.quit()
        sys.exit(0)
