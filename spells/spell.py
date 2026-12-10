


class Spell:
    def __init__(self, cooldown: float):
        self.cooldown = cooldown
        self.cooldown_remaining = 0.0
        self.duration = 0.0

    def update(self, dt: float) -> None:
        self.cooldown_remaining = max(0.0, self.cooldown_remaining - dt)

    def cast(self, player, room) -> bool:
        if self.cooldown_remaining > 0:
            return False

        self.apply_effect(player, room)
        self.cooldown_remaining = self.duration + self.cooldown
        return True

    def apply_effect(self, player, room) -> None:
        raise NotImplementedError

    def unequip(self) -> None:
        pass