"""Small helpers shared across the game."""
from __future__ import annotations

import math
import os
import random
import sys
from pathlib import Path
from typing import Iterable, Tuple

import pygame

Color = Tuple[int, int, int]


def resource_path(relative_path: str) -> str:
    """Return a path compatible with source runs and PyInstaller bundles."""
    base = getattr(sys, "_MEIPASS", None)
    if base:
        return os.path.join(base, relative_path)
    return str(Path(__file__).resolve().parents[1] / relative_path)


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def pulse(time_value: float, speed: float = 1.0, low: float = 0.0, high: float = 1.0) -> float:
    return lerp(low, high, (math.sin(time_value * speed) + 1.0) * 0.5)


def draw_text(
    surface: pygame.Surface,
    text: str,
    font: pygame.font.Font,
    color: Color,
    center: tuple[int, int] | None = None,
    topleft: tuple[int, int] | None = None,
    midleft: tuple[int, int] | None = None,
    alpha: int = 255,
) -> pygame.Rect:
    img = font.render(text, True, color)
    if alpha < 255:
        img.set_alpha(alpha)
    rect = img.get_rect()
    if center is not None:
        rect.center = center
    elif topleft is not None:
        rect.topleft = topleft
    elif midleft is not None:
        rect.midleft = midleft
    surface.blit(img, rect)
    return rect


def draw_bar(
    surface: pygame.Surface,
    rect: pygame.Rect,
    fraction: float,
    fill: Color,
    back: Color = (38, 42, 62),
    border: Color = (210, 220, 245),
    label: str | None = None,
    font: pygame.font.Font | None = None,
) -> None:
    fraction = clamp(fraction, 0.0, 1.0)
    pygame.draw.rect(surface, back, rect, border_radius=6)
    fill_rect = rect.copy()
    fill_rect.width = int(rect.width * fraction)
    if fill_rect.width > 0:
        pygame.draw.rect(surface, fill, fill_rect, border_radius=6)
    pygame.draw.rect(surface, border, rect, 2, border_radius=6)
    if label and font:
        draw_text(surface, label, font, (245, 250, 255), center=rect.center)


def normalized(v: pygame.Vector2) -> pygame.Vector2:
    if v.length_squared() <= 0.0001:
        return pygame.Vector2()
    return v.normalize()


def random_point_near(x: float, y: float, radius: float) -> pygame.Vector2:
    angle = random.random() * math.tau
    dist = random.random() * radius
    return pygame.Vector2(x + math.cos(angle) * dist, y + math.sin(angle) * dist)


def safe_int(value: object, default: int = 0) -> int:
    try:
        return int(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return default


def split_lines(text: str, max_chars: int = 62) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current: list[str] = []
    count = 0
    for word in words:
        if count + len(word) + len(current) > max_chars and current:
            lines.append(" ".join(current))
            current = [word]
            count = len(word)
        else:
            current.append(word)
            count += len(word)
    if current:
        lines.append(" ".join(current))
    return lines


def draw_poly_glow(surface: pygame.Surface, points: Iterable[tuple[int, int]], color: Color, glow: Color | None = None) -> None:
    pts = list(points)
    if glow:
        for width, alpha in [(10, 35), (6, 55), (3, 80)]:
            temp = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
            pygame.draw.polygon(temp, (*glow, alpha), pts, width)
            surface.blit(temp, (0, 0))
    pygame.draw.polygon(surface, color, pts)
    pygame.draw.polygon(surface, (245, 250, 255), pts, 2)
