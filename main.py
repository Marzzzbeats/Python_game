import os
os.environ["PYGAME_BLEND_ALPHA_SDL2"] = "1"


import pygame
from core.constants import DEFAULT_SCREEN_HEIGHT, DEFAULT_SCREEN_WIDTH
from game import Game
from core.sound_manager import SoundManager



def main():
    """Point d'entrée du jeu."""
    pygame.init()
    pygame.joystick.init()

    SoundManager.init("assets/sounds", channels=16)
    SoundManager.play_music("assets/sounds/Dungeon3.wav") #music made by @00_Corrupted_00

    # Détection de la résolution écran avec repli sécurisé
    try:
        sizes = pygame.display.get_desktop_sizes()
        if sizes:
            monitor_width, monitor_height = sizes[0]
        else:
            monitor_width, monitor_height = DEFAULT_SCREEN_WIDTH, DEFAULT_SCREEN_HEIGHT
    except (AttributeError, IndexError):
        monitor_width, monitor_height = DEFAULT_SCREEN_WIDTH, DEFAULT_SCREEN_HEIGHT

    game = Game(monitor_width, monitor_height)
    game.run()


    SoundManager.shutdown()



    pygame.quit()



if __name__ == "__main__":
    main()


 