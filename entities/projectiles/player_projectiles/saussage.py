import math
import pygame
from core.asset_manager import AssetManager
from entities.projectiles.projectile import Projectile


class Saussage(Projectile):
    """Projectile en forme de saucisse qui ne faait aucun dégat"""

    def __init__(
        self,
        area: pygame.Rect,
        pos: tuple[float, float] | pygame.Vector2,
        direction: tuple[float, float] | pygame.Vector2,
        owner: str,
        damage: int,
        speed: float,
        img_scale: float,
        source_player
        
    ):
        dir_vec = pygame.Vector2(direction)
        angle = -math.degrees(math.atan2(dir_vec.y, dir_vec.x)) if dir_vec.length_squared() > 0 else 0

        image = AssetManager.get_image("assets/player_projectile/merguez.png", scale_by=1.2, rotate=angle)

        super().__init__(
            play_area=area,
            pos=pos,
            direction=dir_vec,
            speed=speed,
            damage=damage,
            image=image,
            owner=owner,
            hitbox_scale=0.4,
            source_player=source_player
        )