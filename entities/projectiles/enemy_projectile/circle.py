import pygame
import random
from entities.projectiles.enemy_projectile import circle_projectile


class Circle():
    """Crée le cercle de base d'attaque"""

    def __init__(self,
                 area: pygame.rect,
                 center: tuple[float, float] | pygame.Vector2,
                 direction : pygame.Vector2,
                 circle_coordinates : list[tuple],
                 projectile_group : pygame.sprite.Group,
                 proj_speed: int,
                 damage: int,
        ):
        
        self.area = area
        self.circle_center = center
        self.circle_direction = direction
        self.circle_coordinates = circle_coordinates
        self.all_proj = projectile_group
        self.inner_projectiles = pygame.sprite.Group() #groupe des projectiles internes au cerle
        self.circle_speed = 100

        nb_points = len(self.circle_coordinates)
        debut_trou = random.randint(0,nb_points)
        indices_a_retirer = {debut_trou, (debut_trou + 1) % nb_points, (debut_trou + 2) % nb_points}

        for i in range(nb_points):
            if i in indices_a_retirer:
                continue
            proj = pygame.Vector2(self.circle_coordinates[i])
            next = pygame.Vector2(self.circle_coordinates[(i+1)%len(self.circle_coordinates)]) #Le prochain dans la liste (le modulo permet que le dernier de la liste suive le premier)
            direction = (next - proj).normalize() 
            projectile = circle_projectile.CircleProjectile(area, proj, direction, speed=proj_speed, damage=damage)
            self.all_proj.add(projectile) #pour la gestion de la logique du jeu
            self.inner_projectiles.add(projectile) #et celui la pour la gestion de l'update propre au cercle


    def updateCoordinates(self):
        """Met a jour les coordonnées en fonction de la position de chaque projectile"""
        self.circle_coordinates = [] #Remet à zero et ne stock donc plus les coordonnées des projectiles morts
        for projectile in self.inner_projectiles :
            self.circle_coordinates.append(projectile.getPos())

    def update(self, dt):
        for i in range(len(self.circle_coordinates)):
            self.circle_coordinates[i] += self.circle_direction * self.circle_speed * dt
        self.updateCoordinates()
        self.inner_projectiles.update(dt)