import pygame
from core.asset_manager import AssetManager
from entities.enemies.enemy import Enemy
from entities.projectiles.enemy_projectile.spike import Spike
import random
from core.enemy_loader import ENEMY_STATS

class Spikeborn(Enemy):
    """Ennemi lourdement cuirassé, lent mais doté d'une forte résistance."""

    def __init__(
        self,
        pos: tuple[float, float] | pygame.Vector2,
        speed: float = ENEMY_STATS["Spikeborn"]["speed"],
        damage: int = ENEMY_STATS["Spikeborn"]["damage"],
        max_hp: int = ENEMY_STATS["Spikeborn"]["max_hp"],
        contact_damage: int = ENEMY_STATS["Spikeborn"]["contact_damage"],
        proj_speed: float = ENEMY_STATS["Spikeborn"]["proj_speed"],
        fire_rate: float = ENEMY_STATS["Spikeborn"]["fire_rate"],
    ):
        image = AssetManager.get_image("assets/enemies/spikeborn.png", scale_by=0.65)
        super().__init__(
            pos=pos,
            image=image,
            speed=speed,
            damage=damage,
            max_hp=max_hp,
            contact_damage=contact_damage,
            hitbox_scale=0.7
        )
        self.nb_spikes = 5
        self.attacking = False

        self.fire_rate = fire_rate  # tirs par seconde
        self.shoot_cooldown = 1.0 / self.fire_rate
        self.shoot_timer = self.shoot_cooldown * 0.5  

        self.warning_cooldown = 2
        self.warning_timer = 0
        self.warning_positions = []


    def update(self, dt: float, surface=None, obstacles=None, player=None, play_area: pygame.Rect | None = None, projectile_group: pygame.sprite.Group | None = None):
        super().update(dt, surface, obstacles, player, play_area, projectile_group)

        if player is None or player.dead or self.is_dead:
            return

        if not self.attacking : #stoppe le déplacement de l'ennnemi quand il attaque
            direction = self.get_direction_to(player.get_target_position())
            self.update_position(direction * self.speed * dt, obstacles, play_area)

        if self.shoot_timer > 0:
            self.shoot_timer -= dt
        else :
            self.warning_positions = self.getWarningPositions(surface)
            self.warning_timer = self.warning_cooldown
            self.attacking = True
            self.shoot_timer = self.shoot_cooldown

        if self.attacking :
            if self.warning_timer > 0 :
                self.warning_timer -= dt
            else :
                self.attack(dt, surface, obstacles, player, play_area, projectile_group)
                self.attacking = False




    def getWarningPositions(self, surface : pygame.surface.Surface) -> list[pygame.rect.Rect]:
        """ Récupère les positions du warning et des attaques qui arriveront"""
        image = AssetManager.get_image("assets/enemy_projectile/placeholder_spikeborn.png")
        height = image.get_height()
        coordinates :list[pygame.rect.Rect] = []
        max_radius = self.image.get_width() + height*2
        for i in range(self.nb_spikes):
            x = random.randint(int(self.pos.x - max_radius), int(self.pos.x + max_radius))
            y = random.randint(int(self.pos.y - max_radius), int(self.pos.y + max_radius))
            if x <= surface.get_width() and x > 0 and y > 0 and y<surface.get_height() : #évite que l'ennemi attaque en dehors de la salle
                rect = image.get_rect(center = (x,y))
                coordinates.append(rect)
        return coordinates

    def displayWarnings(self, surface : pygame.surface.Surface, coordinates : list[pygame.Rect]):
        """Affiche les warnings"""

        image = AssetManager.get_image("assets/enemy_projectile/placeholder_spikeborn.png", scale_by=2.0)
        for co in coordinates :
            surface.blit(image, co)

    def draw(self, surface: pygame.Surface):
        """ Override de draw pour rajouter l'affichage des warning"""
        super().draw(surface)

        if self.warning_timer > 0:
            self.displayWarnings(surface, self.warning_positions)

    def attack(self, dt:float, surface, obstacles=None, player=None, play_area = None, projectile_group = None):
        """Attaque de l'ennemi"""
        for co in self.warning_positions :
            proj = Spike(play_area, co.center, "spikeborn", self.damage)
            projectile_group.add(proj)


