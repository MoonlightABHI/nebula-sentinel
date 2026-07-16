"""Projectile entities."""
from __future__ import annotations

import pygame

from .config import SCREEN_HEIGHT, SCREEN_WIDTH


class Bullet(pygame.sprite.Sprite):
    def __init__(
        self,
        pos,
        vel,
        damage: int,
        owner: str,
        color=(90, 230, 255),
        radius: int = 5,
        pierce: int = 0,
        lifetime: float = 5.0,
    ):
        super().__init__()
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(vel)
        self.damage = damage
        self.owner = owner
        self.color = color
        self.radius = radius
        self.pierce = pierce
        self.lifetime = lifetime
        self.image = pygame.Surface((radius * 4, radius * 4), pygame.SRCALPHA)
        pygame.draw.circle(self.image, (*color, 95), (radius * 2, radius * 2), radius * 2)
        pygame.draw.circle(self.image, color, (radius * 2, radius * 2), radius)
        self.rect = self.image.get_rect(center=(int(self.pos.x), int(self.pos.y)))
        self.hit_radius = radius

    def update(self, dt: float) -> None:
        self.lifetime -= dt
        self.pos += self.vel * dt
        self.rect.center = (int(self.pos.x), int(self.pos.y))
        if (
            self.lifetime <= 0
            or self.pos.y < -80
            or self.pos.y > SCREEN_HEIGHT + 80
            or self.pos.x < -80
            or self.pos.x > SCREEN_WIDTH + 80
        ):
            self.kill()

    def draw(self, surface: pygame.Surface, offset=(0, 0)) -> None:
        surface.blit(self.image, self.rect.move(offset))

    def consume_hit(self) -> None:
        if self.pierce > 0:
            self.pierce -= 1
        else:
            self.kill()
