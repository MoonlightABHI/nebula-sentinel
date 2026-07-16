"""Global configuration and tuning constants for Nebula Sentinel."""
from __future__ import annotations

import os
from pathlib import Path

GAME_TITLE = "Nebula Sentinel"
VERSION = "1.0.0"
SCREEN_WIDTH = 960
SCREEN_HEIGHT = 720
FPS = 60
BG_COLOR = (8, 10, 24)
UI_PANEL = (18, 24, 46)
UI_PANEL_ALT = (26, 34, 68)
WHITE = (240, 246, 255)
GREY = (160, 170, 190)
YELLOW = (255, 220, 90)
RED = (255, 80, 85)
GREEN = (90, 235, 145)
BLUE = (75, 190, 255)
PURPLE = (185, 120, 255)
ORANGE = (255, 150, 70)
CYAN = (85, 245, 255)
BLACK = (0, 0, 0)

DIFFICULTIES = {
    "Easy": {"enemy_hp": 0.85, "enemy_damage": 0.75, "enemy_fire": 1.20, "token_bonus": 1.15},
    "Normal": {"enemy_hp": 1.00, "enemy_damage": 1.00, "enemy_fire": 1.00, "token_bonus": 1.00},
    "Hard": {"enemy_hp": 1.25, "enemy_damage": 1.25, "enemy_fire": 0.82, "token_bonus": 1.30},
}

PLAYER_BASE = {
    "max_health": 120,
    "max_shield": 80,
    "speed": 330,
    "fire_delay": 0.22,
    "bullet_damage": 16,
    "bombs": 1,
}

UPGRADE_DEFS = {
    "health": {
        "name": "Hull Plating",
        "desc": "+20 max health per rank",
        "max": 5,
        "base_cost": 3,
        "scale": 2,
    },
    "shield": {
        "name": "Aegis Capacitor",
        "desc": "+18 max shield per rank",
        "max": 5,
        "base_cost": 3,
        "scale": 2,
    },
    "fire_rate": {
        "name": "Pulse Accelerator",
        "desc": "Faster primary fire",
        "max": 5,
        "base_cost": 4,
        "scale": 3,
    },
    "weapon_power": {
        "name": "Prism Lenses",
        "desc": "+4 weapon damage per rank",
        "max": 5,
        "base_cost": 4,
        "scale": 3,
    },
    "speed": {
        "name": "Vector Thrusters",
        "desc": "+7% ship speed per rank",
        "max": 4,
        "base_cost": 3,
        "scale": 2,
    },
    "bombs": {
        "name": "Nova Charges",
        "desc": "+1 bomb capacity per rank",
        "max": 3,
        "base_cost": 5,
        "scale": 4,
    },
    "score": {
        "name": "Tactical Uplink",
        "desc": "+10% score and token yield per rank",
        "max": 4,
        "base_cost": 4,
        "scale": 3,
    },
}

POWERUP_COLORS = {
    "health": (90, 235, 145),
    "shield": (75, 190, 255),
    "weapon": (255, 220, 90),
    "score": (255, 170, 70),
    "rapid": (255, 90, 180),
    "invincible": (185, 120, 255),
    "bomb": (255, 80, 85),
}

POWERUP_NAMES = {
    "health": "Hull Patch",
    "shield": "Shield Cell",
    "weapon": "Weapon Prism",
    "score": "Data Cache",
    "rapid": "Overclock",
    "invincible": "Phase Core",
    "bomb": "Nova Bomb",
}

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def get_save_dir() -> Path:
    """Return a per-user save directory that works from source and PyInstaller."""
    appdata = os.environ.get("APPDATA")
    if appdata:
        base = Path(appdata)
    else:
        base = Path.home() / ".local" / "share"
    return base / "NebulaSentinel"


SAVE_PATH = get_save_dir() / "save.json"
