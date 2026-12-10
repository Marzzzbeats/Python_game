import pygame


class Obstacle(pygame.sprite.Sprite):
    """Classe de base pour tous les obstacles destructibles ou indestructibles du décor."""

    def __init__(self, grid_x: int, grid_y: int, image: pygame.Surface, play_surface: pygame.Surface, tile_size: float | None = None):
        super().__init__()

        self.grid_x = grid_x
        self.grid_y = grid_y
        self.play_surface = play_surface

        if tile_size is not None:
            width, height = image.get_size()
            size = self.get_scaled_size(width, height, tile_size)
            image = pygame.transform.scale(image, size)

        self.image = image
        self.rect = self.image.get_rect()
        
        if tile_size is None:
            self.hitbox = self.image.get_bounding_rect().scale_by(0.85)
        else:
            size = max(1, round(tile_size * 0.85))
            self.hitbox = pygame.Rect(0, 0, size, size)
        

    def scale_hitbox(self, size: tuple[int, int]):
        """Redimensionne la boîte de collision relative au centre du sprite."""
        self.hitbox.scale_by(size)
        self.hitbox.center = self.rect.center

    def set_position(self, center_pos: tuple[int, int]):
        """Positionne l'obstacle sur la surface de jeu."""
        self.rect.center = center_pos
        self.hitbox.center = center_pos

    def get_scaled_size(self, width: int, height: int, tile_size: float) -> tuple[int, int]:
        ratio = tile_size / max(width, height)
        return max(1, round(width * ratio)), max(1, round(height * ratio))

    def draw(self, surface: pygame.Surface | None = None):
        """Dessine l'obstacle sur la surface ciblée."""
        target = surface if surface is not None else self.play_surface
        target.blit(self.image, self.rect)
