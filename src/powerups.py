"""Collectible power-ups."""
from __future__ import annotations

import math

import pygame

from .config import POWERUP_COLORS, POWERUP_NAMES, SCREEN_HEIGHT
from .utils import pulse


class PowerUp(pygame.sprite.Sprite):
    def __init__(self, kind: str, pos):
        super().__init__()
        self.kind = kind
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(0, 84)
        self.radius = 15
        self.age = 0.0
        self.image = pygame.Surface((40, 40), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=self.pos)
        self.hit_radius = 18
        self.name = POWERUP_NAMES.get(kind, kind.title())

    def update(self, dt: float) -> None:
        self.age += dt
        self.pos += self.vel * dt
        self.pos.x += math.sin(self.age * 3.2) * 28 * dt
        self.rect.center = (int(self.pos.x), int(self.pos.y))
        if self.pos.y > SCREEN_HEIGHT + 50:
            self.kill()

    def draw(self, surface: pygame.Surface, offset=(0, 0)) -> None:
        color = POWERUP_COLORS.get(self.kind, (255, 255, 255))
        r = int(self.radius + pulse(self.age, 6.0, -2, 3))
        center = (int(self.pos.x + offset[0]), int(self.pos.y + offset[1]))
        pygame.draw.circle(surface, (20, 25, 45), center, r + 5)
        pygame.draw.circle(surface, color, center, r, 3)
        if self.kind == "health":
            pygame.draw.rect(surface, color, pygame.Rect(center[0] - 3, center[1] - 10, 6, 20))
            pygame.draw.rect(surface, color, pygame.Rect(center[0] - 10, center[1] - 3, 20, 6))
        elif self.kind == "shield":
            pygame.draw.arc(surface, color, pygame.Rect(center[0] - 9, center[1] - 11, 18, 22), 0.5, 2.65, 3)
            pygame.draw.arc(surface, color, pygame.Rect(center[0] - 9, center[1] - 11, 18, 22), 3.65, 5.7, 3)
        elif self.kind == "weapon":
            pygame.draw.polygon(surface, color, [(center[0], center[1] - 12), (center[0] + 11, center[1] + 8), (center[0] - 11, center[1] + 8)])
        elif self.kind == "bomb":
            pygame.draw.circle(surface, color, center, 7)
            pygame.draw.line(surface, color, (center[0] + 4, center[1] - 8), (center[0] + 10, center[1] - 14), 3)
        else:
            pygame.draw.circle(surface, color, center, 6)
            pygame.draw.circle(surface, color, center, 2)
