import json
import os
import random


class RewardManager:
    """Gère le chargement des upgrades et le choix des récompenses."""

    def __init__(self, json_path: str = "data/upgrades.json"):
        self.json_path = json_path
        self.data = self._load_data()

    def _load_data(self) -> dict:
        """Charge le fichier JSON des upgrades une seule fois."""
        if not os.path.exists(self.json_path):
            return {}

        with open(self.json_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _get_available_by_family(self, player_upgrades: dict[str, int]) -> dict[str, list[str]]:
        by_family = {}
        for upgrade_id, data in self.data.items():
            if upgrade_id == "heal":
                continue
            stacks = player_upgrades.get(upgrade_id, 0)
            max_stacks = data["max_stacks"]
            if stacks >= max_stacks:
                continue
            family = data.get("family")
            if family not in by_family:
                by_family[family] = []
            by_family[family].append(upgrade_id)
        return by_family


    def _get_family_weights(self, by_family: dict[str, list[str]], chosen_families: list[str], has_base_attack: bool,) -> dict[str, int]:
        weights = {
            "basic": 25,
            "passive": 25,
            "spell": 25,
            "attack_type": 25,
        }

        if not chosen_families and (by_family.get("basic") or by_family.get("passive")):
            weights["spell"] = 0
            weights["attack_type"] = 0
        elif "attack_type" in chosen_families:
            weights["attack_type"] = 10 if has_base_attack else 0
        elif not has_base_attack:
            weights["attack_type"] = 10

        return {family:weight for family, weight in weights.items() if weight > 0 and by_family.get(family)}

    
    def _get_upgrade_weight(self, upgrade_id: str, player_upgrades: dict[str, int]) -> float:
        data = self.data[upgrade_id]
        if data["type"] in ["stat", "pattern"] and data["family"] in ["basic","passive"]:
            stacks = player_upgrades.get(upgrade_id, 0)
            return 1 + stacks / data["max_stacks"]
        return 1.0


    def get_random_rewards(self, player_upgrades: dict[str, int], attack_element: str | None, count: int = 3) -> list[str]:
        by_family = self._get_available_by_family(player_upgrades)


        rewards = []
        if count > 0 and random.random() < 0.40:
            rewards.append("heal")
        chosen_families = []

        has_base_attack = attack_element is None

        while len(rewards) < count:
            weights = self._get_family_weights(by_family, chosen_families, has_base_attack)
            if not weights:
                break

            families = list(weights.keys())
            family_weights = list(weights.values())
            family = random.choices(families, weights=family_weights, k=1)[0]

            candidates = by_family[family]
            upgrade_weights = []
            for candidate_id in candidates:
                weight = self._get_upgrade_weight(candidate_id, player_upgrades)
                upgrade_weights.append(weight)
            upgrade_id = random.choices(candidates, weights=upgrade_weights, k=1)[0]
            rewards.append(upgrade_id)
            chosen_families.append(family)

            by_family[family].remove(upgrade_id)

        while len(rewards) < count:
            rewards.append("heal")

        random.shuffle(rewards)
        return rewards