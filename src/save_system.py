"""JSON save/load with graceful recovery from missing or corrupt files."""
from __future__ import annotations

import copy
import json
import shutil
import time
from pathlib import Path
from typing import Any

from .config import SAVE_PATH, UPGRADE_DEFS

DEFAULT_SAVE: dict[str, Any] = {
    "version": 1,
    "highest_unlocked": 1,
    "completed_levels": [],
    "high_score": 0,
    "currency": 0,
    "upgrades": {key: 0 for key in UPGRADE_DEFS},
    "settings": {
        "music_volume": 0.45,
        "sfx_volume": 0.70,
        "muted": False,
        "fullscreen": False,
        "difficulty": "Normal",
    },
    "last_level": 1,
}


def _merge_defaults(data: dict[str, Any]) -> dict[str, Any]:
    merged = copy.deepcopy(DEFAULT_SAVE)
    for key, value in data.items():
        if key == "settings" and isinstance(value, dict):
            merged["settings"].update(value)
        elif key == "upgrades" and isinstance(value, dict):
            for up_key in UPGRADE_DEFS:
                try:
                    merged["upgrades"][up_key] = max(0, min(int(value.get(up_key, 0)), UPGRADE_DEFS[up_key]["max"]))
                except (TypeError, ValueError):
                    merged["upgrades"][up_key] = 0
        else:
            merged[key] = value
    if merged["settings"].get("difficulty") not in ("Easy", "Normal", "Hard"):
        merged["settings"]["difficulty"] = "Normal"
    merged["highest_unlocked"] = max(1, min(10, int(merged.get("highest_unlocked", 1))))
    merged["last_level"] = max(1, min(10, int(merged.get("last_level", 1))))
    completed = []
    for level in merged.get("completed_levels", []):
        try:
            ivalue = int(level)
        except (TypeError, ValueError):
            continue
        if 1 <= ivalue <= 10 and ivalue not in completed:
            completed.append(ivalue)
    merged["completed_levels"] = sorted(completed)
    merged["currency"] = max(0, int(merged.get("currency", 0)))
    merged["high_score"] = max(0, int(merged.get("high_score", 0)))
    return merged


class SaveSystem:
    def __init__(self, path: Path = SAVE_PATH):
        self.path = path
        self.data = copy.deepcopy(DEFAULT_SAVE)
        self.load()

    def load(self) -> dict[str, Any]:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.data = copy.deepcopy(DEFAULT_SAVE)
            self.save()
            return self.data
        try:
            with self.path.open("r", encoding="utf-8") as handle:
                raw = json.load(handle)
            if not isinstance(raw, dict):
                raise ValueError("Save root is not a JSON object")
            self.data = _merge_defaults(raw)
        except Exception:
            backup = self.path.with_suffix(f".corrupt-{int(time.time())}.json")
            try:
                shutil.copy2(self.path, backup)
            except Exception:
                pass
            self.data = copy.deepcopy(DEFAULT_SAVE)
            self.save()
        return self.data

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_suffix(".tmp")
        with temp.open("w", encoding="utf-8") as handle:
            json.dump(self.data, handle, indent=2, sort_keys=True)
        temp.replace(self.path)

    def reset(self) -> None:
        self.data = copy.deepcopy(DEFAULT_SAVE)
        self.save()

    def unlock_level(self, level: int) -> None:
        self.data["highest_unlocked"] = max(self.data.get("highest_unlocked", 1), max(1, min(10, level)))
        self.data["last_level"] = max(1, min(10, level))
        self.save()

    def complete_level(self, level: int, score: int, tokens: int) -> None:
        level = max(1, min(10, int(level)))
        completed = set(self.data.get("completed_levels", []))
        completed.add(level)
        self.data["completed_levels"] = sorted(completed)
        if level < 10:
            self.data["highest_unlocked"] = max(self.data.get("highest_unlocked", 1), level + 1)
            self.data["last_level"] = level + 1
        else:
            self.data["last_level"] = 10
        self.data["currency"] = max(0, int(self.data.get("currency", 0))) + max(0, int(tokens))
        self.data["high_score"] = max(int(self.data.get("high_score", 0)), int(score))
        self.save()

    def get_setting(self, key: str, default: Any = None) -> Any:
        return self.data.get("settings", {}).get(key, default)

    def set_setting(self, key: str, value: Any) -> None:
        self.data.setdefault("settings", {})[key] = value
        self.save()

    def upgrade_cost(self, key: str) -> int:
        rank = int(self.data.get("upgrades", {}).get(key, 0))
        definition = UPGRADE_DEFS[key]
        return int(definition["base_cost"] + definition["scale"] * rank)

    def buy_upgrade(self, key: str) -> bool:
        if key not in UPGRADE_DEFS:
            return False
        rank = int(self.data["upgrades"].get(key, 0))
        if rank >= int(UPGRADE_DEFS[key]["max"]):
            return False
        cost = self.upgrade_cost(key)
        if int(self.data.get("currency", 0)) < cost:
            return False
        self.data["currency"] -= cost
        self.data["upgrades"][key] = rank + 1
        self.save()
        return True
