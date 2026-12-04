import pygame
from core.asset_manager import AssetManager
from entities.enemies.enemy import Enemy
from entities.projectiles.enemy_projectile.flask import Flask
import random
from core.constants import *

def case_libre(x,y,obstacles) :
    res = True
    for obstacle in obstacles :
        if obstacle.collidepoint(x,y):
            res = False
    return res

class BlightBrewer(Enemy):

    def __init__(self, 
                pos : pygame.Vector2 | tuple, 
                speed: float = ENEMY_BASE_SPEED*0.7,
                damage: int = ENEMY_BASE_PROJECTILE_DAMAGE*1.2,
                max_hp: int = ENEMY_BASE_MAX_HP*1.2,
                ):

        image = AssetManager.get_image('assets/enemies/blight_brewer.png')

        super().__init__(pos, image, speed, damage, max_hp, contact_damage=2, hitbox_scale=0.7)

        self.radius = 5
        self.owner = "BlightBrewer"

        self.fire_rate = 0.5  # tirs par seconde
        self.shoot_cooldown = 1.0 / self.fire_rate
        self.shoot_timer = self.shoot_cooldown * 0.5  

    def update(self, dt: float, surface=None, obstacles=None, player=None, play_area: pygame.Rect | None = None, projectile_group: pygame.sprite.Group | None = None):
        super().update(dt, surface, obstacles, player, play_area, projectile_group)

        if player is None or player.dead or self.is_dead:
            return

        if self.shoot_timer > 0:
            self.shoot_timer -= dt
        else :
            self.attack(dt, surface)
            self.shoot_timer = self.shoot_cooldown

    def attack(self, dt:float, surface, obstacles=None, player=None, play_area = None, projectile_group = None):

        for i in range(10):
            pos = pygame.Vector2(self.pos[0] + random.randint(-self.radius, self.radius), self.pos[1] + random.randint(-self.radius, self.radius))
            rect = pygame.Rect(pos.x, pos.y, 16,16)
            proj = Flask(play_area, pos, pygame.Vector2(0,0), self.speed, self.damage, self.image, self.owner)
            projectile_group.add(proj)

    