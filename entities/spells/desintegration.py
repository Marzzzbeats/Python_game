from .spell import Spell
from effects.explosion import ExplosionEffect


class Desintegration(Spell):
    def __init__(self, cooldown: float = 10.0, radius: float = 500):
        super().__init__(cooldown)
        self.radius = radius

    def apply_effect(self, player, room) -> None:
        center = player.hitbox.center

        room.effects.add(
            ExplosionEffect(
                pos=center,
                radius=round(self.radius),
                color=(80, 220, 255),
                duration=0.2
            )
        )

        for projectile in room.enemy_projectiles.sprites():
            if projectile.pos.distance_to(center) <= self.radius:
                projectile.kill()