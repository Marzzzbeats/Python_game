from .spell import Spell
from entities.spells.Poison_puddle import PoisonPuddle


class PoisonSplash(Spell):
    def __init__(self, cooldown: float = 8.0):
        super().__init__(cooldown=cooldown)
        self.duration = 6.0
        self.remaining_duration = 0.0
        self.player = None

    def apply_effect(self, player, room) -> None:
        puddle = PoisonPuddle(
            owner="player",
            dot=30,
            source_player=player,
            duration=self.duration
        )
        room.poison_puddles.add(puddle)

    def update(self, dt: float) -> None:
        if self.remaining_duration > 0:
            self.remaining_duration -= dt
            if self.remaining_duration <= 0:
                self.player = None

        super().update(dt)
