import pygame
from entities.projectiles.projectile import Projectile
from core.asset_manager import AssetManager


class Spike(Projectile):

    def __init__(self, 
        play_area, 
        pos : pygame.Vector2,
        owner : str,  
        damage : int = 1):

        image = AssetManager.get_image("assets/enemy_projectile/spikeborn_proj.png", scale_by=2.0)

        super().__init__(
            play_area = play_area,
            pos = pos,
            direction = pygame.Vector2(0,0),
            speed = 0, 
            damage = damage,
            image = image,
            owner = owner,
            lifetime = 2,
            hitbox_scale = 0.7)

        self.permanent = True
        