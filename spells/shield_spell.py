from .spell import Spell
from effects.shieldSpell import ShieldEffect


class ShieldSpell(Spell):
    def __init__(self, cooldown: float = 10.0):
        super().__init__(cooldown=cooldown)
        self.duration = 5.0
        self.remaining_duration = 0.0
        self.player = None

    def apply_effect(self, player, room) -> None:
        self.player = player
        self.remaining_duration = self.duration
        self.old_shield = player.shield
        player.shield = 100

        room.effects.add(
            ShieldEffect(
                player=player,
                duration=self.duration
            )
        )

    def unequip(self) -> None:
        if self.player is not None:
            self.player.shield = self.old_shield
            self.player = None
        self.remaining_duration = 0.0

    def update(self, dt: float) -> None:
        if self.remaining_duration > 0:
            self.remaining_duration -= dt
            if self.remaining_duration <= 0:
                self.player.shield = self.old_shield
                self.player = None

        super().update(dt)