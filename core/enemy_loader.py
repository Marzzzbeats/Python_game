import json
from pathlib import Path


def load_enemy_stats() -> dict:
    path = Path(__file__).resolve().parent.parent / "data/enemies.json"

    with path.open(encoding="utf-8") as file:
        return json.load(file)


ENEMY_STATS = load_enemy_stats()