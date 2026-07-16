"""Player ship, weapon progression, and combat stats."""
from __future__ import annotations

import math
from typing import Iterable

import pygame

from .bullets import Bullet
from .config import BLUE, CYAN, GREEN, PLAYER_BASE, PURPLE, RED, SCREEN_HEIGHT, SCREEN_WIDTH, YELLOW
from .utils import clamp, normalized


class Player(pygame.sprite.Sprite):
    def __init__(self, upgrades: dict[str, int], difficulty: str = "Normal"):
        super().__init__()
        self.upgrades = upgrades
        self.difficulty = difficulty
        self.max_health = PLAYER_BASE["max_health"] + upgrades.get("health", 0) * 20
        self.max_shield = PLAYER_BASE["max_shield"] + upgrades.get("shield", 0) * 18
        self.speed = PLAYER_BASE["speed"] * (1 + upgrades.get("speed", 0) * 0.07)
        self.fire_delay = max(0.09, PLAYER_BASE["fire_delay"] - upgrades.get("fire_rate", 0) * 0.025)
        self.base_damage = PLAYER_BASE["bullet_damage"] + upgrades.get("weapon_power", 0) * 4
        self.max_bombs = PLAYER_BASE["bombs"] + upgrades.get("bombs", 0)
        self.health = self.max_health
        self.shield = self.max_shield
        self.lives = 3
        self.bombs = self.max_bombs
        self.weapon_level = 1
        self.score_multiplier = 1.0 + upgrades.get("score", 0) * 0.1
        self.pos = pygame.Vector2(SCREEN_WIDTH / 2, SCREEN_HEIGHT - 86)
        self.vel = pygame.Vector2()
        self.radius = 19
        self.rect = pygame.Rect(0, 0, 42, 52)
        self.rect.center = self.pos
        self.hit_radius = 17
        self.fire_timer = 0.0
        self.invulnerable = 2.0
        self.rapid_timer = 0.0
        self.invincible_timer = 0.0
        self.flash_timer = 0.0
        self.alive = True
        self.engine_phase = 0.0

    def update(self, dt: float, keys: Iterable[bool]) -> None:
        self.fire_timer = max(0.0, self.fire_timer - dt)
        self.invulnerable = max(0.0, self.invulnerable - dt)
        self.rapid_timer = max(0.0, self.rapid_timer - dt)
        self.invincible_timer = max(0.0, self.invincible_timer - dt)
        self.flash_timer = max(0.0, self.flash_timer - dt)
        self.engine_phase += dt
        move = pygame.Vector2(0, 0)
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            move.x -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            move.x += 1
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            move.y -= 1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            move.y += 1
        self.vel = normalized(move) * self.speed
        self.pos += self.vel * dt
        self.pos.x = clamp(self.pos.x, 28, SCREEN_WIDTH - 28)
        self.pos.y = clamp(self.pos.y, 80, SCREEN_HEIGHT - 38)
        self.rect.center = (int(self.pos.x), int(self.pos.y))
        if self.shield < self.max_shield:
            self.shield = min(self.max_shield, self.shield + 4.5 * dt)

    def can_shoot(self) -> bool:
        return self.fire_timer <= 0.0 and self.alive

    def shoot(self) -> list[Bullet]:
        if not self.can_shoot():
            return []
        delay = self.fire_delay * (0.48 if self.rapid_timer > 0 else 1.0)
        self.fire_timer = delay
        bullets: list[Bullet] = []
        level = self.weapon_level
        damage = self.base_damage + (level - 1) * 3
        origin = pygame.Vector2(self.pos.x, self.pos.y - 28)
        if level == 1:
            bullets.append(Bullet(origin, (0, -720), damage, "player", CYAN, 5))
        elif level == 2:
            bullets.extend([
                Bullet(origin + (-8, 0), (-95, -700), damage, "player", CYAN, 5),
                Bullet(origin + (8, 0), (95, -700), damage, "player", CYAN, 5),
            ])
        elif level == 3:
            bullets.extend([
                Bullet(origin, (0, -760), damage + 2, "player", YELLOW, 5),
                Bullet(origin + (-13, 5), (-150, -690), damage, "player", CYAN, 5),
                Bullet(origin + (13, 5), (150, -690), damage, "player", CYAN, 5),
            ])
        elif level == 4:
            bullets.extend([
                Bullet(origin + (-7, 0), (0, -760), damage + 3, "player", YELLOW, 5),
                Bullet(origin + (7, 0), (0, -760), damage + 3, "player", YELLOW, 5),
                Bullet(origin + (-17, 7), (-170, -690), damage, "player", CYAN, 4),
                Bullet(origin + (17, 7), (170, -690), damage, "player", CYAN, 4),
            ])
        else:
            bullets.extend([
                Bullet(origin, (0, -820), damage + 13, "player", PURPLE, 8, pierce=2),
                Bullet(origin + (-15, 6), (-120, -735), damage + 2, "player", YELLOW, 5),
                Bullet(origin + (15, 6), (120, -735), damage + 2, "player", YELLOW, 5),
                Bullet(origin + (-25, 11), (-235, -680), damage, "player", CYAN, 4),
                Bullet(origin + (25, 11), (235, -680), damage, "player", CYAN, 4),
            ])
        return bullets

    def use_bomb(self) -> bool:
        if self.bombs <= 0 or not self.alive:
            return False
        self.bombs -= 1
        return True

    def apply_powerup(self, kind: str) -> str:
        if kind == "health":
            self.health = min(self.max_health, self.health + 45)
            return "+Hull"
        if kind == "shield":
            self.shield = min(self.max_shield, self.shield + 50)
            return "+Shield"
        if kind == "weapon":
            self.weapon_level = min(5, self.weapon_level + 1)
            return f"Weapon Lv {self.weapon_level}"
        if kind == "rapid":
            self.rapid_timer = 8.0
            return "Overclock"
        if kind == "invincible":
            self.invincible_timer = 5.5
            self.invulnerable = max(self.invulnerable, 5.5)
            return "Phase Core"
        if kind == "bomb":
            self.bombs = min(self.max_bombs, self.bombs + 1)
            return "+Bomb"
        if kind == "score":
            return "+Score"
        return "Power Up"

    def damage(self, amount: int) -> bool:
        if self.invulnerable > 0 or self.invincible_timer > 0 or not self.alive:
            return False
        self.flash_timer = 0.16
        self.invulnerable = 1.1
        leftover = amount
        if self.shield > 0:
            absorbed = min(self.shield, leftover)
            self.shield -= absorbed
            leftover -= absorbed
        if leftover > 0:
            self.health -= leftover
        return self.health <= 0

    def respawn(self) -> bool:
        self.lives -= 1
        if self.lives < 0:
            self.alive = False
            return False
        self.health = max(45, int(self.max_health * 0.65))
        self.shield = int(self.max_shield * 0.55)
        self.pos = pygame.Vector2(SCREEN_WIDTH / 2, SCREEN_HEIGHT - 86)
        self.invulnerable = 2.6
        self.flash_timer = 0
        self.rect.center = self.pos
        return True

    def draw(self, surface: pygame.Surface, offset=(0, 0)) -> None:
        if not self.alive:
            return
        if self.invulnerable > 0 and int(self.invulnerable * 12) % 2 == 0:
            return
        ox, oy = offset
        x, y = int(self.pos.x + ox), int(self.pos.y + oy)
        body = (60, 170, 255) if self.flash_timer <= 0 else (255, 255, 255)
        wing = (45, 90, 170)
        cockpit = (245, 250, 255)
        points = [(x, y - 27), (x + 18, y + 20), (x, y + 12), (x - 18, y + 20)]
        pygame.draw.polygon(surface, wing, [(x - 19, y + 12), (x - 34, y + 28), (x - 8, y + 22)])
        pygame.draw.polygon(surface, wing, [(x + 19, y + 12), (x + 34, y + 28), (x + 8, y + 22)])
        pygame.draw.polygon(surface, body, points)
        pygame.draw.polygon(surface, (235, 245, 255), points, 2)
        pygame.draw.circle(surface, cockpit, (x, y - 6), 6)
        flame = 12 + int(math.sin(self.engine_phase * 24) * 4)
        pygame.draw.polygon(surface, (255, 190, 70), [(x - 7, y + 21), (x + 7, y + 21), (x, y + 21 + flame)])
        pygame.draw.polygon(surface, (70, 220, 255), [(x - 4, y + 21), (x + 4, y + 21), (x, y + 18 + flame // 2)])
        if self.invincible_timer > 0:
            pygame.draw.circle(surface, PURPLE, (x, y), 32, 2)
        elif self.shield > 4:
            alpha = int(70 + 50 * math.sin(self.engine_phase * 5))
            temp = pygame.Surface((80, 80), pygame.SRCALPHA)
            pygame.draw.circle(temp, (*BLUE, alpha), (40, 40), 31, 2)
            surface.blit(temp, (x - 40, y - 40))
