import pygame
from core.asset_manager import AssetManager

class ShieldEffect(pygame.sprite.Sprite):
    """Affiche un bouclier temporaire autour du joueur."""

    def __init__(
        self,
        duration: float,
        player
    ):
        super().__init__()

        self.duration = max(0.001, duration)
        self.elapsed_time = 0.0

        self.player = player


        self.image = AssetManager.get_image("assets/spell/shield/shield.png", scale_by=0.15)
        # self.surface = pygame.Surface((size, size), pygame.SRCALPHA)
        # self.rect = self.surface.get_rect(center=(round(pos[0]), round(pos[1])))
        pos = self.player.hitbox.center
        self.rect = self.image.get_rect(center=(round(pos[0]), round(pos[1])))
    

    def update(self, dt: float) -> None:
        """Fait avancer l'animation puis supprime l'effet."""
        self.elapsed_time += dt

        self.rect.center = self.player.hitbox.center
        
        if self.elapsed_time >= self.duration:
            self.kill()
            return


    def draw(self, surface: pygame.Surface) -> None:
        """Dessine l'explosion."""
        surface.blit(self.image, self.rect)