import pygame
from entities.projectiles.projectile import Projectile
from core.constants import *
from core.asset_manager import AssetManager
import math

class CursedSaussage(Projectile):

    def __init__(self, play_area, pos, direction, image=None, owner="Boss", lifetime = 5, remaining_pierces = 0, hitbox_scale = 1, source_player = None):

        image = AssetManager.get_image("assets/enemy_projectile/cursed_saussage.png")

        super().__init__(play_area = play_area, 
                         pos = pos, 
                         direction = direction, 
                         speed = ENEMY_BASE_PROJECTILE_SPEED, 
                         damage = 1, 
                         image = image, 
                         owner = owner, 
                         lifetime = lifetime, 
                         remaining_pierces =remaining_pierces, 
                         hitbox_scale = hitbox_scale, 
                         source_player = source_player)

        self.angle_offset = 0.0
        
    def move(self, dt: float):
        """Met à jour la position et synchronise rect et hitbox."""

        self.angle_offset += dt * 3.0
        tangent = pygame.Vector2(-self.direction.y, self.direction.x) * math.sin(self.angle_offset) * 0.7
        combined_dir = (self.direction + tangent).normalize()

        self.pos += combined_dir * self.speed * dt
        self.rect.center = (round(self.pos.x), round(self.pos.y))
        self.hitbox.center = self.rect.center


    
