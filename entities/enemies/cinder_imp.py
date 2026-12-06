import pygame
from core.asset_manager import AssetManager
from entities.enemies.enemy import Enemy
from entities.projectiles.enemy_projectile.ball import BallProjectile
from core.constants import ENEMY_BASE_PROJECTILE_DAMAGE, ENEMY_BASE_PROJECTILE_SPEED, ENEMY_BASE_MAX_HP, ENEMY_BASE_SPEED, ENEMY_BASE_CONTACT_DAMAGE


class CinderImp(Enemy):
    """Démon lanceur de boules de feu à distance."""

    def __init__(
        self,
        pos: tuple[float, float] | pygame.Vector2,
        speed: float = ENEMY_BASE_SPEED,
        damage: int = ENEMY_BASE_PROJECTILE_DAMAGE,
        max_hp: int = ENEMY_BASE_MAX_HP,
    ):
        image = AssetManager.get_image("assets/enemies/cinder_imp.png", scale_by=0.6)
        super().__init__(
            pos=pos,
            image=image,
            speed=speed,
            damage=damage,
            max_hp=max_hp,
            contact_damage=ENEMY_BASE_CONTACT_DAMAGE,
            hitbox_scale=0.6
        )

        self.fire_rate = 0.5  # tirs par seconde
        self.shoot_cooldown = 1.0 / self.fire_rate
        self.shoot_timer = self.shoot_cooldown * 0.5  # premier tir décalé

        # Comportement de distance
        self.preferred_distance = 320.0

    def shoot(self, target_pos: tuple[float, float] | pygame.Vector2, area: pygame.Rect, projectile_group: pygame.sprite.Group):
        """Crée et projette une boule de feu vers la cible."""
        direction = self.get_direction_to(target_pos)
        projectile = BallProjectile(
            area=area,
            pos=self.rect.center,
            direction=direction,
            owner="enemy",
            speed=ENEMY_BASE_PROJECTILE_SPEED,
            damage=self.damage
        )
        projectile_group.add(projectile)

    def update(self, dt: float, surface=None, obstacles=None, player=None, play_area: pygame.Rect | None = None, projectile_group: pygame.sprite.Group | None = None):
        super().update(dt, surface, obstacles, player, play_area, projectile_group)

        if player is None or player.dead or self.is_dead:
            return

        player_pos = player.get_target_position()

        # IA de déplacement : garde ses distances
        dist = self.distance_to(player_pos)
        direction = self.get_direction_to(player_pos)

        move_speed = self.speed * self.slow_multiplier
        if dist < self.preferred_distance - 60:
            # S'éloigne du joueur
            self.update_position(-direction * move_speed * dt, obstacles, play_area)
        elif dist > self.preferred_distance + 60:
            # Se rapproche prudemment
            self.update_position(direction * (move_speed * 0.8) * dt, obstacles ,play_area)

        # Rechargement et tir
        self.shoot_timer -= dt
        if self.shoot_timer <= 0:
            if projectile_group is not None and hasattr(player, "play_surface"):
                self.shoot(player_pos, play_area, projectile_group)
            self.shoot_timer = self.shoot_cooldown
