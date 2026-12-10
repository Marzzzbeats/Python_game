import pygame
from core.asset_manager import AssetManager
from entities.enemies.enemy import Enemy
from entities.projectiles.enemy_projectile.flask import Flask
import random
from core.enemy_loader import ENEMY_STATS

class BlightBrewer(Enemy):

    def __init__(
        self, 
        pos : pygame.Vector2 | tuple, 
        speed: float = ENEMY_STATS["BlightBrewer"]["speed"],
        damage: int = ENEMY_STATS["BlightBrewer"]["damage"],
        max_hp: int = ENEMY_STATS["BlightBrewer"]["max_hp"],
        contact_damage: int = ENEMY_STATS["BlightBrewer"]["contact_damage"],
        proj_speed: float = ENEMY_STATS["BlightBrewer"]["proj_speed"],
        fire_rate: float = ENEMY_STATS["BlightBrewer"]["fire_rate"],
    ):

        image = AssetManager.get_image('assets/enemies/blight_brewer.png', scale_by=0.7)

        super().__init__(pos, image, speed, damage, max_hp, contact_damage=contact_damage, hitbox_scale=0.7)

        self.radius = 30
        self.owner = "BlightBrewer"

        self.proj_speed = proj_speed
        self.fire_rate = fire_rate  # tirs par seconde
        self.shoot_cooldown = 1.0 / self.fire_rate
        self.shoot_timer = self.shoot_cooldown * 0.5  

    def update(self, dt: float, surface=None, obstacles=None, player=None, play_area: pygame.Rect | None = None, projectile_group: pygame.sprite.Group | None = None):
        super().update(dt, surface, obstacles, player, play_area, projectile_group)

        if player is None or player.dead or self.is_dead:
            return


        direction = self.get_direction_to(player.get_target_position())
        self.update_position(direction * self.speed * dt, obstacles, play_area)

        
        if self.shoot_timer > 0:
            self.shoot_timer -= dt
        else :
            self.attack(dt, surface, obstacles, player, play_area, projectile_group)
            self.shoot_timer = self.shoot_cooldown

    def attack(self, dt:float, surface, obstacles=None, player=None, play_area = None, projectile_group = None):

        start_pos = pygame.Vector2(self.rect.center)
        x, y = player.get_target_position()
        target_pos = pygame.Vector2(x + random.randint(-self.radius, self.radius), y + random.randint(-self.radius, self.radius))

        if play_area is not None:
            target_pos.x = max(play_area.left +16, min(play_area.right-16, target_pos.x))   
            target_pos.y = max(play_area.top + 16, min(play_area.bottom -16, target_pos.y))

        distance = start_pos.distance_to(target_pos)
        flight_duration = max(0.35, distance / self.proj_speed)
        proj = Flask(play_area=play_area, start_pos=start_pos, target_pos=target_pos, damage=self.damage, owner=self.owner, flight_duration=flight_duration, puddle_lifetime=3.0, arc_height=90.0)
        projectile_group.add(proj) 