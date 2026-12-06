from .spell import Spell
from entities.spells.shadow_clone import ShadowCloneSprite



class ShadowCloneSpell(Spell):
    def __init__(self, cooldown: float = 10.0):
        super().__init__(cooldown=cooldown)
        self.duration = 4.0

    def apply_effect(self, player, room) -> None:
        decoy = ShadowCloneSprite(player, self.duration)
        room.effects.add(decoy)
        player.active_decoy = decoy