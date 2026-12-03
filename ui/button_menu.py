import pygame
from ui.menu_button import MenuButton


class ButtonMenu:
    def __init__(self, names, center, button_height, gap):
        self.names = names
        self.buttons = []
        self.selected_index = 0
        self.stick_ready = True

        center_x, center_y = center
        spacing = button_height + gap
        first_y = center_y - (len(names) - 1) * spacing // 2

        for index, name in enumerate(names):
            position = (center_x, first_y + index * spacing)
            self.buttons.append(MenuButton(name, position, button_height))


    def move(self, direction):
        self.selected_index = (self.selected_index + direction) % len(self.buttons)


    def handle_event(self, event, allow_space=False):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_z, pygame.K_w):
                self.move(-1)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.move(1)
            elif event.key == pygame.K_RETURN or (allow_space and event.key == pygame.K_SPACE):
                return self.names[self.selected_index]

        elif event.type == pygame.JOYAXISMOTION and event.axis == 1:
            if abs(event.value) < 0.3:
                self.stick_ready = True
            elif self.stick_ready and abs(event.value) > 0.6:
                self.move(1 if event.value > 0 else -1)
                self.stick_ready = False

        elif event.type == pygame.JOYBUTTONDOWN and event.button == 0:
            return self.names[self.selected_index]

        return None


    def draw(self, screen):
        for index, button in enumerate(self.buttons):
            button.draw(screen, selected=(index == self.selected_index))