import pygame
from entities.projectiles.projectile import Projectile
from core.asset_manager import AssetManager


class Flask(Projectile):

    def __init__(self,
                play_area : pygame.Rect, 
                pos : pygame.Vector2 | tuple, 
                direction : pygame.Vector2, 
                speed : float, 
                damage : int, 
                image : pygame.Surface, 
                owner : str, 
                lifetime : int = 3, 
                remaining_pierces : int = 0, 
                hitbox_scale : int = 1, 
                source_player= None):

        image = AssetManager.get_image('assets/enemy_projectile/flask.png')
        
        super().__init__(play_area, pos, direction, speed, damage, image, owner, lifetime, remaining_pierces, hitbox_scale, source_player)

