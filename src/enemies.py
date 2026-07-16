"""Enemy ships and movement/attack patterns."""
from __future__ import annotations

import math
import random

import pygame

from .bullets import Bullet
from .config import DIFFICULTIES, ORANGE, PURPLE, RED, SCREEN_HEIGHT, SCREEN_WIDTH, YELLOW
from .utils import clamp

ENEMY_STATS = {
    "drone": {"hp": 34, "speed": 90, "damage": 18, "score": 80, "radius": 17, "color": (255, 105, 100), "shoot": 0.0},
    "scout": {"hp": 24, "speed": 175, "damage": 15, "score": 110, "radius": 14, "color": (255, 210, 90), "shoot": 0.0},
    "tank": {"hp": 95, "speed": 62, "damage": 28, "score": 230, "radius": 26, "color": (255, 130, 70), "shoot": 2.5},
    "shooter": {"hp": 45, "speed": 72, "damage": 19, "score": 150, "radius": 18, "color": (255, 80, 160), "shoot": 1.55},
    "zigzag": {"hp": 42, "speed": 115, "damage": 19, "score": 160, "radius": 17, "color": (120, 255, 190), "shoot": 0.0},
    "shielded": {"hp": 62, "speed": 66, "damage": 20, "score": 190, "radius": 20, "color": (80, 170, 255), "shoot": 2.1},
    "kamikaze": {"hp": 38, "speed": 150, "damage": 32, "score": 165, "radius": 16, "color": (255, 70, 70), "shoot": 0.0},
    "elite": {"hp": 135, "speed": 100, "damage": 30, "score": 360, "radius": 25, "color": (190, 120, 255), "shoot": 1.15},
}


class Enemy(pygame.sprite.Sprite):
    def __init__(self, kind: str, pos, level: int, difficulty: str = "Normal"):
        super().__init__()
        self.kind = kind
        self.level = level
        self.stats = ENEMY_STATS[kind]
        diff = DIFFICULTIES.get(difficulty, DIFFICULTIES["Normal"])
        self.max_health = int(self.stats["hp"] * (1 + level * 0.055) * diff["enemy_hp"])
        self.health = self.max_health
        self.damage = int(self.stats["damage"] * diff["enemy_damage"])
        self.score = int(self.stats["score"] * (1 + level * 0.035))
        self.pos = pygame.Vector2(pos)
        self.spawn_x = self.pos.x
        self.radius = int(self.stats["radius"])
        self.hit_radius = self.radius
        self.rect = pygame.Rect(0, 0, self.radius * 2, self.radius * 2)
        self.rect.center = self.pos
        self.age = 0.0
        self.flash = 0.0
        self.shoot_timer = random.uniform(0.45, 1.6)
        self.shoot_interval = float(self.stats["shoot"]) * float(diff["enemy_fire"])
        self.target_y = random.randint(120, 265)
        self.entry_done = False
        self.value = self.score
        self.shield = 28 + level * 2 if kind == "shielded" else 0
        self.phase = random.random() * math.tau

    def update(self, dt: float, player_pos=None) -> list[Bullet]:
        self.age += dt
        self.flash = max(0.0, self.flash - dt)
        speed = float(self.stats["speed"]) * (1 + self.level * 0.018)
        if not self.entry_done:
            self.pos.y += speed * dt
            if self.pos.y >= self.target_y:
                self.entry_done = True
        else:
            if self.kind == "drone":
                self.pos.y += 24 * dt
                self.pos.x += math.sin(self.age * 2.3 + self.phase) * 34 * dt
            elif self.kind == "scout":
                self.pos.y += speed * 0.55 * dt
                self.pos.x += math.sin(self.age * 5 + self.phase) * 95 * dt
            elif self.kind == "tank":
                self.pos.y += 18 * dt
                self.pos.x += math.sin(self.age * 1.15 + self.phase) * 24 * dt
            elif self.kind == "shooter":
                self.pos.x += math.sin(self.age * 1.8 + self.phase) * 60 * dt
                self.pos.y += math.sin(self.age * 1.1) * 14 * dt
            elif self.kind == "zigzag":
                self.pos.x = self.spawn_x + math.sin(self.age * 3.5 + self.phase) * 120
                self.pos.y += 32 * dt
            elif self.kind == "shielded":
                self.pos.x += math.sin(self.age * 1.5 + self.phase) * 40 * dt
                self.pos.y += 16 * dt
            elif self.kind == "kamikaze":
                if player_pos is not None:
                    target = pygame.Vector2(player_pos)
                    direction = target - self.pos
                    if direction.length_squared() > 0:
                        self.pos += direction.normalize() * speed * 1.25 * dt
                else:
                    self.pos.y += speed * dt
            elif self.kind == "elite":
                self.pos.x += math.sin(self.age * 2.4 + self.phase) * 88 * dt
                self.pos.y += math.sin(self.age * 1.2) * 22 * dt
        self.pos.x = clamp(self.pos.x, self.radius + 8, SCREEN_WIDTH - self.radius - 8)
        self.rect.center = (int(self.pos.x), int(self.pos.y))
        if self.pos.y > SCREEN_HEIGHT + 80:
            self.kill()
        bullets: list[Bullet] = []
        if self.shoot_interval > 0 and self.entry_done:
            self.shoot_timer -= dt
            if self.shoot_timer <= 0:
                self.shoot_timer = self.shoot_interval + random.uniform(-0.2, 0.35)
                bullets.extend(self.shoot(player_pos))
        return bullets

    def shoot(self, player_pos=None) -> list[Bullet]:
        origin = pygame.Vector2(self.pos.x, self.pos.y + self.radius)
        bullets: list[Bullet] = []
        if self.kind in ("tank", "shielded"):
            bullets.append(Bullet(origin, (0, 260 + self.level * 10), self.damage, "enemy", ORANGE, 6))
        elif self.kind == "shooter":
            direction = pygame.Vector2(0, 1)
            if player_pos is not None:
                delta = pygame.Vector2(player_pos) - origin
                if delta.length_squared() > 0:
                    direction = delta.normalize()
            bullets.append(Bullet(origin, direction * (285 + self.level * 8), self.damage, "enemy", RED, 5))
        elif self.kind == "elite":
            for vx in (-140, 0, 140):
                bullets.append(Bullet(origin, (vx, 330 + self.level * 8), self.damage, "enemy", PURPLE, 6))
        return bullets

    def damage_hit(self, amount: int) -> bool:
        self.flash = 0.08
        if self.shield > 0:
            absorbed = min(self.shield, amount)
            self.shield -= absorbed
            amount -= absorbed
        if amount > 0:
            self.health -= amount
        return self.health <= 0

    def draw(self, surface: pygame.Surface, offset=(0, 0)) -> None:
        x, y = int(self.pos.x + offset[0]), int(self.pos.y + offset[1])
        color = self.stats["color"] if self.flash <= 0 else (255, 255, 255)
        dark = (35, 38, 58)
        if self.kind == "scout":
            pts = [(x, y + 18), (x - 16, y - 12), (x, y - 5), (x + 16, y - 12)]
        elif self.kind == "tank":
            pts = [(x - 25, y - 18), (x + 25, y - 18), (x + 27, y + 12), (x, y + 26), (x - 27, y + 12)]
        elif self.kind == "zigzag":
            pts = [(x, y - 20), (x + 20, y), (x + 7, y + 18), (x - 20, y), (x - 7, y + 18)]
        elif self.kind == "kamikaze":
            pts = [(x, y + 24), (x - 17, y - 15), (x, y - 5), (x + 17, y - 15)]
        elif self.kind == "elite":
            pts = [(x, y - 30), (x + 30, y - 6), (x + 18, y + 25), (x, y + 14), (x - 18, y + 25), (x - 30, y - 6)]
        else:
            pts = [(x, y - 20), (x + 21, y + 8), (x + 9, y + 22), (x - 9, y + 22), (x - 21, y + 8)]
        pygame.draw.polygon(surface, dark, [(px + 3, py + 3) for px, py in pts])
        pygame.draw.polygon(surface, color, pts)
        pygame.draw.polygon(surface, (245, 245, 255), pts, 2)
        if self.kind == "shielded" and self.shield > 0:
            pygame.draw.circle(surface, (85, 205, 255), (x, y), self.radius + 7, 2)
        if self.health < self.max_health:
            bar = pygame.Rect(x - self.radius, y - self.radius - 12, self.radius * 2, 5)
            pygame.draw.rect(surface, (42, 43, 60), bar)
            fill = bar.copy()
            fill.width = int(bar.width * max(0, self.health / self.max_health))
            pygame.draw.rect(surface, YELLOW, fill)
