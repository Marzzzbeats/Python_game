import pygame
from core.asset_manager import AssetManager


class MenuButton:
    def __init__(self, name: str, center: tuple[int, int], height: int):
        normal_path = f"assets/misc/{name}.png"
        selected_path = f"assets/misc/{name}_border.png"

        original = AssetManager.get_image(normal_path)
        height = max(1, height)
        width = max(1, round(original.get_width() * height / original.get_height()))
        size = (width, height)

        self.normal_image = AssetManager.get_image(normal_path, scale=size)
        self.selected_image = AssetManager.get_image(selected_path, scale=size)
        self.rect = self.normal_image.get_rect(center=center)

    def draw(self, screen: pygame.Surface, selected: bool):
        image = self.selected_image if selected else self.normal_image
        screen.blit(image, self.rect)