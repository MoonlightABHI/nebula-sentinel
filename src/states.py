"""Game states: menus, campaign flow, gameplay, upgrades, and endings."""
from __future__ import annotations

import math
import random
from typing import Optional

import pygame

from .bosses import Boss
from .bullets import Bullet
from .config import (
    BLUE,
    CYAN,
    DIFFICULTIES,
    GREEN,
    GREY,
    ORANGE,
    POWERUP_COLORS,
    PURPLE,
    RED,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    UPGRADE_DEFS,
    WHITE,
    YELLOW,
)
from .enemies import Enemy
from .hazards import Asteroid
from .levels import LEVELS, Wave, get_level
from .particles import ParticleSystem
from .player import Player
from .powerups import PowerUp
from .ui import Button, draw_controls_hint, draw_hud, draw_multiline, draw_panel
from .utils import clamp, draw_bar, draw_text


class Starfield:
    def __init__(self):
        self.stars = []
        for _ in range(150):
            self.stars.append([random.randrange(SCREEN_WIDTH), random.randrange(SCREEN_HEIGHT), random.uniform(25, 165), random.choice([1, 1, 2])])
        self.palette = ((8, 10, 24), (18, 24, 48))

    def set_palette(self, palette) -> None:
        self.palette = palette

    def update(self, dt: float, speed_scale: float = 1.0) -> None:
        for star in self.stars:
            star[1] += star[2] * speed_scale * dt
            if star[1] > SCREEN_HEIGHT:
                star[0] = random.randrange(SCREEN_WIDTH)
                star[1] = -4
                star[2] = random.uniform(25, 165)
                star[3] = random.choice([1, 1, 2])

    def draw(self, surface: pygame.Surface) -> None:
        top, bottom = self.palette
        for y in range(0, SCREEN_HEIGHT, 4):
            t = y / SCREEN_HEIGHT
            color = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
            pygame.draw.rect(surface, color, (0, y, SCREEN_WIDTH, 4))
        for x, y, speed, size in self.stars:
            brightness = int(clamp(95 + speed, 110, 255))
            pygame.draw.circle(surface, (brightness, brightness, brightness), (int(x), int(y)), int(size))


class State:
    def __init__(self, game):
        self.game = game

    def enter(self) -> None:
        pass

    def handle_event(self, event: pygame.event.Event) -> None:
        pass

    def update(self, dt: float) -> None:
        pass

    def draw(self, surface: pygame.Surface) -> None:
        pass


class MenuState(State):
    title = ""

    def __init__(self, game):
        super().__init__(game)
        self.buttons: list[Button] = []
        self.selected = 0

    def move_selection(self, delta: int) -> None:
        if not self.buttons:
            return
        start = self.selected
        for _ in range(len(self.buttons)):
            self.selected = (self.selected + delta) % len(self.buttons)
            if self.buttons[self.selected].enabled:
                self.game.audio.play("button")
                return
        self.selected = start

    def selected_action(self) -> Optional[str]:
        if not self.buttons:
            return None
        button = self.buttons[self.selected]
        if button.enabled:
            return button.action
        return None

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.move_selection(-1)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.move_selection(1)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                action = self.selected_action()
                if action:
                    self.activate(action)
            elif event.key == pygame.K_ESCAPE:
                self.on_escape()
            elif event.key == pygame.K_m:
                self.game.toggle_mute()
        elif event.type == pygame.MOUSEMOTION:
            for idx, button in enumerate(self.buttons):
                button.update(event.pos)
                if button.hovered:
                    self.selected = idx
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for idx, button in enumerate(self.buttons):
                if button.enabled and button.rect.collidepoint(event.pos):
                    self.selected = idx
                    self.activate(button.action)
                    break

    def activate(self, action: str) -> None:
        raise NotImplementedError

    def on_escape(self) -> None:
        self.game.switch_state("main_menu")

    def update(self, dt: float) -> None:
        self.game.starfield.update(dt, 0.45)
        self.game.audio.update_music(dt, False)

    def draw_base(self, surface: pygame.Surface, subtitle: str = "") -> None:
        self.game.starfield.draw(surface)
        draw_text(surface, self.title, self.game.fonts.title, WHITE, center=(SCREEN_WIDTH // 2, 86))
        if subtitle:
            draw_text(surface, subtitle, self.game.fonts.small, GREY, center=(SCREEN_WIDTH // 2, 136))

    def draw_buttons(self, surface: pygame.Surface) -> None:
        for idx, button in enumerate(self.buttons):
            button.draw(surface, self.game.fonts.medium, idx == self.selected)


class MainMenuState(MenuState):
    title = "NEBULA SENTINEL"

    def enter(self) -> None:
        save = self.game.save.data
        has_progress = save.get("highest_unlocked", 1) > 1 or bool(save.get("completed_levels"))
        x = SCREEN_WIDTH // 2 - 150
        y = 194
        h = 50
        gap = 12
        items = [
            ("Start Game", "start", True),
            ("Continue Game", "continue", has_progress),
            ("Level Select", "level_select", True),
            ("Settings", "settings", True),
            ("Credits", "credits", True),
            ("Quit", "quit", True),
        ]
        self.buttons = [Button(text, pygame.Rect(x, y + i * (h + gap), 300, h), action, enabled) for i, (text, action, enabled) in enumerate(items)]
        self.selected = 0

    def activate(self, action: str) -> None:
        self.game.audio.play("button")
        if action == "start":
            self.game.switch_state("gameplay", level=1)
        elif action == "continue":
            level = int(self.game.save.data.get("last_level", self.game.save.data.get("highest_unlocked", 1)))
            level = min(level, int(self.game.save.data.get("highest_unlocked", 1)))
            self.game.switch_state("gameplay", level=max(1, min(10, level)))
        elif action == "level_select":
            self.game.switch_state("level_select")
        elif action == "settings":
            self.game.switch_state("settings")
        elif action == "credits":
            self.game.switch_state("credits")
        elif action == "quit":
            self.game.running = False

    def on_escape(self) -> None:
        self.game.running = False

    def draw(self, surface: pygame.Surface) -> None:
        self.draw_base(surface, "Arcade campaign shooter - generated art, generated audio, zero asset dependencies")
        self.draw_buttons(surface)
        save = self.game.save.data
        draw_text(surface, f"High Score: {int(save.get('high_score', 0)):,}     Tokens: {int(save.get('currency', 0))}", self.game.fonts.small, YELLOW, center=(SCREEN_WIDTH // 2, 612))
        draw_controls_hint(surface, self.game.fonts)


class LevelSelectState(MenuState):
    title = "LEVEL SELECT"

    def enter(self) -> None:
        self.buttons = []
        unlocked = int(self.game.save.data.get("highest_unlocked", 1))
        start_x = 110
        start_y = 175
        w = 145
        h = 70
        for idx, level in enumerate(LEVELS):
            col = idx % 5
            row = idx // 5
            enabled = level.number <= unlocked
            label = f"{level.number}. {level.title}" if enabled else f"{level.number}. Locked"
            self.buttons.append(Button(label, pygame.Rect(start_x + col * 170, start_y + row * 100, w, h), f"level:{level.number}", enabled))
        self.buttons.append(Button("Back", pygame.Rect(SCREEN_WIDTH // 2 - 90, 505, 180, 48), "back"))
        self.selected = 0

    def activate(self, action: str) -> None:
        self.game.audio.play("button")
        if action.startswith("level:"):
            self.game.switch_state("gameplay", level=int(action.split(":", 1)[1]))
        elif action == "back":
            self.game.switch_state("main_menu")

    def draw(self, surface: pygame.Surface) -> None:
        self.draw_base(surface, "Replay unlocked missions to earn more score and tokens.")
        self.draw_buttons(surface)
        draw_controls_hint(surface, self.game.fonts)


class SettingsState(MenuState):
    title = "SETTINGS"

    def enter(self) -> None:
        self.rows = ["music_volume", "sfx_volume", "muted", "fullscreen", "difficulty", "reset", "back"]
        self.selected = 0
        self.confirm_reset = False
        self.buttons = []

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.move_row(-1)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.move_row(1)
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                self.adjust(-1)
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                self.adjust(1)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.activate_row()
            elif event.key == pygame.K_ESCAPE:
                self.game.switch_state("main_menu")
            elif event.key == pygame.K_m:
                self.game.toggle_mute()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            y0 = 185
            for i, row in enumerate(self.rows):
                if pygame.Rect(235, y0 + i * 58, 490, 44).collidepoint(event.pos):
                    self.selected = i
                    self.activate_row()
                    break

    def move_row(self, delta: int) -> None:
        self.selected = (self.selected + delta) % len(self.rows)
        self.game.audio.play("button")

    def activate_row(self) -> None:
        row = self.rows[self.selected]
        if row in ("music_volume", "sfx_volume", "difficulty"):
            self.adjust(1)
        elif row == "muted":
            self.game.toggle_mute()
        elif row == "fullscreen":
            self.game.toggle_fullscreen()
        elif row == "reset":
            if self.confirm_reset:
                self.game.save.reset()
                self.game.audio.apply_settings(self.game.save.data["settings"])
                self.confirm_reset = False
            else:
                self.confirm_reset = True
                self.game.audio.play("warning")
        elif row == "back":
            self.game.switch_state("main_menu")

    def adjust(self, direction: int) -> None:
        row = self.rows[self.selected]
        settings = self.game.save.data["settings"]
        if row == "music_volume":
            settings[row] = round(clamp(float(settings.get(row, 0.45)) + direction * 0.05, 0, 1), 2)
        elif row == "sfx_volume":
            settings[row] = round(clamp(float(settings.get(row, 0.70)) + direction * 0.05, 0, 1), 2)
        elif row == "difficulty":
            options = list(DIFFICULTIES.keys())
            idx = options.index(settings.get("difficulty", "Normal"))
            settings["difficulty"] = options[(idx + direction) % len(options)]
        else:
            return
        self.game.save.save()
        self.game.audio.apply_settings(settings)
        self.game.audio.play("button")

    def update(self, dt: float) -> None:
        self.game.starfield.update(dt, 0.4)
        self.game.audio.update_music(dt, False)

    def draw(self, surface: pygame.Surface) -> None:
        self.draw_base(surface, "Settings persist in your local save file.")
        panel = pygame.Rect(205, 155, 550, 430)
        draw_panel(surface, panel, None, self.game.fonts)
        settings = self.game.save.data["settings"]
        labels = {
            "music_volume": f"Music Volume: {int(float(settings.get('music_volume', 0.45)) * 100)}%",
            "sfx_volume": f"SFX Volume: {int(float(settings.get('sfx_volume', 0.7)) * 100)}%",
            "muted": f"Mute: {'On' if settings.get('muted') else 'Off'}",
            "fullscreen": f"Fullscreen: {'On' if settings.get('fullscreen') else 'Off'}",
            "difficulty": f"Difficulty: {settings.get('difficulty', 'Normal')}",
            "reset": "Confirm Reset Save" if self.confirm_reset else "Reset Save",
            "back": "Back",
        }
        y0 = 185
        for i, row in enumerate(self.rows):
            rect = pygame.Rect(235, y0 + i * 58, 490, 44)
            selected = i == self.selected
            pygame.draw.rect(surface, (32, 42, 75) if selected else (22, 28, 52), rect, border_radius=9)
            pygame.draw.rect(surface, CYAN if selected else (70, 80, 112), rect, 2, border_radius=9)
            color = RED if row == "reset" and self.confirm_reset else WHITE
            draw_text(surface, labels[row], self.game.fonts.medium, color, center=rect.center)
        draw_text(surface, "Use Left/Right to adjust sliders and difficulty.", self.game.fonts.tiny, GREY, center=(SCREEN_WIDTH // 2, 622))


class CreditsState(MenuState):
    title = "CREDITS"

    def enter(self) -> None:
        self.buttons = [Button("Back", pygame.Rect(SCREEN_WIDTH // 2 - 90, 570, 180, 48), "back")]
        self.selected = 0

    def activate(self, action: str) -> None:
        self.game.audio.play("button")
        self.game.switch_state("main_menu")

    def draw(self, surface: pygame.Surface) -> None:
        self.draw_base(surface)
        panel = pygame.Rect(160, 165, 640, 360)
        draw_panel(surface, panel, None, self.game.fonts)
        lines = [
            "Nebula Sentinel",
            "Design, code, systems, procedural art, and procedural sound by OpenAI ChatGPT.",
            "Built with Python and Pygame.",
            "No external art, music, or paid assets are required.",
            "Special thanks to classic arcade shooters and every pilot who keeps dodging.",
        ]
        y = 200
        draw_text(surface, lines[0], self.game.fonts.big, YELLOW, center=(SCREEN_WIDTH // 2, y)); y += 64
        for line in lines[1:]:
            y = draw_multiline(surface, line, self.game.fonts.small, WHITE, 210, y, 55, 8) + 10
        self.draw_buttons(surface)


class IntroState(State):
    def __init__(self, game, level: int):
        super().__init__(game)
        self.level_number = level
        self.level = get_level(level)
        self.timer = 0.0

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
            self.game.switch_state("gameplay_live", level=self.level_number)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            self.game.switch_state("gameplay_live", level=self.level_number)

    def update(self, dt: float) -> None:
        self.timer += dt
        self.game.starfield.set_palette(self.level.palette)
        self.game.starfield.update(dt, 0.75)
        self.game.audio.update_music(dt, False)
        if self.timer > 5.2:
            self.game.switch_state("gameplay_live", level=self.level_number)

    def draw(self, surface: pygame.Surface) -> None:
        self.game.starfield.draw(surface)
        draw_text(surface, f"LEVEL {self.level.number}", self.game.fonts.big, CYAN, center=(SCREEN_WIDTH // 2, 175))
        draw_text(surface, self.level.title.upper(), self.game.fonts.title, WHITE, center=(SCREEN_WIDTH // 2, 245))
        y = 325
        y = draw_multiline(surface, self.level.intro, self.game.fonts.medium, GREY, 180, y, 58, 8)
        if self.level.hazard_text:
            y += 20
            draw_multiline(surface, self.level.hazard_text, self.game.fonts.small, ORANGE, 180, y, 65, 6)
        draw_text(surface, "Press Enter or Space to launch", self.game.fonts.small, YELLOW, center=(SCREEN_WIDTH // 2, 620))


class GameplayState(State):
    def __init__(self, game, level: int):
        super().__init__(game)
        self.level_number = level
        self.level = get_level(level)
        self.player = Player(self.game.save.data.get("upgrades", {}), self.game.save.data["settings"].get("difficulty", "Normal"))
        self.player_bullets = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.powerups = pygame.sprite.Group()
        self.asteroids = pygame.sprite.Group()
        self.boss: Boss | None = None
        self.particles = ParticleSystem()
        self.level_time = 0.0
        self.wave_index = 0
        self.spawn_queue: list[tuple[float, str, tuple[float, float]]] = []
        self.score = 0
        self.tokens_earned = 0
        self.message = ""
        self.message_timer = 0.0
        self.paused = False
        self.screen_shake = 0.0
        self.asteroid_timer = max(0.4, self.level.asteroid_rate) if self.level.asteroid_rate else 9999.0
        self.boss_spawned = False
        self.completed = False
        self.shot_down = 0

    def enter(self) -> None:
        self.game.starfield.set_palette(self.level.palette)
        self.show_message("Mission Start", 1.4)

    def show_message(self, text: str, duration: float = 1.2) -> None:
        self.message = text
        self.message_timer = duration

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_p):
                self.paused = not self.paused
                self.game.audio.play("button")
            elif event.key == pygame.K_m:
                self.game.toggle_mute()
            elif event.key == pygame.K_b and not self.paused:
                self.trigger_bomb()
            elif self.paused and event.key == pygame.K_r:
                self.game.switch_state("gameplay", level=self.level_number)
            elif self.paused and event.key == pygame.K_q:
                self.game.switch_state("main_menu")
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.paused:
            self.paused = False

    def trigger_bomb(self) -> None:
        if self.player.use_bomb():
            self.game.audio.play("bomb")
            self.screen_shake = max(self.screen_shake, 0.55)
            self.particles.ring(self.player.pos, CYAN, 54)
            for bullet in list(self.enemy_bullets):
                bullet.kill()
            for enemy in list(self.enemies):
                if enemy.damage_hit(120 + self.level_number * 8):
                    self.destroy_enemy(enemy, enemy.pos)
            for asteroid in list(self.asteroids):
                if asteroid.damage_hit(160):
                    self.destroy_asteroid(asteroid)
            if self.boss and self.boss.alive():
                self.boss.damage_hit(135)
        else:
            self.show_message("No bombs ready", 0.8)

    def update(self, dt: float) -> None:
        if self.paused:
            self.game.audio.update_music(dt, False)
            return
        self.level_time += dt
        self.game.starfield.update(dt, 1.5)
        self.game.audio.update_music(dt, self.boss is not None)
        keys = pygame.key.get_pressed()
        self.player.update(dt, keys)
        if keys[pygame.K_SPACE] or pygame.mouse.get_pressed(num_buttons=3)[0]:
            bullets = self.player.shoot()
            if bullets:
                self.game.audio.play("shoot")
                for bullet in bullets:
                    self.player_bullets.add(bullet)
        if random.random() < 0.82:
            self.particles.trail((self.player.pos.x, self.player.pos.y + 26), (70, 210, 255))
        self._spawn_waves()
        self._spawn_asteroids(dt)
        self._update_groups(dt)
        self._collisions()
        self.particles.update(dt)
        self.message_timer = max(0.0, self.message_timer - dt)
        self.screen_shake = max(0.0, self.screen_shake - dt)
        self._check_completion()

    def _spawn_waves(self) -> None:
        while self.wave_index < len(self.level.waves) and self.level_time >= self.level.waves[self.wave_index].at:
            self._queue_wave(self.level.waves[self.wave_index])
            self.wave_index += 1
        ready = [item for item in self.spawn_queue if item[0] <= self.level_time]
        self.spawn_queue = [item for item in self.spawn_queue if item[0] > self.level_time]
        for _, kind, pos in ready:
            self.enemies.add(Enemy(kind, pos, self.level_number, self.game.save.data["settings"].get("difficulty", "Normal")))

    def _queue_wave(self, wave: Wave) -> None:
        count = max(1, wave.count)
        for i in range(count):
            if count == 1:
                x = (wave.x_start + wave.x_end) / 2
            else:
                frac = i / (count - 1)
                x = wave.x_start + (wave.x_end - wave.x_start) * frac
            if wave.formation == "vee":
                y = wave.y - abs(i - count / 2) * 20
            else:
                y = wave.y - (i % 3) * 14
            self.spawn_queue.append((self.level_time + i * wave.interval, wave.enemy, (x, y)))
        self.show_message(f"Incoming {wave.enemy.title()} Wave", 0.9)

    def _spawn_asteroids(self, dt: float) -> None:
        if self.level.asteroid_rate <= 0:
            return
        self.asteroid_timer -= dt
        if self.asteroid_timer <= 0:
            self.asteroid_timer = random.uniform(max(0.35, self.level.asteroid_rate * 0.62), self.level.asteroid_rate * 1.35)
            self.asteroids.add(Asteroid(self.level_number))

    def _update_groups(self, dt: float) -> None:
        self.player_bullets.update(dt)
        self.enemy_bullets.update(dt)
        self.powerups.update(dt)
        self.asteroids.update(dt)
        for enemy in list(self.enemies):
            bullets = enemy.update(dt, self.player.pos)
            for bullet in bullets:
                self.enemy_bullets.add(bullet)
        if self.boss and self.boss.alive():
            before_warning = self.boss.warning_timer
            bullets = self.boss.update(dt, self.player.pos)
            if self.boss.warning_timer > 0 and before_warning <= 0:
                self.game.audio.play("warning")
                self.screen_shake = max(self.screen_shake, 0.20)
            for bullet in bullets:
                self.enemy_bullets.add(bullet)

    def _circle_hit(self, a, b) -> bool:
        return pygame.Vector2(a.pos).distance_squared_to(b.pos) <= (a.hit_radius + b.hit_radius) ** 2

    def _collisions(self) -> None:
        for bullet in list(self.player_bullets):
            hit_any = False
            for enemy in list(self.enemies):
                if self._circle_hit(bullet, enemy):
                    hit_any = True
                    if enemy.damage_hit(bullet.damage):
                        self.destroy_enemy(enemy, bullet.pos)
                    else:
                        self.particles.emit(bullet.pos, 4, YELLOW, 110, 0.20, 2.5)
                        self.game.audio.play("hit")
                    bullet.consume_hit()
                    break
            if not bullet.alive():
                continue
            if self.boss and self.boss.alive() and self._circle_hit(bullet, self.boss):
                hit_any = True
                if self.boss.damage_hit(bullet.damage):
                    self.destroy_boss()
                else:
                    self.particles.emit(bullet.pos, 6, PURPLE if self.boss.kind == "final" else ORANGE, 150, 0.25, 3)
                    self.game.audio.play("hit")
                bullet.consume_hit()
            if not bullet.alive():
                continue
            for asteroid in list(self.asteroids):
                if self._circle_hit(bullet, asteroid):
                    hit_any = True
                    if asteroid.damage_hit(bullet.damage):
                        self.destroy_asteroid(asteroid)
                    else:
                        self.particles.emit(bullet.pos, 5, (180, 155, 125), 100, 0.25, 2)
                    bullet.consume_hit()
                    break
        for bullet in list(self.enemy_bullets):
            if self._circle_hit(bullet, self.player):
                bullet.kill()
                self.hurt_player(bullet.damage)
        for enemy in list(self.enemies):
            if self._circle_hit(enemy, self.player):
                self.destroy_enemy(enemy, enemy.pos, award=False)
                self.hurt_player(enemy.damage)
        for asteroid in list(self.asteroids):
            if self._circle_hit(asteroid, self.player):
                self.destroy_asteroid(asteroid, award=False)
                self.hurt_player(asteroid.damage)
        for power in list(self.powerups):
            if self._circle_hit(power, self.player):
                power.kill()
                label = self.player.apply_powerup(power.kind)
                if power.kind == "score":
                    self.add_score(650)
                    self.tokens_earned += 1
                self.particles.ring(power.pos, POWERUP_COLORS.get(power.kind, WHITE), 24)
                self.game.audio.play("power")
                self.show_message(label, 0.9)

    def add_score(self, amount: int) -> None:
        self.score += int(amount * self.player.score_multiplier)

    def destroy_enemy(self, enemy, pos, award: bool = True) -> None:
        if enemy.alive():
            enemy.kill()
        self.particles.explosion(pos, enemy.stats.get("color", ORANGE), large=enemy.kind in ("tank", "elite"))
        self.game.audio.play("explosion")
        self.screen_shake = max(self.screen_shake, 0.15 if enemy.kind not in ("tank", "elite") else 0.28)
        if award:
            self.shot_down += 1
            self.add_score(enemy.value)
            if random.random() < self._drop_chance(enemy.kind):
                self.powerups.add(PowerUp(self._random_powerup(enemy.kind), enemy.pos))

    def destroy_asteroid(self, asteroid, award: bool = True) -> None:
        if asteroid.alive():
            asteroid.kill()
        self.particles.explosion(asteroid.pos, (175, 145, 115), large=asteroid.radius > 28)
        self.game.audio.play("explosion")
        self.screen_shake = max(self.screen_shake, 0.18)
        if award:
            self.add_score(asteroid.value)
            if random.random() < 0.08:
                self.powerups.add(PowerUp(random.choice(["shield", "score", "bomb"]), asteroid.pos))

    def destroy_boss(self) -> None:
        if not self.boss:
            return
        pos = pygame.Vector2(self.boss.pos)
        value = self.boss.value
        kind = self.boss.kind
        self.particles.explosion(pos, PURPLE if kind == "final" else ORANGE, large=True)
        self.particles.ring(pos, YELLOW, 72)
        self.game.audio.play("explosion")
        self.screen_shake = 0.75
        self.add_score(value)
        self.tokens_earned += 4 if kind == "mini" else 9
        self.boss = None
        self.show_message("Boss Destroyed", 1.5)

    def _drop_chance(self, kind: str) -> float:
        base = 0.10
        if kind in ("tank", "elite", "shielded"):
            base += 0.08
        if self.player.health < self.player.max_health * 0.35:
            base += 0.06
        return base

    def _random_powerup(self, kind: str) -> str:
        choices = ["health", "shield", "weapon", "score", "rapid", "invincible", "bomb"]
        weights = [14, 16, 13, 12, 12, 7, 7]
        if self.player.weapon_level >= 5:
            weights[2] = 4
        if kind in ("elite", "tank"):
            weights[6] += 5
        return random.choices(choices, weights=weights, k=1)[0]

    def hurt_player(self, amount: int) -> None:
        died = self.player.damage(amount)
        self.game.audio.play("player_hit")
        self.screen_shake = max(self.screen_shake, 0.27)
        self.particles.emit(self.player.pos, 14, RED, 210, 0.42, 4)
        if died:
            self.particles.explosion(self.player.pos, BLUE, large=True)
            if not self.player.respawn():
                self.game.audio.play("game_over")
                self.game.switch_state("game_over", level=self.level_number, score=self.score)
            else:
                self.show_message("Ship Lost - Respawning", 1.4)

    def _check_completion(self) -> None:
        if self.completed:
            return
        waves_done = self.wave_index >= len(self.level.waves) and not self.spawn_queue
        if waves_done and not self.enemies and self.level.boss and not self.boss_spawned:
            self.boss_spawned = True
            self.boss = Boss(self.level.boss, self.level_number, self.game.save.data["settings"].get("difficulty", "Normal"))
            self.show_message("WARNING: Boss Signature", 1.8)
            self.game.audio.play("warning")
        if waves_done and not self.enemies and not self.boss and not self.completed:
            self.completed = True
            base_tokens = self.level.reward + self.tokens_earned
            survival_bonus = max(0, self.player.lives) + (2 if self.player.health > self.player.max_health * 0.75 else 0)
            score_bonus = int(self.score / 2500)
            multiplier = DIFFICULTIES[self.game.save.data["settings"].get("difficulty", "Normal")]["token_bonus"]
            token_total = max(1, int((base_tokens + survival_bonus + score_bonus) * self.player.score_multiplier * multiplier))
            self.game.save.complete_level(self.level_number, self.score, token_total)
            self.game.audio.play("level_complete")
            if self.level_number >= 10:
                self.game.switch_state("victory", score=self.score, tokens=token_total)
            else:
                self.game.switch_state("level_complete", level=self.level_number, score=self.score, tokens=token_total)

    def draw(self, surface: pygame.Surface) -> None:
        self.game.starfield.draw(surface)
        offset = (0, 0)
        if self.screen_shake > 0:
            mag = int(14 * self.screen_shake)
            offset = (random.randint(-mag, mag), random.randint(-mag, mag))
        for asteroid in self.asteroids:
            asteroid.draw(surface, offset)
        for power in self.powerups:
            power.draw(surface, offset)
        for bullet in self.player_bullets:
            bullet.draw(surface, offset)
        for bullet in self.enemy_bullets:
            bullet.draw(surface, offset)
        for enemy in self.enemies:
            enemy.draw(surface, offset)
        if self.boss:
            self.boss.draw(surface, offset)
        self.player.draw(surface, offset)
        self.particles.draw(surface, offset)
        draw_hud(surface, self.game.fonts, self.player, self.level_number, self.score, int(self.game.save.data.get("currency", 0)), self.boss)
        if self.message_timer > 0:
            alpha = int(255 * clamp(self.message_timer / 0.35, 0, 1)) if self.message_timer < 0.35 else 255
            draw_text(surface, self.message, self.game.fonts.big, YELLOW, center=(SCREEN_WIDTH // 2, 104), alpha=alpha)
        if self.paused:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 155))
            surface.blit(overlay, (0, 0))
            rect = pygame.Rect(260, 210, 440, 260)
            draw_panel(surface, rect, "PAUSED", self.game.fonts)
            y = 290
            for line in ["P or Esc: Resume", "B: Nova Bomb", "R: Restart Level", "Q: Main Menu"]:
                draw_text(surface, line, self.game.fonts.medium, WHITE, center=(SCREEN_WIDTH // 2, y))
                y += 42
        else:
            draw_controls_hint(surface, self.game.fonts, 698)


class LevelCompleteState(MenuState):
    title = "LEVEL COMPLETE"

    def __init__(self, game, level: int, score: int, tokens: int):
        super().__init__(game)
        self.level_number = level
        self.score = score
        self.tokens = tokens

    def enter(self) -> None:
        y = 360
        self.buttons = [
            Button("Upgrade Hangar", pygame.Rect(330, y, 300, 50), "upgrade"),
            Button("Next Level", pygame.Rect(330, y + 65, 300, 50), "next"),
            Button("Main Menu", pygame.Rect(330, y + 130, 300, 50), "menu"),
        ]
        self.selected = 0

    def activate(self, action: str) -> None:
        self.game.audio.play("button")
        if action == "upgrade":
            self.game.switch_state("upgrade", next_level=self.level_number + 1)
        elif action == "next":
            self.game.switch_state("gameplay", level=self.level_number + 1)
        elif action == "menu":
            self.game.switch_state("main_menu")

    def draw(self, surface: pygame.Surface) -> None:
        self.draw_base(surface)
        draw_text(surface, f"Score: {self.score:,}", self.game.fonts.big, WHITE, center=(SCREEN_WIDTH // 2, 205))
        draw_text(surface, f"Tokens Awarded: {self.tokens}", self.game.fonts.big, ORANGE, center=(SCREEN_WIDTH // 2, 265))
        draw_text(surface, f"Level {self.level_number + 1} unlocked", self.game.fonts.small, CYAN, center=(SCREEN_WIDTH // 2, 315))
        self.draw_buttons(surface)


class UpgradeState(MenuState):
    title = "UPGRADE HANGAR"

    def __init__(self, game, next_level: int | None = None):
        super().__init__(game)
        self.next_level = next_level
        self.keys = list(UPGRADE_DEFS.keys())
        self.selected = 0
        self.notice = ""
        self.notice_timer = 0.0

    def enter(self) -> None:
        self.buttons = []

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % (len(self.keys) + 2)
                self.game.audio.play("button")
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % (len(self.keys) + 2)
                self.game.audio.play("button")
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.activate_selected()
            elif event.key == pygame.K_ESCAPE:
                self.leave()
            elif event.key == pygame.K_m:
                self.game.toggle_mute()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            y0 = 155
            for i in range(len(self.keys) + 2):
                if pygame.Rect(115, y0 + i * 54, 730, 45).collidepoint(event.pos):
                    self.selected = i
                    self.activate_selected()
                    break

    def activate_selected(self) -> None:
        if self.selected < len(self.keys):
            key = self.keys[self.selected]
            if self.game.save.buy_upgrade(key):
                self.notice = f"Installed {UPGRADE_DEFS[key]['name']}"
                self.game.audio.play("power")
            else:
                rank = self.game.save.data["upgrades"].get(key, 0)
                self.notice = "Max rank reached" if rank >= UPGRADE_DEFS[key]["max"] else "Not enough tokens"
                self.game.audio.play("warning")
            self.notice_timer = 1.2
        elif self.selected == len(self.keys):
            self.leave()
        else:
            self.game.switch_state("main_menu")

    def leave(self) -> None:
        if self.next_level and self.next_level <= 10:
            self.game.switch_state("gameplay", level=self.next_level)
        else:
            self.game.switch_state("main_menu")

    def update(self, dt: float) -> None:
        self.game.starfield.update(dt, 0.45)
        self.game.audio.update_music(dt, False)
        self.notice_timer = max(0, self.notice_timer - dt)

    def draw(self, surface: pygame.Surface) -> None:
        self.draw_base(surface, "Spend tokens earned from missions. Upgrades persist across sessions.")
        tokens = int(self.game.save.data.get("currency", 0))
        draw_text(surface, f"Available Tokens: {tokens}", self.game.fonts.medium, ORANGE, center=(SCREEN_WIDTH // 2, 125))
        y0 = 155
        upgrades = self.game.save.data["upgrades"]
        for i, key in enumerate(self.keys):
            definition = UPGRADE_DEFS[key]
            rank = int(upgrades.get(key, 0))
            max_rank = int(definition["max"])
            cost = self.game.save.upgrade_cost(key) if rank < max_rank else 0
            rect = pygame.Rect(115, y0 + i * 54, 730, 45)
            selected = i == self.selected
            pygame.draw.rect(surface, (32, 42, 75) if selected else (22, 28, 52), rect, border_radius=8)
            pygame.draw.rect(surface, CYAN if selected else (70, 80, 112), rect, 2, border_radius=8)
            name = definition["name"]
            draw_text(surface, f"{name}  Rank {rank}/{max_rank}", self.game.fonts.small, WHITE, midleft=(rect.x + 15, rect.centery - 8))
            draw_text(surface, definition["desc"], self.game.fonts.tiny, GREY, midleft=(rect.x + 15, rect.centery + 13))
            cost_text = "MAX" if rank >= max_rank else f"Cost {cost}"
            draw_text(surface, cost_text, self.game.fonts.small, YELLOW if tokens >= cost else RED, center=(rect.right - 65, rect.centery))
        actions = ["Continue" if self.next_level and self.next_level <= 10 else "Back", "Main Menu"]
        for j, label in enumerate(actions):
            idx = len(self.keys) + j
            rect = pygame.Rect(115, y0 + idx * 54, 730, 45)
            selected = idx == self.selected
            pygame.draw.rect(surface, (32, 42, 75) if selected else (22, 28, 52), rect, border_radius=8)
            pygame.draw.rect(surface, CYAN if selected else (70, 80, 112), rect, 2, border_radius=8)
            draw_text(surface, label, self.game.fonts.medium, WHITE, center=rect.center)
        if self.notice_timer > 0:
            draw_text(surface, self.notice, self.game.fonts.medium, YELLOW, center=(SCREEN_WIDTH // 2, 665))


class GameOverState(MenuState):
    title = "GAME OVER"

    def __init__(self, game, level: int, score: int):
        super().__init__(game)
        self.level_number = level
        self.score = score

    def enter(self) -> None:
        self.buttons = [
            Button("Retry Level", pygame.Rect(330, 335, 300, 50), "retry"),
            Button("Upgrade Hangar", pygame.Rect(330, 400, 300, 50), "upgrade"),
            Button("Main Menu", pygame.Rect(330, 465, 300, 50), "menu"),
        ]
        self.selected = 0

    def activate(self, action: str) -> None:
        self.game.audio.play("button")
        if action == "retry":
            self.game.switch_state("gameplay", level=self.level_number)
        elif action == "upgrade":
            self.game.switch_state("upgrade", next_level=self.level_number)
        else:
            self.game.switch_state("main_menu")

    def draw(self, surface: pygame.Surface) -> None:
        self.draw_base(surface, "Your ship was destroyed, but the hangar crew saved the combat logs.")
        draw_text(surface, f"Reached Level {self.level_number}", self.game.fonts.big, WHITE, center=(SCREEN_WIDTH // 2, 210))
        draw_text(surface, f"Score: {self.score:,}", self.game.fonts.big, YELLOW, center=(SCREEN_WIDTH // 2, 270))
        self.draw_buttons(surface)


class VictoryState(MenuState):
    title = "VICTORY"

    def __init__(self, game, score: int, tokens: int):
        super().__init__(game)
        self.score = score
        self.tokens = tokens

    def enter(self) -> None:
        self.buttons = [
            Button("Replay Campaign", pygame.Rect(330, 450, 300, 50), "replay"),
            Button("Upgrade Hangar", pygame.Rect(330, 515, 300, 50), "upgrade"),
            Button("Main Menu", pygame.Rect(330, 580, 300, 50), "menu"),
        ]
        self.selected = 0

    def activate(self, action: str) -> None:
        self.game.audio.play("button")
        if action == "replay":
            self.game.switch_state("gameplay", level=1)
        elif action == "upgrade":
            self.game.switch_state("upgrade", next_level=None)
        else:
            self.game.switch_state("main_menu")

    def draw(self, surface: pygame.Surface) -> None:
        self.draw_base(surface, "The Void Regent is gone. The lanes are open. The Sentinel returns home.")
        panel = pygame.Rect(155, 170, 650, 235)
        draw_panel(surface, panel, "CAMPAIGN COMPLETE", self.game.fonts)
        draw_text(surface, f"Final Mission Score: {self.score:,}", self.game.fonts.big, WHITE, center=(SCREEN_WIDTH // 2, 270))
        draw_text(surface, f"Final Tokens Awarded: {self.tokens}", self.game.fonts.medium, ORANGE, center=(SCREEN_WIDTH // 2, 325))
        draw_text(surface, "Credits unlocked from the main menu. All 10 levels can be replayed.", self.game.fonts.small, GREY, center=(SCREEN_WIDTH // 2, 372))
        self.draw_buttons(surface)
