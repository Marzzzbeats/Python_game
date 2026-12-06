import pygame


class ShadowCloneSprite(pygame.sprite.Sprite):
    def __init__(self, player, duration: float):
        super().__init__()
        self.image = player.image.copy()
        self.rect = player.rect.copy()
        self.remaining_duration = duration

    def update(self, dt: float):
        self.remaining_duration -= dt
        if self.remaining_duration <= 0:
            self.kill()