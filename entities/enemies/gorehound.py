import pygame
from core.asset_manager import AssetManager
from entities.enemies.enemy import Enemy
from core.enemy_loader import ENEMY_STATS

class Gorehound(Enemy):
    """Molosse démoniaque rapide fonçant sur le joueur au corps-à-corps."""

    def __init__(
        self,
        pos: tuple[float, float] | pygame.Vector2,
        speed: float = ENEMY_STATS["Gorehound"]["speed"],
        damage: int = ENEMY_STATS["Gorehound"]["damage"],
        max_hp: int = ENEMY_STATS["Gorehound"]["max_hp"],
        contact_damage: int = ENEMY_STATS["Gorehound"]["contact_damage"],
        proj_speed: float = ENEMY_STATS["Gorehound"]["proj_speed"],
        fire_rate: float = ENEMY_STATS["Gorehound"]["fire_rate"],
    ):
        image = AssetManager.get_image("assets/enemies/gorehound.png", scale_by=0.6)
        super().__init__(
            pos=pos,
            image=image,
            speed=speed,
            damage=damage,
            max_hp=max_hp,
            contact_damage=contact_damage,
            hitbox_scale=0.65
        )

        self.contact_cooldown = 0.8
        self.contact_timer = 0.0

    def update(self, dt: float, surface=None, obstacles : pygame.sprite.Group =None, player=None, play_area: pygame.Rect | None = None, projectile_group: pygame.sprite.Group | None = None):
        super().update(dt, surface, obstacles, player, play_area, projectile_group)

        if self.contact_timer > 0:
            self.contact_timer -= dt

        if player is None or player.dead or self.is_dead:
            return

        # Poursuite directe et agressive du joueur
        direction = self.get_direction_to(player.get_target_position())
        self.update_position(direction * self.speed * dt, obstacles, play_area)
