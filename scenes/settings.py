import pygame
from scenes.scene import Scene



class Settings(Scene):
    def __init__(self, game, main_menu):
        super().__init__(game)
        self.main_menu = main_menu

        font = pygame.font.Font(None, 48)
        self.title = font.render("Settings", True, "white")
        self.back = font.render("Retour", True, "gold")

    def draw(self):
        screen = self.game.screen
        screen.fill((0, 0, 0))
        x, y = screen.get_rect().center

        screen.blit(self.title, self.title.get_rect(center=(x, y - 64)))
        screen.blit(self.back, self.back.get_rect(center=(x, y)))

    def handle_events(self, event):
        super().handle_events(event)

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
                self.game.change_scene(self.main_menu)

        elif event.type == pygame.JOYBUTTONDOWN and event.button == 0:
            self.game.change_scene(self.main_menu)