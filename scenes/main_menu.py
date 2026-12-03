import pygame

from core.asset_manager import AssetManager
from scenes.gameplay import Gameplay
from scenes.scene import Scene
from scenes.settings import Settings
from ui.button_menu import ButtonMenu


class MainMenu(Scene):
    OPTIONS = ("jouer", "parametres", "quitter")

    MAGE_HEIGHT = 0.24
    MAGE_LEFT_MARGIN = 0.1
    MAGE_BOTTOM_MARGIN = 0.08

    def __init__(self, game):
        super().__init__(game)

        self.joystick = None
        if pygame.joystick.get_count() > 0:
            self.joystick = pygame.joystick.Joystick(0)

        screen = self.game.screen
        width, height = screen.get_size()

        self.background = AssetManager.get_image("assets/scenes/main_menu.png", scale=screen.get_size(),)

        mage_path = "assets/misc/mage_assis.png"
        mage_height = round(height * self.MAGE_HEIGHT)
        mage_size = self.size_for_height(mage_path, mage_height)
        self.mage = AssetManager.get_image(mage_path, scale=mage_size)
        self.mage_rect = self.mage.get_rect(bottomleft=(round(width * self.MAGE_LEFT_MARGIN), height - round(height * self.MAGE_BOTTOM_MARGIN),))

        self.menu = ButtonMenu(
            names=self.OPTIONS,
            center=screen.get_rect().center,
            button_height=max(1, height // 10),
            gap=height // 40,
        )


    def size_for_height(self, path, height):
        image = AssetManager.get_image(path)
        height = max(1, height)
        width = round(image.get_width() * height / image.get_height())
        return max(1, width), height
    

    def handle_events(self, event):
        super().handle_events(event)
        choice = self.menu.handle_event(event, allow_space=True)

        if choice == "jouer":
            self.game.change_scene(Gameplay(self.game))
        elif choice == "parametres":
            self.game.change_scene(Settings(self.game, self))
        elif choice == "quitter":
            self.game.running = False


    def draw(self):
        screen = self.game.screen
        screen.blit(self.background, (0, 0))
        screen.blit(self.mage, self.mage_rect)
        self.menu.draw(screen)