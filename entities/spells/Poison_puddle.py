import pygame
from core.asset_manager import AssetManager
from systems.collision_system import collide_hitbox


class PoisonPuddle(pygame.sprite.Sprite):
    """Flaque de poison"""

    def __init__(
        self,
        owner: str,
        dot: int,
        source_player,
        duration: int
    ):
        self.player = source_player
        self.dot = dot
        self.owner = owner
        self.remaining_duration = duration

        # Récupération et transformation de l'image via l'AssetManager
        self.frames = AssetManager.get_images("assets/spell/poison_splash", scale_by=1)
        self.frames_amount = len(self.frames)

        self.animation_time = 0.0
        self.damage_timer = 0.0

        super().__init__()

        self.idx_frame = 0
        self.image = self.frames[self.idx_frame]

        self.rect = self.image.get_rect(center=self.player.rect.center)
        self.hitbox = self.image.get_bounding_rect(min_alpha=32).move(self.rect.topleft)


    def update(self, dt, enemies):
        self.damage_timer += dt
        while self.damage_timer >= 1.0:
            self.damage_timer -= 1.0
            for enemy in enemies:
                if collide_hitbox(self, enemy):
                    enemy.take_damage(self.dot)

        self.remaining_duration -= dt
        if self.remaining_duration <= 0:
            self.kill()
            return
        
        self.animation_time += dt
        while self.animation_time >= 0.1:
            self.animation_time -= 0.1
            self.idx_frame = (self.idx_frame + 1) % self.frames_amount
        self.image = self.frames[self.idx_frame]