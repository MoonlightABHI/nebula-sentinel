"""Environmental hazards such as asteroids."""
from __future__ import annotations

import random

import pygame

from .config import SCREEN_HEIGHT, SCREEN_WIDTH


class Asteroid(pygame.sprite.Sprite):
    def __init__(self, level: int):
        super().__init__()
        radius = random.randint(18, 38)
        self.radius = radius
        self.hit_radius = radius - 2
        self.pos = pygame.Vector2(random.randint(radius, SCREEN_WIDTH - radius), -radius - 10)
        self.vel = pygame.Vector2(random.uniform(-45, 45), random.uniform(105, 205) + level * 4)
        self.health = radius * 2 + level * 5
        self.damage = radius + 15
        self.value = 25 + radius
        self.spin = random.uniform(-90, 90)
        self.angle = random.uniform(0, 360)
        self.points = []
        for i in range(10):
            a = i / 10 * 6.2831853
            r = radius * random.uniform(0.65, 1.15)
            self.points.append((a, r))
        self.rect = pygame.Rect(0, 0, radius * 2, radius * 2)
        self.rect.center = self.pos
        self.flash = 0.0

    def update(self, dt: float) -> None:
        self.pos += self.vel * dt
        self.angle += self.spin * dt
        self.flash = max(0.0, self.flash - dt)
        self.rect.center = (int(self.pos.x), int(self.pos.y))
        if self.pos.y > SCREEN_HEIGHT + self.radius + 50 or self.pos.x < -80 or self.pos.x > SCREEN_WIDTH + 80:
            self.kill()

    def damage_hit(self, amount: int) -> bool:
        self.health -= amount
        self.flash = 0.06
        if self.health <= 0:
            self.kill()
            return True
        return False

    def draw(self, surface: pygame.Surface, offset=(0, 0)) -> None:
        pts = []
        for a, r in self.points:
            vec = pygame.Vector2(r, 0).rotate_rad(a + self.angle * 0.0174533)
            pts.append((int(self.pos.x + offset[0] + vec.x), int(self.pos.y + offset[1] + vec.y)))
        color = (155, 132, 112) if self.flash <= 0 else (255, 235, 190)
        pygame.draw.polygon(surface, (46, 42, 48), [(x + 3, y + 3) for x, y in pts])
        pygame.draw.polygon(surface, color, pts)
        pygame.draw.polygon(surface, (210, 195, 175), pts, 2)
