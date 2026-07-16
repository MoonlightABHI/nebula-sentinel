"""Campaign level definitions and wave content."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Wave:
    at: float
    enemy: str
    count: int
    interval: float = 0.45
    x_start: int = 120
    x_end: int = 840
    y: int = -45
    formation: str = "line"


@dataclass(frozen=True)
class LevelDef:
    number: int
    title: str
    intro: str
    palette: tuple[tuple[int, int, int], tuple[int, int, int]]
    waves: list[Wave] = field(default_factory=list)
    boss: str | None = None
    asteroid_rate: float = 0.0
    hazard_text: str = ""
    reward: int = 3


LEVELS: list[LevelDef] = [
    LevelDef(
        1,
        "Outer Patrol",
        "Sentinel Command has detected scout drones near the mining lanes. Warm up the guns and clear the route.",
        ((9, 13, 30), (20, 42, 72)),
        [
            Wave(1.0, "drone", 4, 0.55, 180, 780),
            Wave(5.2, "drone", 5, 0.45, 130, 830),
            Wave(10.0, "scout", 4, 0.42, 180, 780),
            Wave(15.0, "drone", 6, 0.35, 120, 840),
        ],
        reward=3,
    ),
    LevelDef(
        2,
        "Ion Ambush",
        "Faster raiders now weave between the stars. Keep moving and punish their formations.",
        ((10, 18, 38), (54, 32, 85)),
        [
            Wave(1.0, "scout", 5, 0.34, 120, 840),
            Wave(5.8, "drone", 4, 0.36, 160, 780),
            Wave(8.5, "zigzag", 4, 0.50, 170, 790),
            Wave(13.5, "scout", 7, 0.30, 90, 870),
            Wave(18.0, "shooter", 3, 0.62, 220, 740),
        ],
        reward=4,
    ),
    LevelDef(
        3,
        "Broken Belt",
        "Asteroid fragments drift through the combat zone. Use the gaps and do not tunnel vision.",
        ((18, 15, 25), (72, 45, 35)),
        [
            Wave(1.0, "drone", 4, 0.40, 150, 810),
            Wave(4.8, "scout", 5, 0.35, 110, 850),
            Wave(9.2, "zigzag", 5, 0.42, 160, 800),
            Wave(14.0, "tank", 2, 1.10, 300, 660),
            Wave(18.5, "scout", 7, 0.28, 90, 870),
        ],
        asteroid_rate=1.4,
        hazard_text="Asteroids cause collision damage but can be shot apart.",
        reward=5,
    ),
    LevelDef(
        4,
        "Aegis Convoy",
        "Shielded ships are escorting enemy artillery. Crack their blue shells before committing to kills.",
        ((8, 20, 30), (25, 70, 92)),
        [
            Wave(1.0, "shielded", 3, 0.75, 180, 780),
            Wave(5.0, "shooter", 4, 0.55, 150, 810),
            Wave(9.6, "shielded", 4, 0.55, 150, 810),
            Wave(14.0, "tank", 3, 0.85, 220, 740),
            Wave(19.0, "zigzag", 6, 0.34, 120, 840),
        ],
        reward=6,
    ),
    LevelDef(
        5,
        "Dreadnought Gate",
        "A raider carrier blocks the hyperspace gate. Survive its warning volleys and bring it down.",
        ((18, 10, 25), (70, 30, 68)),
        [
            Wave(1.0, "drone", 5, 0.35, 130, 830),
            Wave(4.8, "shooter", 4, 0.48, 160, 800),
            Wave(8.5, "tank", 2, 0.85, 260, 700),
            Wave(12.0, "zigzag", 5, 0.35, 120, 840),
        ],
        boss="mini",
        reward=8,
    ),
    LevelDef(
        6,
        "Crossfire Nebula",
        "Enemy gunners have synchronized their fire. Watch the bright shots and cut through the openings.",
        ((12, 8, 28), (54, 24, 98)),
        [
            Wave(1.0, "shooter", 5, 0.42, 140, 820),
            Wave(5.0, "shielded", 3, 0.75, 180, 780),
            Wave(8.2, "elite", 1, 0.10, 480, 480),
            Wave(11.5, "shooter", 6, 0.35, 120, 840),
            Wave(16.0, "tank", 3, 0.72, 190, 770),
            Wave(20.0, "kamikaze", 5, 0.36, 160, 800),
        ],
        reward=8,
    ),
    LevelDef(
        7,
        "Gravity Shear",
        "Unstable debris fields cross the lane. The safest pilot is the one still firing while dodging.",
        ((8, 22, 22), (42, 86, 62)),
        [
            Wave(1.0, "zigzag", 6, 0.34, 120, 840),
            Wave(5.0, "kamikaze", 5, 0.38, 100, 860),
            Wave(8.8, "shielded", 4, 0.52, 160, 800),
            Wave(13.0, "elite", 2, 1.10, 250, 710),
            Wave(17.0, "shooter", 6, 0.34, 110, 850),
            Wave(21.0, "tank", 3, 0.65, 200, 760),
        ],
        asteroid_rate=1.0,
        hazard_text="Gravity-sheared rocks drift at uneven speeds.",
        reward=9,
    ),
    LevelDef(
        8,
        "Prism Swarm",
        "Mixed formations are now layered together. Prioritize shooters, then shielded escorts, then stragglers.",
        ((18, 12, 34), (80, 46, 92)),
        [
            Wave(1.0, "scout", 7, 0.25, 90, 870),
            Wave(3.2, "shooter", 4, 0.45, 150, 810),
            Wave(6.8, "shielded", 5, 0.42, 130, 830),
            Wave(10.5, "kamikaze", 6, 0.32, 110, 850),
            Wave(13.6, "elite", 2, 0.90, 230, 730),
            Wave(17.0, "zigzag", 8, 0.28, 100, 860),
            Wave(21.2, "tank", 4, 0.58, 160, 800),
        ],
        reward=10,
    ),
    LevelDef(
        9,
        "Last Bastion",
        "Elite defenders guard the core approach. Use bombs if the screen becomes crowded.",
        ((24, 12, 18), (86, 34, 44)),
        [
            Wave(1.0, "elite", 2, 0.95, 240, 720),
            Wave(4.0, "shooter", 7, 0.30, 90, 870),
            Wave(7.0, "kamikaze", 8, 0.25, 80, 880),
            Wave(10.0, "shielded", 5, 0.42, 120, 840),
            Wave(13.2, "elite", 3, 0.85, 180, 780),
            Wave(16.0, "tank", 5, 0.48, 120, 840),
            Wave(20.5, "zigzag", 9, 0.25, 80, 880),
            Wave(23.4, "shooter", 8, 0.27, 100, 860),
        ],
        asteroid_rate=0.65,
        reward=12,
    ),
    LevelDef(
        10,
        "Heart of the Void",
        "The Void Regent has emerged. Break the core through four phases and end the invasion.",
        ((6, 6, 24), (90, 24, 100)),
        [
            Wave(1.0, "scout", 8, 0.24, 70, 890),
            Wave(3.5, "shooter", 6, 0.32, 100, 860),
            Wave(6.6, "shielded", 5, 0.38, 130, 830),
            Wave(9.5, "elite", 3, 0.75, 200, 760),
            Wave(12.8, "kamikaze", 9, 0.24, 80, 880),
            Wave(15.6, "tank", 4, 0.55, 160, 800),
        ],
        boss="final",
        asteroid_rate=0.35,
        reward=18,
    ),
]


def get_level(number: int) -> LevelDef:
    number = max(1, min(10, int(number)))
    return LEVELS[number - 1]
