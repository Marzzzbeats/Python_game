from .spell import Spell



class BloodContract(Spell):
    def __init__(self, cooldown: float = 10.0):
        super().__init__(cooldown)

    def apply_effect(self, player, room) -> None:
        if player.max_hp >= 20:
            player.sacrifice_max_hp(10)
            player.hp = min(player.max_hp, player.hp + 35)