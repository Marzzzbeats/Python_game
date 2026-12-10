import pygame
import math
import random
from entities.projectiles.enemy_projectile.ball import BallProjectile
from entities.projectiles.enemy_projectile.circle import Circle
from entities.projectiles.enemy_projectile.flask import Flask
from entities.projectiles.enemy_projectile.spike import Spike
from entities.projectiles.enemy_projectile.cursed_saussage import CursedSaussage
from entities.projectiles.projectile import Projectile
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
        self.moove_habilities = ["normal", "focus", "ciM"]
        self.attacks = ["Null", "ball", "spikesRandom", "spikesAround", "xRay", "speedBall", "saussageBall", "waves", "speedWaves"]

        self.mooves = {"normal" : self.normalMoove, 
                       "focus": self.focusMoove,
                       "ciM": self.CIMoove}



        self.speeds = {"basic": ENEMY_BASE_SPEED, "medium": ENEMY_BASE_SPEED*1.25, "fast": ENEMY_BASE_SPEED*1.5}

        self.change_moove_time = BOSS_BASE_CANGE_MOOVES_TIME
        self.change_attack_time = BOSS_BASE_CANGE_ATTACK_TIME


        #spikes random
        self.nb_spikes = 6
        self.nb_spikes_random = 15
        self.spikes_coordinates = []
        self.radius = 100
        self.warning_cooldown = 2
        self.warning_timer = 0
    

        self.salvo_count = -1

        self.shooting_rate = fire_rate #tirs par seconde
        self.shoot_cooldown = 1.0 / self.shooting_rate
        self.shoot_timer = self.shoot_cooldown * 0.5 

        self.aim_duration = 1.2      # duree laser de visée
        self.lock_threshold = 0.25   # figee du rayon
        self.aim_timer = 0.0

        self.owner = "Boss"

        self.current_attacks = ["Null", "Null"]
        self.current_moove = "normal"

        self.state = "WAITING"

        self.preferred_distance = 500.00

        self.locked_target = None

        self.speed_used = False

        self.speed_set = False

        self.spike_attacking = False

        self.changeAttacks()
        

    def nullAttack(self):
        pass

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
        self.baseMoove(dt, surface, obstacles, player, play_area)

    def CIMoove(self, dt, surface=None, obstacles : pygame.sprite.Group =None, player=None, play_area: pygame.Rect | None = None):
        dist = self.distance_to(player.rect.center)
        direction = self.get_direction_to(player.rect.center)
        self.speed = self.speeds["basic"]
        
        move_speed = self.speed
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
            owner="Boss"
            )
        projectile_group.add(projectile)
        self.shoot_timer = self.shoot_cooldown * 0.5 
        if self.salvo_count > 0:
            self.salvo_count-=1

    def spikesGetRandomWarningPositions(self, surface : pygame.surface.Surface, play_area : pygame.rect) -> list[pygame.rect.Rect]:
        """ Récupère les positions du warning et des attaques qui arriveront"""
        image = AssetManager.get_image("assets/enemy_projectile/placeholder_spikeborn.png", scale_by=2.0)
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
        image = AssetManager.get_image("assets/enemy_projectile/placeholder_spikeborn.png", scale_by=2.0)
        height = image.get_height()
        coordinates :list[pygame.rect.Rect] = []
        for i in range(self.nb_spikes):
            x = random.randint(player.rect.centerx - self.radius, player.rect.centerx + self.radius)
            y = random.randint(player.rect.centery - self.radius, player.rect.centery + self.radius)
            if x <= play_area.right and x > 0 and y > 0 and y<play_area.bottom : #évite que l'ennemi attaque en dehors de la salle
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
                         pygame.Vector2(co.centerx, co.centery),
                         self.owner,
                         self.damage)
            projectile_group.add(proj)
            self.shoot_timer = self.shoot_cooldown * 0.5 
        self.spikes_coordinates.clear()

    def speedAttack(self):
        """Auguemente la shooting rate pour une durée de 5 tirs"""
        self.shooting_rate = self.shooting_rate * 2
        self.shoot_cooldown = 1.0 / self.shooting_rate
        self.salvo_count = 5

    def resetSpeed(self):
        self.shooting_rate = self.shooting_rate / 2
        self.shoot_cooldown = 1.0 / self.shooting_rate

    def createCircle(self, r:float, center:tuple)->list:
        """Renvoie des coordonnées de points compris dans le permietre d'un cercle, utilisé pour wave attack et speed waves"""
        coordinates = []
        theta = 0
        cx = center[0]
        cy = center[1]
        x = 0
        y = 0
        for i in range(16):
            x = cx + r * math.cos(theta)
            y = cy + r * math.sin(theta)
            coordinates.append((x,y))
            theta += (math.pi / 8)
        return coordinates

    def waveAttack(self, dt:float, surface, obstacles=None, player=None, play_area = None, projectile_group = None):
        """Wave attack classique (comme les bloodwing)"""
        coordinates = self.createCircle(self.radius, self.pos)
        Circle(play_area, self.pos, pygame.Vector2(0,1), coordinates, projectile_group)
        if self.salvo_count >0:
            self.salvo_count-=1



    def saussageAttack(self, target_pos, play_area = None, projectile_group = None):
        """Attaque qui quand le player est touché, annule l'effet de ses projectiles, et les transforme en suacisse pendant 2 secondes"""
        direction = self.get_direction_to(target_pos)
        projectile =  CursedSaussage(
            play_area=play_area,
            pos=self.rect.center,
            direction=direction
            )
        projectile_group.add(projectile)


    def xrayAim(self, start:pygame.Vector2, target: pygame.Vector2, obstacles=None, play_area : pygame.Rect=None):
        """créee le rayon, le prolonge et le coupe à la fin de la salle"""
        direction = target - start
        direction = direction.normalize()
        if play_area is not None :
            max_dist = math.sqrt(play_area.height**2 + play_area.width**2) #Diagonale de la salle
            end = start + direction*max_dist

            
            clipped = play_area.clipline(start.x, start.y, end.x, end.y) #crop dans le rect play_area (pour pas que le laser sorte)
            if clipped :
                end = pygame.Vector2(clipped[1]) #ici, le deuxième mebre du tuple, soit la fin du rayon

            return end 
        else:
            return None

    def xRayAttack(self, play_area: pygame.Rect, projectile_group: pygame.sprite.Group):
        if self.locked_target is None or projectile_group is None :
            return

        start = pygame.Vector2(self.rect.center)
        direction = self.locked_target - start
        angle = math.degrees(math.atan2(-direction.y, direction.x))

        img = AssetManager.get_image("assets/enemy_projectile/laser_attack.png")
        img = pygame.transform.rotate(img, angle)
        proj = Projectile(
            play_area=play_area,
            pos=start,
            direction=direction.normalize(),
            speed = 2000.0,
            damage = self.damage,
            image=img,
            owner=self.owner)
        projectile_group.add(proj)

    def displayLaser(self, surface):
        if self.state == "AIMING" and self.locked_target is not None:
            start = self.rect.center
            end = (round(self.locked_target[0]), round(self.locked_target[1]))

            is_locked = self.aim_timer <= self.lock_threshold
            if is_locked:
                pygame.draw.line(surface, (255, 255, 200), start, end, 4)
                pygame.draw.circle(surface, (255, 80, 80), end, 6)
            else:
                if int(self.aim_timer * 15) % 2 == 0: #fait varier la largeur du rayon
                    width = 2
                else :
                    width = 1
                pygame.draw.line(surface, (255, 40, 40), start, end, width)

    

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
        self.change_moove_time = random.randint(BOSS_BASE_CANGE_MOOVES_TIME-1, BOSS_BASE_CANGE_MOOVES_TIME+2)
        self.speed_set = False


    def update(self, dt: float, surface=None, obstacles=None, player=None, play_area: pygame.Rect | None = None, projectile_group: pygame.sprite.Group | None = None):
        super().update(dt, surface, player, obstacles, play_area, projectile_group)

        if player is None or player.dead or self.is_dead:
            return

        print(
            "Attacks:", self.current_attacks,
            "Shoot:", round(self.shoot_timer, 2),
            "Warning:", round(self.warning_timer, 2),
            "Spike attacking:", self.spike_attacking
        )


        #gestion des mouvements
        if self.current_moove == "normal" :
            self.normalMoove(dt, surface, obstacles, player, play_area)
        elif self.current_moove == "focus":
            if not self.speed_set :
                alvailable_speeds = ("medium", "fast")
                choice = random.choice(alvailable_speeds)
                self.speed = self.speeds[choice]
                self.speed_set = True
            self.focusMoove(dt, surface, obstacles, player, play_area)
        elif self.current_moove == "ciM":
            self.CIMoove(dt, surface, obstacles, player, play_area)
        
        self.change_moove_time -= dt
        if self.change_moove_time <= 0:
            self.changeMooves()

        self.change_attack_time -=dt
        if self.change_attack_time <=0:
            self.changeAttacks()

        #gestion des attaques
        at1 = self.current_attacks[0]
        at2 = self.current_attacks[1]

        self.shoot_timer-=dt

        if (at1 == "speedBall" or at1 == "speedWaves" or at2 == "speedBall" or at2 == "speedWaves") and not self.speed_used:
            self.speedAttack()
            self.speed_used = True

        if self.salvo_count == 0:
            self.resetSpeed()
            self.salvo_count = -1
            self.speed_used = False

        if self.warning_timer >0:
            self.warning_timer-=dt
        else:
            if self.spike_attacking:
                self.spikesAttacks(dt, surface, obstacles, player, play_area, projectile_group)
                self.spike_attacking = False

        if self.state == "AIMING":
            self.aim_timer-=dt 
            if self.aim_timer > self.lock_threshold:
                start = pygame.Vector2(self.rect.center)
                target = pygame.Vector2(player.get_target_position())
                self.locked_target = self.xrayAim(start, target, obstacles, play_area)

            if self.aim_timer <= 0 :
                self.xRayAttack(play_area, projectile_group)
                self.state = "WAITING"
                self.locked_target = None

        if self.shoot_timer <=0:
            if at1 == "Null" or at2 == "Null":
                self.nullAttack()
            if at1 == "ball" or at2 == "ball" or at1 == "speedBall" or at2 =="speedBall":
                target_pos = player.get_target_position()
                self.ballAttack(target_pos, play_area, projectile_group)
                self.shoot_timer = self.shoot_cooldown
            if (at1 == "spikesRandom" or at2 == "spikesRandom") and not self.spike_attacking:
                self.spikes_coordinates = self.spikesGetRandomWarningPositions(surface, play_area)
                self.warning_timer = self.warning_cooldown
                self.shoot_timer = self.shoot_cooldown
                self.spike_attacking = True
                print("SPIKES RANDOM TRIGGERED")
            if (at1 =="spikesAround" or at2 == "spikesAround") and not self.spike_attacking:
                self.spikes_coordinates = self.spikesGetAroundWarningPositions(surface, player, play_area)
                self.warning_timer = self.warning_cooldown
                self.shoot_timer = self.shoot_cooldown
                self.spike_attacking = True
            if at1 == "xRay" or at2 == "xRay":
                self.locked_target = player.get_target_position()
                self.state = "AIMING"
                self.aim_timer = self.aim_duration
                self.shoot_timer = self.shoot_cooldown
            if at1 == "waves" or at2 == "waves" or at1 == "speedWaves" or at2 == "speedWaves":
                self.waveAttack(dt, surface, obstacles, player, play_area, projectile_group)
                self.shoot_timer = self.shoot_cooldown
            if at1 == "saussageBall" or at2 == "saussageBall":
                target_pos = player.get_target_position()
                self.saussageAttack(target_pos, play_area, projectile_group)
                self.shoot_timer = self.shoot_cooldown




    def draw(self, surface):
        super().draw(surface)

        if self.warning_timer > 0:
            self.displayWarnings(surface, self.spikes_coordinates)

        self.displayLaser(surface)
