"""Particle effects for trails, hits, explosions, and screen polish."""
from __future__ import annotations

import random

import pygame

from .utils import clamp


class Particle:
    def __init__(self, pos, vel, color, life=0.45, radius=3.0, gravity=0.0):
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(vel)
        self.color = color
        self.life = life
        self.max_life = life
        self.radius = radius
        self.gravity = gravity

    def update(self, dt: float) -> bool:
        self.life -= dt
        self.vel.y += self.gravity * dt
        self.pos += self.vel * dt
        return self.life > 0

    def draw(self, surface: pygame.Surface, offset=(0, 0)) -> None:
        if self.life <= 0:
            return
        alpha = int(255 * clamp(self.life / self.max_life, 0, 1))
        radius = max(1, int(self.radius * clamp(self.life / self.max_life, 0, 1)))
        temp = pygame.Surface((radius * 4, radius * 4), pygame.SRCALPHA)
        pygame.draw.circle(temp, (*self.color, alpha), (radius * 2, radius * 2), radius)
        surface.blit(temp, (self.pos.x + offset[0] - radius * 2, self.pos.y + offset[1] - radius * 2))


class ParticleSystem:
    def __init__(self):
        self.particles: list[Particle] = []

    def update(self, dt: float) -> None:
        self.particles = [p for p in self.particles if p.update(dt)]

    def draw(self, surface: pygame.Surface, offset=(0, 0)) -> None:
        for particle in self.particles:
            particle.draw(surface, offset)

    def emit(self, pos, count: int, color, speed=140, life=0.45, radius=3.0) -> None:
        for _ in range(count):
            vel = pygame.Vector2(random.uniform(-1, 1), random.uniform(-1, 1))
            if vel.length_squared() == 0:
                vel = pygame.Vector2(1, 0)
            vel = vel.normalize() * random.uniform(speed * 0.25, speed)
            self.particles.append(Particle(pos, vel, color, random.uniform(life * 0.55, life * 1.25), random.uniform(radius * 0.5, radius * 1.4)))

    def trail(self, pos, color=(75, 190, 255)) -> None:
        vel = pygame.Vector2(random.uniform(-35, 35), random.uniform(95, 190))
        self.particles.append(Particle(pos, vel, color, random.uniform(0.22, 0.45), random.uniform(2, 5)))

    def explosion(self, pos, color=(255, 150, 70), large=False) -> None:
        self.emit(pos, 34 if large else 16, color, speed=360 if large else 220, life=0.85 if large else 0.55, radius=6 if large else 4)
        self.emit(pos, 18 if large else 8, (255, 245, 180), speed=250 if large else 160, life=0.35, radius=3)

    def ring(self, pos, color=(255, 255, 255), count=36) -> None:
        for idx in range(count):
            angle = idx / count * 6.283185307
            vel = pygame.Vector2(1, 0).rotate_rad(angle) * 260
            self.particles.append(Particle(pos, vel, color, 0.45, 3))
