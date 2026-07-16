"""Reusable UI widgets and HUD drawing."""
from __future__ import annotations

import pygame

from .config import BLUE, CYAN, GREEN, GREY, ORANGE, PURPLE, RED, SCREEN_HEIGHT, SCREEN_WIDTH, UI_PANEL, UI_PANEL_ALT, WHITE, YELLOW
from .utils import draw_bar, draw_text, split_lines


class Button:
    def __init__(self, text: str, rect: pygame.Rect, action: str, enabled: bool = True):
        self.text = text
        self.rect = rect
        self.action = action
        self.enabled = enabled
        self.hovered = False

    def update(self, mouse_pos) -> None:
        self.hovered = self.enabled and self.rect.collidepoint(mouse_pos)

    def draw(self, surface: pygame.Surface, font: pygame.font.Font, selected: bool = False) -> None:
        active = selected or self.hovered
        fill = UI_PANEL_ALT if active else UI_PANEL
        border = CYAN if active else (88, 98, 132)
        if not self.enabled:
            fill = (25, 27, 38)
            border = (65, 68, 82)
        pygame.draw.rect(surface, fill, self.rect, border_radius=12)
        pygame.draw.rect(surface, border, self.rect, 2, border_radius=12)
        color = WHITE if self.enabled else (95, 100, 115)
        draw_text(surface, self.text, font, color, center=self.rect.center)


class FontBook:
    def __init__(self):
        pygame.font.init()
        self.title = pygame.font.Font(None, 78)
        self.big = pygame.font.Font(None, 48)
        self.medium = pygame.font.Font(None, 32)
        self.small = pygame.font.Font(None, 24)
        self.tiny = pygame.font.Font(None, 19)


def draw_panel(surface: pygame.Surface, rect: pygame.Rect, title: str | None, fonts: FontBook) -> None:
    pygame.draw.rect(surface, UI_PANEL, rect, border_radius=16)
    pygame.draw.rect(surface, (92, 112, 158), rect, 2, border_radius=16)
    if title:
        draw_text(surface, title, fonts.big, WHITE, center=(rect.centerx, rect.y + 42))


def draw_multiline(surface: pygame.Surface, text: str, font: pygame.font.Font, color, x: int, y: int, max_chars=62, line_gap=6) -> int:
    for line in split_lines(text, max_chars):
        rect = draw_text(surface, line, font, color, topleft=(x, y))
        y += rect.height + line_gap
    return y


def draw_hud(surface: pygame.Surface, fonts: FontBook, player, level_number: int, score: int, tokens: int, boss=None) -> None:
    top = pygame.Rect(12, 10, SCREEN_WIDTH - 24, 56)
    pygame.draw.rect(surface, (10, 14, 30), top, border_radius=10)
    pygame.draw.rect(surface, (70, 85, 120), top, 2, border_radius=10)
    draw_bar(surface, pygame.Rect(24, 20, 205, 16), player.health / player.max_health, GREEN, label=f"HULL {int(player.health)}/{player.max_health}", font=fonts.tiny)
    draw_bar(surface, pygame.Rect(24, 42, 205, 14), player.shield / player.max_shield if player.max_shield else 0, BLUE, label=f"SHIELD {int(player.shield)}/{player.max_shield}", font=fonts.tiny)
    draw_text(surface, f"LV {level_number}", fonts.small, YELLOW, midleft=(255, 27))
    draw_text(surface, f"Score {score:,}", fonts.small, WHITE, midleft=(330, 27))
    draw_text(surface, f"Tokens {tokens}", fonts.small, ORANGE, midleft=(495, 27))
    draw_text(surface, f"Weapon {player.weapon_level}", fonts.small, CYAN, midleft=(635, 27))
    draw_text(surface, f"Lives {max(0, player.lives + 1)}  Bombs {player.bombs}", fonts.small, PURPLE, midleft=(760, 27))
    y = 68
    if player.rapid_timer > 0:
        draw_text(surface, f"Overclock {player.rapid_timer:0.1f}s", fonts.tiny, (255, 110, 180), topleft=(24, y)); y += 20
    if player.invincible_timer > 0:
        draw_text(surface, f"Phase Core {player.invincible_timer:0.1f}s", fonts.tiny, PURPLE, topleft=(24, y)); y += 20
    if boss is not None and boss.alive():
        rect = pygame.Rect(220, SCREEN_HEIGHT - 34, 520, 18)
        name = "VOID REGENT" if boss.kind == "final" else "RAIDER CARRIER"
        draw_bar(surface, rect, boss.health / boss.max_health, RED, label=f"{name}  PHASE {boss.phase}", font=fonts.small)


def draw_controls_hint(surface: pygame.Surface, fonts: FontBook, y: int = 668) -> None:
    text = "WASD/Arrows move  |  Space/Mouse shoot  |  B bomb  |  P/Esc pause  |  M mute"
    draw_text(surface, text, fonts.tiny, GREY, center=(SCREEN_WIDTH // 2, y))
