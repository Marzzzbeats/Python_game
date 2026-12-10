from .spell import Spell


class Surcharge(Spell):
    def __init__(self, cooldown: float = 10.0):
        super().__init__(cooldown=cooldown)
        self.duration = 3.0
        self.remaining_duration = 0.0
        self.player = None

    def apply_effect(self, player, room) -> None:
        self.player = player
        self.remaining_duration = self.duration
        player.shoot_timer_multiplier = 1.5

    def unequip(self) -> None:
        if self.player is not None:
            self.player.shoot_timer_multiplier = 1.0
            self.player = None
        self.remaining_duration = 0.0

    def update(self, dt: float) -> None:
        if self.remaining_duration > 0:
            self.remaining_duration -= dt

            if self.remaining_duration <= 0:
                self.player.shoot_timer_multiplier = 1.0
                self.player = None

        super().update(dt)