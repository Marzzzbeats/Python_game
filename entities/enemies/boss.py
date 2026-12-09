import pygame
import math
import random
from entities.projectiles.enemy_projectile.ball import BallProjectile
from entities.projectiles.enemy_projectile.circle import Circle
from entities.projectiles.enemy_projectile.flask import Flask
from entities.projectiles.enemy_projectile.spike import Spike
from core.asset_manager import AssetManager
from entities.enemies.enemy import Enemy
from copy import deepcopy
from core.constants import *
from core.enemy_loader import ENEMY_STATS

class FinalBoss(Enemy):

    def __init__(
        self,
        pos, 
        speed: float = ENEMY_STATS["Boss_1"]["speed"],
        damage: int = ENEMY_STATS["Boss_1"]["damage"],
        max_hp: int = ENEMY_STATS["Boss_1"]["max_hp"],
        contact_damage: int = ENEMY_STATS["Boss_1"]["contact_damage"],
        proj_speed: float = ENEMY_STATS["Boss_1"]["proj_speed"],
        fire_rate: float = ENEMY_STATS["Boss_1"]["fire_rate"],
        hitbox_scale = 0.6
    ):

        image = AssetManager.get_image('./assets/enemies/echo_shade.png', scale_by=0.8)
        self.contact_damage = contact_damage
        super().__init__(pos, image, speed, damage, max_hp, self.contact_damage, hitbox_scale)

        #habilities
        self.moove_habilities = ["normal", "focus", "cinderImp"]
        self.teleportations = ["teleportNear", "teleportRandom"]
        self.attacks = ["Null", "ball", "spikesRandom", "spikesAround", "xRay", "speedBall", "saussageBall", "waves", "speedWaves"]

        self.proj_speed = proj_speed
        self.speeds = {"basic": speed, "medium": speed*1.5, "fast": speed*2}

        self.change_moove_time = BOSS_BASE_CANGE_MOOVES_TIME
        self.change_attack_time = BOSS_BASE_CANGE_ATTACK_TIME


        #spikes random
        self.nb_spikes = 6
        self.nb_spikes_random = 25
        self.spikes_coordinates = []
        self.radius = 35

        self.salvo_count = 0

        self.shooting_rate = 0.5 #tirs par seconde
        self.shoot_cooldown = 1.0 / self.shooting_rate
        self.shoot_timer = self.shoot_cooldown * 0.5 

        self.owner = "Boss"

        self.current_attacks = ["Null", "Null"]
        self.current_moove = "normal"
        



    def baseMoove(self, dt, surface=None, obstacles : pygame.sprite.Group =None, player=None, play_area: pygame.Rect | None = None):
        """Déplacement habituel des ennemis (vers le joueur)"""
        direction = self.get_direction_to(player.rect.center)
        self.update_position(direction * self.speed * dt, obstacles, play_area)

    def normalMoove(self, dt, surface=None, obstacles : pygame.sprite.Group =None, player=None, play_area: pygame.Rect | None = None):
        """Se déplace vers le joueur de manière normale"""
        self.speed = self.speeds["basic"]
        self.baseMoove(dt, surface, obstacles, player, play_area)

    def focusMoove(self, dt, surface=None, obstacles : pygame.sprite.Group =None, player=None, play_area: pygame.Rect | None = None):
        """Se déplace vers le joueur de manière rapide, voire très rapide"""
        alvailable_speeds = ("medium", "fast")
        choice = random.choice(alvailable_speeds)
        self.speed = self.speeds[choice]
        self.baseMoove(dt, surface, obstacles, player, play_area)

    def CIMoove(self, dt, surface=None, obstacles : pygame.sprite.Group =None, player=None, play_area: pygame.Rect | None = None):
        dist = self.distance_to(player.rect.center)
        direction = self.get_direction_to(player.rect.center)
        
        move_speed = self.speed * self.slow_multiplier
        if dist < self.preferred_distance - 60:
            self.update_position(-direction * move_speed * dt, obstacles, play_area) #s'éloigne du player
        elif dist > self.preferred_distance + 60:
            #se rapproche doucement
            self.update_position(direction * (move_speed * 0.8) * dt, obstacles ,play_area) 

    def ballAttack(self, target_pos: tuple[float, float] | pygame.Vector2, area: pygame.Rect, projectile_group: pygame.sprite.Group):
        """Attaque ball de base"""
        direction = self.get_direction_to(target_pos)
        projectile =  BallProjectile(
            area=area,
            pos=self.rect.center,
            direction=direction,
            owner="enemy",
            speed=self.proj_speed,
            damage=self.damage
            )
        projectile_group.add(projectile)

    def spikesGetRandomWarningPositions(self, surface : pygame.surface.Surface, play_area : pygame.rect) -> list[pygame.rect.Rect]:
        """ Récupère les positions du warning et des attaques qui arriveront"""
        image = AssetManager.get_image("assets/enemy_projectile/placeholder_spikeborn.png")
        height = image.get_height()
        coordinates :list[pygame.rect.Rect] = []
        for i in range(self.nb_spikes_random):
            x = random.randint(play_area.left + height, play_area.right - height)
            y = random.randint(play_area.top + height, play_area.bottom - height)
            rect = image.get_rect(center = (x,y))
            coordinates.append(rect)
        return coordinates

    def spikesGetAroundWarningPositions(self, surface : pygame.Surface, player, play_area : pygame.rect):
        """Récupère les positions du warning et des attaques qui arriveront autour du joueur dans un rayon  plus ou moins grand"""
        image = AssetManager.get_image("assets/enemy_projectile/placeholder_spikeborn.png")
        height = image.get_height()
        coordinates :list[pygame.rect.Rect] = []
        for i in range(self.nb_spikes_random):
            x = random.randint(player.rect.centerx - self.radius, player.rect.centerx + self.radius)
            y = random.randint(player.rect.centery - self.radius, player.rect.centery + self.radius)
            if x <= surface.get_width() and x > 0 and y > 0 and y<surface.get_height() : #évite que l'ennemi attaque en dehors de la salle
                rect = image.get_rect(center = (x,y))
                coordinates.append(rect)
        return coordinates

    def displayWarnings(self, surface : pygame.surface.Surface, coordinates : list[pygame.Rect]):
        """Affiche les warnings"""

        image = AssetManager.get_image("assets/enemy_projectile/placeholder_spikeborn.png", scale_by=2.0)
        for co in coordinates :
            surface.blit(image, co)

    def spikesAttacks(self, dt:float, surface, obstacles=None, player=None, play_area = None, projectile_group = None):
        """Fais apparaitre des spikes à des endroits aléatoires"""
        for co in self.spikes_coordinates :
            proj = Spike(play_area,
                         co,
                         self.owner,
                         self.damage,
                         self.damage)
            projectile_group.add(proj)

    def speedAttack(self):
        """Auguemente la shooting rate pour une durée de 5 tirs"""
        self.shooting_rate = self.shooting_rate * 2
        self.salvo_count = 5

    def changeAttacks(self):
        """Change les attaques courantes, et reset le temps de changement d'attaques"""
        attacks = []
        alvaliables = deepcopy(self.attacks)
        attacks.append(random.choice(alvaliables))
        attacks.append(random.choice(alvaliables))
        self.current_attacks = attacks
        self.change_attack_time = random.randint(BOSS_BASE_CANGE_ATTACK_TIME-1, BOSS_BASE_CANGE_ATTACK_TIME+2)

    def changeMooves(self):
        """Change la méthode de déplacement du boss"""
        alvaliable = deepcopy(self.moove_habilities)
        self.current_moove = random.choice(alvaliable)


    

    
    
    

    


