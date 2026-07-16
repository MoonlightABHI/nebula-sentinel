"""Mini-boss and final boss logic."""
from __future__ import annotations

import math
import random

import pygame

from .bullets import Bullet
from .config import DIFFICULTIES, ORANGE, PURPLE, RED, SCREEN_WIDTH, YELLOW
from .utils import clamp


class Boss(pygame.sprite.Sprite):
    def __init__(self, kind: str, level: int, difficulty: str = "Normal"):
        super().__init__()
        self.kind = kind
        self.level = level
        diff = DIFFICULTIES.get(difficulty, DIFFICULTIES["Normal"])
        base_hp = 1050 if kind == "final" else 520
        self.max_health = int(base_hp * diff["enemy_hp"])
        self.health = self.max_health
        self.damage = int((28 if kind == "final" else 23) * diff["enemy_damage"])
        self.pos = pygame.Vector2(SCREEN_WIDTH / 2, -95)
        self.target_y = 118 if kind == "final" else 140
        self.radius = 72 if kind == "final" else 54
        self.hit_radius = self.radius - 8
        self.rect = pygame.Rect(0, 0, self.radius * 2, self.radius * 2)
        self.rect.center = self.pos
        self.age = 0.0
        self.phase = 1
        self.attack_timer = 1.2
        self.warning_timer = 0.0
        self.warning_kind = ""
        self.flash = 0.0
        self.value = 3500 if kind == "final" else 1200
        self.diff_fire = float(diff["enemy_fire"])
        self.enraged = False

    def alive(self) -> bool:
        return self.health > 0

    def update(self, dt: float, player_pos=None) -> list[Bullet]:
        self.age += dt
        self.flash = max(0.0, self.flash - dt)
        if self.pos.y < self.target_y:
            self.pos.y += 92 * dt
        else:
            amp = 220 if self.kind == "final" else 150
            speed = 0.72 if self.kind == "final" else 0.95
            self.pos.x = SCREEN_WIDTH / 2 + math.sin(self.age * speed) * amp
            if self.kind == "final" and self.phase >= 3:
                self.pos.y = self.target_y + math.sin(self.age * 1.4) * 30
        self.pos.x = clamp(self.pos.x, self.radius, SCREEN_WIDTH - self.radius)
        self.rect.center = (int(self.pos.x), int(self.pos.y))
        ratio = self.health / self.max_health
        old_phase = self.phase
        if self.kind == "mini":
            self.phase = 2 if ratio < 0.45 else 1
        else:
            self.phase = 4 if ratio < 0.22 else 3 if ratio < 0.48 else 2 if ratio < 0.72 else 1
        if self.phase != old_phase:
            self.warning_timer = 1.1
            self.warning_kind = "PHASE SHIFT"
        bullets: list[Bullet] = []
        if self.warning_timer > 0:
            self.warning_timer -= dt
            return bullets
        self.attack_timer -= dt
        if self.attack_timer <= 0 and self.pos.y >= self.target_y - 2:
            bullets.extend(self._attack(player_pos))
            interval = (0.95 if self.kind == "final" else 1.15) * self.diff_fire
            interval *= max(0.58, 1.0 - self.phase * 0.08)
            self.attack_timer = interval
        return bullets

    def _attack(self, player_pos=None) -> list[Bullet]:
        bullets: list[Bullet] = []
        origin = pygame.Vector2(self.pos.x, self.pos.y + self.radius * 0.65)
        if self.kind == "mini":
            if self.phase == 1:
                for angle in (-24, 0, 24):
                    vel = pygame.Vector2(0, 350).rotate(angle)
                    bullets.append(Bullet(origin, vel, self.damage, "enemy", ORANGE, 7))
            else:
                for vx in (-210, -95, 0, 95, 210):
                    bullets.append(Bullet(origin, (vx, 395), self.damage, "enemy", RED, 7))
        else:
            pattern = (self.phase + int(self.age * 2)) % 4
            if pattern == 0:
                for angle in range(-60, 61, 20):
                    vel = pygame.Vector2(0, 360 + self.phase * 20).rotate(angle)
                    bullets.append(Bullet(origin, vel, self.damage, "enemy", PURPLE, 7))
            elif pattern == 1:
                for side in (-1, 1):
                    start = self.pos.x + side * 55
                    for i in range(5):
                        bullets.append(Bullet((start, self.pos.y + 40), (side * (80 + i * 22), 330 + i * 35), self.damage, "enemy", RED, 6))
            elif pattern == 2 and player_pos is not None:
                direction = pygame.Vector2(player_pos) - origin
                if direction.length_squared() <= 0:
                    direction = pygame.Vector2(0, 1)
                else:
                    direction = direction.normalize()
                for angle in (-12, 0, 12):
                    bullets.append(Bullet(origin, direction.rotate(angle) * (430 + self.phase * 20), self.damage + 4, "enemy", YELLOW, 7))
            else:
                for angle in range(0, 360, 30):
                    vel = pygame.Vector2(0, 305 + self.phase * 15).rotate(angle)
                    if vel.y > -80:
                        bullets.append(Bullet(origin, vel, self.damage, "enemy", PURPLE, 5))
        return bullets

    def damage_hit(self, amount: int) -> bool:
        self.flash = 0.10
        self.health -= amount
        if self.health <= 0:
            self.kill()
            return True
        return False

    def draw(self, surface: pygame.Surface, offset=(0, 0)) -> None:
        x, y = int(self.pos.x + offset[0]), int(self.pos.y + offset[1])
        if self.kind == "final":
            base = (130, 70, 210) if self.flash <= 0 else (255, 255, 255)
            accent = (255, 80, 150)
            pts = [(x, y - 78), (x + 83, y - 23), (x + 58, y + 66), (x, y + 38), (x - 58, y + 66), (x - 83, y - 23)]
            core_r = 21 + int(math.sin(self.age * 6) * 4)
        else:
            base = (235, 92, 84) if self.flash <= 0 else (255, 255, 255)
            accent = (255, 205, 75)
            pts = [(x, y - 55), (x + 62, y - 10), (x + 42, y + 48), (x, y + 30), (x - 42, y + 48), (x - 62, y - 10)]
            core_r = 15 + int(math.sin(self.age * 7) * 3)
        pygame.draw.polygon(surface, (28, 24, 42), [(px + 5, py + 5) for px, py in pts])
        pygame.draw.polygon(surface, base, pts)
        pygame.draw.polygon(surface, (245, 245, 255), pts, 3)
        pygame.draw.circle(surface, accent, (x, y), core_r)
        pygame.draw.circle(surface, (255, 245, 205), (x, y), max(4, core_r // 2))
        if self.warning_timer > 0:
            warning_rect = pygame.Rect(x - self.radius - 18, y - self.radius - 18, (self.radius + 18) * 2, (self.radius + 18) * 2)
            pygame.draw.ellipse(surface, RED, warning_rect, 4)
