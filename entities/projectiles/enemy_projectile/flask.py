import pygame
from entities.projectiles.projectile import Projectile
from core.asset_manager import AssetManager
import math


class Flask(Projectile):

    def __init__(self,
                play_area : pygame.Rect, 
                start_pos : pygame.Vector2 | tuple, 
                target_pos : pygame.Vector2,
                damage : int, 
                owner : str, 
                flight_duration = 0.8,
                puddle_lifetime = 3.0,
                arc_height = 80,
                remaining_pierces : int = 0, 
                hitbox_scale : int = 1, 
                source_player= None):
        
        self.flask_image = AssetManager.get_image('assets/enemy_projectile/flask.png', scale_by=0.7)
        self.puddle_image = AssetManager.get_image('assets/enemy_projectile/puddle.png', scale_by=1.5)
        
        super().__init__(play_area=play_area, pos=start_pos, direction=(1,0), speed=0, damage=damage, image=self.flask_image, owner=owner, lifetime=puddle_lifetime, remaining_pierces=remaining_pierces, hitbox_scale=hitbox_scale, source_player=source_player)
        self.start_pos = start_pos
        self.target_pos = target_pos
        self.flight_duration = flight_duration
        self.flight_timer = 0
        self.elapsed_time = 0
        self.arc_height = arc_height

        self.isLanded = False
        self.permanent = True

    def update(self, dt):
        #airs
        if not self.isLanded :
            self.flight_timer += dt
            t=min(1.0, self.flight_timer / self.flight_duration)
            ground_pos = self.start_pos.lerp(self.target_pos, t)
            z_offset = math.sin(t * math.pi) * self.arc_height
            self.pos = pygame.Vector2(ground_pos.x, ground_pos.y - z_offset)
            self.rect.center = (round(self.pos.x), round(self.pos.y))
            if t>=1 :
                self._land()
            return

        #Partie au sol 
        self.elapsed_time += dt
        print(self.elapsed_time)
        if self.elapsed_time >= self.lifetime:
            self.kill()
            self._reset_hit_enemies()

    def _land(self):
        """Déclenche l'écrasement de la fiole et active la zone de dégâts."""
        self.isLanded = True
        self.pos = self.target_pos
        self.image = self.puddle_image
        self.rect = self.image.get_rect(center=(round(self.pos.x), round(self.pos.y)))
        self.hitbox = self.rect
        self.mask = pygame.mask.from_surface(self.image)


