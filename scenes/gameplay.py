import pygame
from core.asset_manager import AssetManager
from core.constants import (
    COLOR_BG,
    COLOR_HITBOX_DEBUG,
    COLOR_PLAY_AREA_BORDER,
    DEBUG_MODE,
    GAME_SURFACE_HEIGHT_RATIO,
    GAME_SURFACE_WIDTH_RATIO,
    OFFSET_X_RATIO,
    OFFSET_Y_RATIO,
    PLAY_AREA_H_RATIO,
    PLAY_AREA_W_RATIO,
    PLAY_AREA_X_RATIO,
    PLAY_AREA_Y_RATIO,
)
from entities.player import Player
from rooms.room_manager import RoomManager
from entities.interactables.reward_manager import RewardManager
from scenes.scene import Scene
from scenes.settings import Settings
from ui.button_menu import ButtonMenu
from systems.collision_system import CollisionSystem
from ui.hud import HUD


class Gameplay(Scene):
    """Scène principale du jeu orchestrant le joueur, la salle courante, les collisions et l'interface."""

    def __init__(self, game):
        super().__init__(game)

        screen_w, screen_h = self.game.screen.get_size()

        # Surface de jeu intérieure et positionnement
        game_width = screen_w * GAME_SURFACE_WIDTH_RATIO
        game_height = screen_h * GAME_SURFACE_HEIGHT_RATIO
        self.play_surface = pygame.Surface((game_width, game_height))
        self.offset_x = screen_w * OFFSET_X_RATIO
        self.offset_y = screen_h * OFFSET_Y_RATIO

        # Aire de déplacement restreinte (à l'intérieur du cadre de jeu)
        self.play_area = pygame.Rect(
            self.play_surface.get_width() * PLAY_AREA_X_RATIO,
            self.play_surface.get_height() * PLAY_AREA_Y_RATIO,
            self.play_surface.get_width() * PLAY_AREA_W_RATIO,
            self.play_surface.get_height() * PLAY_AREA_H_RATIO
        )

        # Groupe global pour tous les projectiles (joueur + ennemis)
        self.all_projectiles = pygame.sprite.Group()

        # Gestionnaire des rewards
        self.reward_manager = RewardManager()
        self.debug_upgrade_ids = list(self.reward_manager.data)
        self.debug_upgrade_index = 0
        self.debug_upgrade_menu_open = False

        # Joueur
        self.player = Player(self.play_surface, self.play_area, self.all_projectiles)

        # Gestionnaire de salles et progression
        self.room_manager = RoomManager("data/rooms.json")
        self.current_room = self.room_manager.reset(
            play_surface=self.play_surface,
            play_area=self.play_area,
            reward_manager=self.reward_manager,
            player_upgrades=self.player.upgrades,
            attack_element=self.player.attack_element
        )
        self.transitioning = False
        self.victory = False

        # Interface HUD
        self.hud = HUD(self.game.screen.get_size())
        
        self.paused = False
        self.pause_overlay = pygame.Surface((screen_w, screen_h), pygame.SRCALPHA)
        self.pause_overlay.fill((0, 0, 0, 155))

        self.pause_menu = ButtonMenu(
            names=("reprendre", "parametres", "menu"),
            center=(screen_w // 2, screen_h // 2),
            button_height=max(1, screen_h // 10),
            gap=screen_h // 40,
        )

        self.tab_open = False
        self.combat_start_time = pygame.time.get_ticks() + 3000
        self.countdown_font = AssetManager.get_font("assets/fonts/Jacquard12-Regular.ttf", 220)

        self.run_time = 0.0


    def restart_game(self):
        """Réinitialise la partie après un Game Over."""
        self.victory = False
        self.transitioning = False
        self.run_time = 0.0
        self.all_projectiles.empty()
        self.player = Player(self.play_surface, self.play_area, self.all_projectiles)
        self.current_room = self.room_manager.reset(self.play_surface, self.play_area, self.reward_manager, self.player.upgrades, self.player.attack_element)
        self.hud.reset_game_over()
        self.combat_start_time = pygame.time.get_ticks() + 3000

    def advance_to_next_room(self):
        """Passe à la salle suivante tout en conservant l'état du joueur."""
        self.player.player_projectiles.empty()
        self.all_projectiles.empty()
        self.player.spawn_arcanic_crystal(self.all_projectiles)

        next_room = self.room_manager.next_room(self.play_surface, self.play_area, self.reward_manager,self.player.upgrades, self.player.attack_element)
        if next_room is None:
            self.victory = True
            return

        if self.player.active_decoy is not None:
            self.player.active_decoy.kill()
            self.player.active_decoy = None

        self.current_room = next_room 
               
        # Recentrer le joueur sur la nouvelle salle
        self.player.rect.center = self.play_surface.get_rect().center
        self.player.sync_hitbox()
        self.transitioning = False

    def check_transition(self) -> None:
        door = self.current_room.selected_door
        if door is not None and not self.transitioning:
            self.transitioning = True
            self.player.add_upgrade(door.reward_id, self.reward_manager.data[door.reward_id])
            self.advance_to_next_room()


    def _handle_spells(self, event: pygame.event.Event):
        if self.player.dead:
            return

        spell = None

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_j:
                spell = self.player.spell_1
            elif event.key == pygame.K_k:
                spell = self.player.spell_2

        elif event.type == pygame.JOYBUTTONDOWN:
            if event.button == 2:
                spell = self.player.spell_1
            elif event.button == 1:
                spell = self.player.spell_2

        if spell is not None:
            spell.cast(self.player, self.current_room)

    def handle_events(self, event: pygame.event.Event):
        super().handle_events(event)

        if self.player.dead or self.victory:
            choice = self.hud.handle_game_over_event(event)
            if choice == "reessayer":
                self.restart_game()
            elif choice == "menu":
                from scenes.main_menu import MainMenu
                self.game.change_scene(MainMenu(self.game))

            return

        if event.type == pygame.KEYDOWN:
            # Touche ECHAP : menu pause
            if event.key == pygame.K_ESCAPE:
                self.paused = not self.paused
                if self.paused:
                    self.pause_menu.selected_index = 0
                    self.pause_menu.stick_ready = True
                return

            if self.paused:
                choice = self.pause_menu.handle_event(event)
                if choice == "reprendre":
                    self.paused = False
                elif choice == "parametres":
                    self.game.change_scene(Settings(self.game, self))
                elif choice == "menu":
                    from scenes.main_menu import MainMenu
                    self.game.change_scene(MainMenu(self.game))
                return


            # Touche F3 : bascule du mode débug
            elif event.key == pygame.K_F3 or event.key == pygame.K_3:
                if DEBUG_MODE:
                    DEBUG_MODE.pop()
                    self.debug_upgrade_menu_open = False
                else:
                    DEBUG_MODE.append(1)

            # Touche V : menu pour prendre des upgrade
            elif event.key == pygame.K_v and DEBUG_MODE and not self.player.dead:
                if self.debug_upgrade_ids:
                    self.debug_upgrade_menu_open = not self.debug_upgrade_menu_open

            elif self.debug_upgrade_menu_open:
                count = len(self.debug_upgrade_ids)
                if event.key == pygame.K_LEFT:
                    self.debug_upgrade_index = (self.debug_upgrade_index - 1) % count
                elif event.key == pygame.K_RIGHT:
                    self.debug_upgrade_index = (self.debug_upgrade_index + 1) % count
                elif event.key == pygame.K_RETURN:
                    upgrade_id = self.debug_upgrade_ids[self.debug_upgrade_index]
                    data = self.reward_manager.data[upgrade_id]
                    self.player.add_upgrade(upgrade_id, data)
                    self.debug_upgrade_menu_open = False
                return

            # Touche B : clear la salle
            elif event.key == pygame.K_b and DEBUG_MODE:
                room = self.current_room
                room.all_enemies.clear()
                for enemy in room.enemies.sprites():
                    enemy.kill()
            
            elif event.key == pygame.K_TAB:
                self.tab_open = not self.tab_open


        elif event.type == pygame.JOYBUTTONDOWN:
            # Bouton 8 : bascule du mode débug
            if event.button == 8:
                if DEBUG_MODE:
                    DEBUG_MODE.pop()
                    self.debug_upgrade_menu_open = False
                else:
                    DEBUG_MODE.append(1)

            # Bouton 3 : menu pour prendre des upgrade
            elif event.button == 3 and DEBUG_MODE and not self.player.dead:
                if self.debug_upgrade_ids:
                    self.debug_upgrade_menu_open = not self.debug_upgrade_menu_open

            elif self.debug_upgrade_menu_open:
                if event.button == 4:
                    upgrade_id = self.debug_upgrade_ids[self.debug_upgrade_index]
                    data = self.reward_manager.data[upgrade_id]
                    self.player.add_upgrade(upgrade_id, data)
                    self.debug_upgrade_menu_open = False
                return

            # Bouton 9 : recommencer
            elif event.button == 9 and self.player.dead:
                self.restart_game()

        elif event.type == pygame.JOYHATMOTION and self.debug_upgrade_menu_open:
            count = len(self.debug_upgrade_ids)
            hat_x, _ = event.value
            if hat_x == -1:
                self.debug_upgrade_index = (self.debug_upgrade_index - 1) % count
            elif hat_x == 1:
                self.debug_upgrade_index = (self.debug_upgrade_index + 1) % count
            return

        if not (self.debug_upgrade_menu_open or self.tab_open or self.paused):
            self._handle_spells(event)

    def update(self, dt: float):
        if pygame.time.get_ticks() < self.combat_start_time:
            return
        
        if self.debug_upgrade_menu_open or self.tab_open or self.paused:
            return

        # En cas de mort du joueur, seule son animation finale et le fondu continuent
        if self.player.dead or self.victory:
            self.player.animate(dt)
            return

        self.run_time += dt

        # Mise à jour du joueur
        self.player.update(dt, self.current_room.obstacles)

        # Mise à jour de la salle et des ennemis
        self.current_room.update(dt, self.player, self.all_projectiles, DEBUG_MODE)

        # Vérifie le choix de l'amélioration et du passage a la room suivante
        manager = self.room_manager
        is_last_tier = manager.current_tier + 1 >= manager.get_tier_count()
        if is_last_tier and self.current_room.is_cleared():
            self.victory = True
            return
        self.check_transition()

        # Mise à jour des projectiles
        self.all_projectiles.update(dt)

        # Détection et résolution des collisions via le CollisionSystem
        CollisionSystem.handle_player_projectiles_vs_enemies(
            self.player.player_projectiles,
            self.current_room.enemies,
            effects=self.current_room.effects
        )
        CollisionSystem.handle_enemy_projectiles_vs_player(
            self.current_room.enemy_projectiles,
            self.player
        )
        CollisionSystem.handle_projectiles_vs_obstacles(
            self.player.player_projectiles,
            self.current_room.obstacles
        )
        CollisionSystem.handle_projectiles_vs_obstacles(
            self.current_room.enemy_projectiles,
            self.current_room.obstacles
        )
        CollisionSystem.handle_player_vs_enemies_contact(
            self.player,
            self.current_room.enemies
        )

    def draw(self):
        # Arrière-plan de la fenêtre
        self.game.screen.fill(COLOR_BG)

        # 1. Rendu de la salle (fond, obstacles, ennemis)
        self.current_room.draw(self.play_surface, DEBUG_MODE)

        # 2. Rendu du joueur
        self.player.draw(self.play_surface, DEBUG_MODE)

        # 3. Rendu des projectiles
        self.player.player_projectiles.draw(self.play_surface)
        self.current_room.enemy_projectiles.draw(self.play_surface)

        # 4. Rendu de la bordure d'aire de jeu (en débug ou léger contour)
        if DEBUG_MODE:
            pygame.draw.rect(self.play_surface, COLOR_PLAY_AREA_BORDER, self.play_area, 2)
            for proj in self.all_projectiles:
                pygame.draw.rect(self.play_surface, COLOR_HITBOX_DEBUG, proj.hitbox, 1)

        # 4.5. Decompte
        remaining_ms = self.combat_start_time - pygame.time.get_ticks()
        if remaining_ms > 0:
            seconds = (remaining_ms + 999) // 1000
            text = self.countdown_font.render(str(seconds), True, "white")
            rect = text.get_rect(center=self.play_surface.get_rect().center)
            self.play_surface.blit(text, rect)


        # 5. Affichage de la surface de jeu sur l'écran principal
        self.game.screen.blit(self.play_surface, (self.offset_x, self.offset_y))

        # 6. Éléments d'interface HUD
        self.hud.draw_health_bar(self.game.screen, self.player.hp, self.player.max_hp)
        self.hud.draw_attack_cooldown(self.game.screen, self.player.shoot_timer, self.player.shoot_cooldown)
        self.hud.draw_spell_cooldowns(self.game.screen,self.player.spell_1,self.player.spell_2)

        total_rooms = self.room_manager.get_room_count(self.room_manager.current_tier)
        self.hud.draw_room_info(
            screen=self.game.screen,
            tier=self.room_manager.current_tier,
            room_id=self.room_manager.current_room_index,
            total_rooms=total_rooms,
            enemy_count=len(self.current_room.enemies),
            is_cleared=self.current_room.is_cleared()
        )

        # 7. Écran de Game Over si le joueur est mort
        if self.player.dead or self.victory:
            dt = self.game.clock.get_time() / 1000.0
            self.hud.draw_game_over(self.game.screen, dt, victory=self.victory)
            self.hud.draw_timer(self.game.screen, self.run_time)
            return
        self.hud.draw_timer(self.game.screen, self.run_time)

        # 8. Overlay de debug FPS / Entités
        fps = self.game.clock.get_fps()
        total_entities = 1 + len(self.current_room.enemies) + len(self.current_room.obstacles) + len(self.all_projectiles)
        self.hud.draw_debug_overlay(self.game.screen, fps, total_entities, DEBUG_MODE)

        if self.debug_upgrade_menu_open:
            upgrade_id = self.debug_upgrade_ids[self.debug_upgrade_index]
            name = self.reward_manager.data[upgrade_id].get("name", upgrade_id)
            self.hud.draw_debug_upgrade_menu(self.game.screen, name)

        # 9. Pause menu
        if self.paused:
            self.game.screen.blit(self.pause_overlay, (0, 0))
            self.pause_menu.draw(self.game.screen)


        # 10. Tab menu
        if self.tab_open:
            self.game.screen.blit(self.pause_overlay, (0, 0))
            self.hud.draw_tab(self.game.screen, player_upgrades=self.player.upgrades)
