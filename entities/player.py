from core.sound_manager import SoundManager
import pygame
from math import floor
from core.asset_manager import AssetManager
from core.constants import (
    COLOR_HITBOX_DEBUG,
    COLOR_WHITE,
    DEBUG_MODE,
    JOYSTICK_DEADZONE,
    PLAYER_BASE_SPEED,
    PLAYER_BASE_FIRE_RATE,
    PLAYER_BASE_HITBOX_SCALE,
    PLAYER_BASE_MAX_HP,
    PLAYER_BASE_PROJECTILE_DAMAGE,
    PLAYER_BASE_PROJECTILE_SPEED,
    PLAYER_BASE_PROJECTILE_SIZE,
    PLAYER_BASE_PROJECTILE_SHIELD,
    PLAYER_BASE_SHARD_AMOUNT,
    PLAYER_HIT_INVULNERABILITY
)
from entities.projectiles.player_projectiles import ATTACK_TYPE_CLASS
from entities.projectiles.player_projectiles.arcanic_crystal import ArcanicCrystal
from systems.collision_system import CollisionSystem
from spells import Spell, create_spell

from random import randint

class Player(pygame.sprite.Sprite):
    """Entité Joueur avec contrôles (AZERTY/QWERTY/Manette), animations et tir."""

    def __init__(self, play_surface: pygame.Surface, play_area: pygame.Rect, global_projectiles: pygame.sprite.Group):
        super().__init__()

        self.play_surface = play_surface
        self.play_area = play_area

        # Groupe interne des projectiles tirés par ce joueur
        self.player_projectiles = pygame.sprite.Group()

        # Initialisation Manette
        self.joystick = None
        if pygame.joystick.get_count() > 0:
            try:
                self.joystick = pygame.joystick.Joystick(0)
                self.joystick.init()
            except pygame.error:
                self.joystick = None

        # Caractéristiques
        self.velocity = pygame.Vector2(0, 0)
        self.base_speed = PLAYER_BASE_SPEED
        self.speed = self.base_speed
        self.base_max_hp = PLAYER_BASE_MAX_HP
        self.max_hp_sacrificed = 0
        self.max_hp = self.base_max_hp
        self.hp = self.max_hp
        self.base_damage = PLAYER_BASE_PROJECTILE_DAMAGE
        self.damage = self.base_damage
        self.damage_backup = None
        self.base_fire_rate = PLAYER_BASE_FIRE_RATE
        self.fire_rate = self.base_fire_rate
        self.base_proj_size = PLAYER_BASE_PROJECTILE_SIZE
        self.proj_size = self.base_proj_size
        self.base_shield = PLAYER_BASE_PROJECTILE_SHIELD
        self.shield = self.base_shield
        self.base_shard_amount = PLAYER_BASE_SHARD_AMOUNT
        self.shard_amount = self.base_shard_amount
        
        self.shoot_cooldown = 1.0 / self.fire_rate
        self.shoot_timer = 0.0
        self.dead = False
        self.can_repsawn = False

        self.shoot_timer_multiplier = 1.0
        self.speed_multiplier = 1.0

        self.spell_1: Spell | None = None
        self.spell_2: Spell | None = None

        self.active_decoy = None

        self.upgrades: dict[str: int] = {}
        self.upgrades_data = {}

        self.attack_type = ATTACK_TYPE_CLASS["Base"]
        self.attack_element = None
        self.shot_pattern = self._get_shot_pattern()

        self.attack_backup = None
        self.projectile_override = None
        self.projectile_override_timer = 0

        # Invulnérabilité temporaire après dégâts
        self.invulnerable_timer = 0.0
        self.life_steal_timer = 0.0
        self.invulnerable_duration = PLAYER_HIT_INVULNERABILITY

        # Sprites et Animation
        self.sprites = AssetManager.get_player_sprites()
        self.state = "idle"
        self.sprite_direction = "right"
        self.frame = 0
        self.previous_state = self.state
        self.previous_direction = self.sprite_direction

        self.animation_timer = 0.0
        self.animation_speed = {
            "idle": 0.15,
            "walk": 0.12,
            "cast": 0.08,
            "death": 0.15,
            "hurt": 0.10,
        }

        self.cast_duration = 0.25
        self.cast_timer = 0.0

        self.look_direction = pygame.Vector2(1, 0)

        self.global_projectiles = global_projectiles

        # Image et Hitbox
        self.image = self.sprites[self.state][self.sprite_direction][self.frame]
        self.rect = self.image.get_rect(center=self.play_surface.get_rect().center)

        self.hitbox = self.rect.copy()
        self.hitbox.scale_by_ip(PLAYER_BASE_HITBOX_SCALE)
        self.sync_hitbox()


        self.spawn_arcanic_crystal(self.global_projectiles)


    def _get_shot_pattern(self) -> list[tuple[float, float, float]]:
        """Renvoie les couples (angle en degrés, décalage latéral, multiplicateur de degats)."""
        level = self.upgrades.get("multi_shot", 0)

        if level == 0:
            return [(0, 0, 1.0)]

        pattern = [(0, -1, 0.65), (0, 1, 0.65)]

        if level >= 2:
            pattern.append((0, 0, 0.30))
        if level >= 3:
            pattern.append((-30, 0, 0.45))
        if level >= 4:
            pattern.append((30, 0, 0.45))

        return pattern

    def _spawn_projectile(self, position: pygame.Vector2, direction: pygame.Vector2, target_group: pygame.sprite.Group, damage_multiplier: float,) -> None:
        """Crée un projectile et l'ajoute aux groupes nécessaires."""

        projectile = self.attack_type(
            area=self.play_area,
            pos=position,
            direction=direction,
            owner="player",
            speed=PLAYER_BASE_PROJECTILE_SPEED,
            damage=100000000 if DEBUG_MODE else round(self.damage * damage_multiplier),
            img_scale=self.proj_size,
            source_player=self
        )

        target_group.add(projectile)
        self.player_projectiles.add(projectile)

    def _get_shot_trajectory(self,angle: float,lateral_offset: float) -> tuple[pygame.Vector2, pygame.Vector2]:
        """Calcule la position de départ et la direction d'un tir."""
        forward = self.look_direction.normalize()
        side = forward.rotate(90)
        spacing = 12
        position = (pygame.Vector2(self.rect.center) + side * lateral_offset * spacing)
        direction = forward.rotate(angle)

        return position, direction

    def sync_hitbox(self):
        """Synchronise précisément la boîte de collision sur les pieds du personnage."""
        self.hitbox.center = (self.rect.centerx, self.rect.centery + 10)

    def get_animation_direction(self) -> str:
        """Adapte les directions diagonales si une animation n'a que les 4 points cardinaux."""
        if self.state in ("death", "hurt"):
            diagonal_map = {
                "up_right": "right",
                "down_right": "down",
                "up_left": "up",
                "down_left": "left",
            }
            return diagonal_map.get(self.sprite_direction, self.sprite_direction)
        return self.sprite_direction

    def animate(self, dt: float):
        """Met à jour les frames d'animation en fonction de l'état."""
        if self.state != self.previous_state or self.sprite_direction != self.previous_direction:
            self.frame = 0
            self.animation_timer = 0.0
            self.previous_state = self.state
            self.previous_direction = self.sprite_direction

        direction = self.get_animation_direction()
        frames = self.sprites.get(self.state, {}).get(direction, [])

        if not frames:
            return

        if len(frames) <= 1:
            self.frame = 0
        else:
            self.animation_timer += dt
            speed = self.animation_speed.get(self.state, 0.12)
            if self.animation_timer >= speed:
                self.animation_timer = 0.0
                if self.state == "death":
                    self.frame = min(self.frame + 1, len(frames) - 1)
                else:
                    self.frame = (self.frame + 1) % len(frames)

        center = self.rect.center
        self.image = frames[self.frame]
        self.rect = self.image.get_rect(center=center)
        self.sync_hitbox()

    def can_move_to(self, dx: float, dy: float, obstacles: pygame.sprite.Group) -> bool:
        """Vérifie que la future position reste dans l'aire de jeu et sans collision obstacle."""
        future_hitbox = self.hitbox.move(dx, dy)
        if not self.play_area.contains(future_hitbox):
            return False
        return not CollisionSystem.check_obstacle_collision(future_hitbox, obstacles)

    
    def get_target_position(self):
        if self.active_decoy is not None and self.active_decoy.alive():
            return self.active_decoy.rect.center
        return self.rect.center

    def move(self, dx: float, dy: float, obstacles: pygame.sprite.Group):
        """Déplace le joueur avec glissement indépendant sur les axes X et Y contre les obstacles."""
        self.sync_hitbox()
        if self.can_move_to(dx, dy, obstacles):
            self.rect.move_ip(dx, dy)
        elif self.can_move_to(dx, 0, obstacles):
            self.rect.move_ip(dx, 0)
        elif self.can_move_to(0, dy, obstacles):
            self.rect.move_ip(0, dy)

        self.sync_hitbox()

    def take_damage(self, amount: int, debug: bool):
        """Inflige des dégâts avec délai d'invulnérabilité."""
        shield_active = any(type(spell).__name__ == "ShieldSpell" and spell.remaining_duration > 0 for spell in (self.spell_1, self.spell_2))
        if debug or self.invulnerable_timer > 0 or shield_active or amount <= 0:
            return

        self.hp -= max(1, floor(amount * (1 - self.shield)))
        self.invulnerable_timer = self.invulnerable_duration
        SoundManager.play("player_hit")


        if self.hp <= 0:
            if self.can_repsawn == True:
                self.hp = self.max_hp
                self.state = "respawning"
                self.can_repsawn = False
                self.dead = False
                self.invulnerable_timer = 3.0
                SoundManager.play("player_death")
            else:
                self.hp = 0
                self.dead = True
                self.state = "death"
                SoundManager.play("player_death")

    def life_steal(self, amount: float) -> None:
        """Restaure une proportion des PV maximum."""
        if self.dead or self.hp >= self.max_hp or self.life_steal_timer > 0:
            return

        self.hp = min(self.max_hp, self.hp + 1)
        self.life_steal_timer = 0.5

    def sacrifice_max_hp(self, amount: int) -> None:
        self.max_hp_sacrificed += amount
        self._recalculate_stats()

    def shoot(self, target_group: pygame.sprite.Group):
        """Crée un projectile dirigé selon l'orientation du joueur."""
        if self.dead:
            return

        self.state = "cast"
        self.cast_timer = self.cast_duration

        for angle, lateral_offset, damage_multiplier in self.shot_pattern:
            position, direction = self._get_shot_trajectory(angle, lateral_offset)
            self._spawn_projectile(position, direction, target_group, damage_multiplier)
            SoundManager.play("shoot")


    def get_movement_vector(self, keys) -> pygame.Vector2:
        """Gère les entrées clavier (AZERTY ZQSD + QWERTY WASD + Flèches) et manette."""
        direction = pygame.Vector2(0, 0)

        # Clavier : ZQSD ou WASD ou Flèches
        if keys[pygame.K_q] or keys[pygame.K_a] or keys[pygame.K_LEFT]:
            direction.x -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            direction.x += 1
        if keys[pygame.K_z] or keys[pygame.K_w] or keys[pygame.K_UP]:
            direction.y -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            direction.y += 1

        # Joystick Manette
        if self.joystick is not None:
            try:
                jx = self.joystick.get_axis(0)
                jy = self.joystick.get_axis(1)
                if abs(jx) > JOYSTICK_DEADZONE:
                    direction.x += jx
                if abs(jy) > JOYSTICK_DEADZONE:
                    direction.y += jy
            except pygame.error:
                pass

        if direction.length_squared() > 0:
            direction = direction.normalize()

        return direction

    def update_look_direction(self, move_dir: pygame.Vector2):
        """Met à jour le vecteur d'orientation et la direction du sprite."""
        self.look_direction = move_dir

        deadzone = JOYSTICK_DEADZONE
        if move_dir.x > deadzone and move_dir.y < -deadzone:
            self.sprite_direction = "up_right"
        elif move_dir.x < -deadzone and move_dir.y < -deadzone:
            self.sprite_direction = "up_left"
        elif move_dir.x > deadzone and move_dir.y > deadzone:
            self.sprite_direction = "down_right"
        elif move_dir.x < -deadzone and move_dir.y > deadzone:
            self.sprite_direction = "down_left"
        elif abs(move_dir.x) > abs(move_dir.y):
            self.sprite_direction = "right" if move_dir.x > 0 else "left"
        else:
            self.sprite_direction = "down" if move_dir.y > 0 else "up"


    def _change_attack_type(self, upgrade_id: str) -> None:
        for old_id in list(self.upgrades):
            if self.upgrades_data[old_id]["family"] == "attack_type":
                del self.upgrades[old_id]

        self.upgrades[upgrade_id] = 1

        data = self.upgrades_data[upgrade_id]
        self.attack_type = ATTACK_TYPE_CLASS[data["attack_type"]]
        self.attack_element = data.get("element")


    def _recalculate_stats(self) -> None:
        """Recalcule les stats depuis les valeurs de base."""
        self.speed = self.base_speed
        self.max_hp = self.base_max_hp - self.max_hp_sacrificed
        self.damage = self.base_damage
        self.fire_rate = self.base_fire_rate
        self.proj_size = self.base_proj_size
        self.shield = self.base_shield
        self.shard_amount = self.base_shard_amount

        for upgrade_id, count in self.upgrades.items():
            data = self.upgrades_data[upgrade_id]
            
            if data["type"] != "stat":
                continue
            
            stat = data["stat"]
            bonus = data["bonus"] * count

            current_value = getattr(self, stat)
            setattr(self, stat, current_value + bonus)

        self.shoot_cooldown = 1.0 / self.fire_rate
        self.hp = min(self.hp, self.max_hp)


    def _handle_consumable(self, upgrade_id: str) -> None:
        """Applique l'effet d'un consommable."""
        match upgrade_id:
            case "heal":
                bonus = self.upgrades_data[upgrade_id]["bonus"]
                self.hp = round(min(self.max_hp, self.hp + self.max_hp * bonus))
            case "second_life":
                self.can_repsawn = True

    def _bind_spell(self, upgrade_id: str) -> None:
            spell = create_spell(upgrade_id)
            spell.upgrade_id = upgrade_id
            if self.spell_1 is None:
                self.spell_1 = spell
            elif self.spell_2 is None:
                self.spell_2 = spell
            else:
                slot = randint(0, 1)
                if slot == 0:
                    old_spell = self.spell_1
                    self.spell_1 = spell
                else:
                    old_spell = self.spell_2
                    self.spell_2 = spell

                old_spell.unequip()
                del self.upgrades[old_spell.upgrade_id]

    def _get_equipped_elements(self) -> set[str]:
            elements = set()
            if self.attack_element is not None:
                elements.add(self.attack_element)
            for spell in (self.spell_1, self.spell_2):
                if spell is None:
                    continue
                element = self.upgrades_data[spell.upgrade_id].get("element")
                if element is not None:
                    elements.add(element)
            return elements

    def add_upgrade(self, upgrade_id: str, upgrade_data: dict) -> None:
        if upgrade_data["type"] == "spell" and upgrade_id in self.upgrades:
            return
        
        self.upgrades_data[upgrade_id] = upgrade_data.copy()
        self.upgrades[upgrade_id] = self.upgrades.get(upgrade_id, 0) + 1
        upgrade_type = self.upgrades_data[upgrade_id]["type"]

        match upgrade_type:
            case "stat":
                self._recalculate_stats()
                if upgrade_data["stat"] == "max_hp":
                    self.hp = min(self.max_hp, self.hp + upgrade_data["bonus"])
            case "consumable":
                self._handle_consumable(upgrade_id)
            case "attack":
                self._change_attack_type(upgrade_id)
            case "spell":
                self._bind_spell(upgrade_id)
            case "pattern":
                self.shot_pattern = self._get_shot_pattern()

        SoundManager.play("upgrade")

    def handle_inputs(self, dt: float, obstacles: pygame.sprite.Group, global_projectiles: pygame.sprite.Group):
        """Gère les entrées utilisateur pour le déplacement et l'attaque."""
        keys = pygame.key.get_pressed()

        # Touches d'attaque : L, Espace ou bouton manette
        shoot_pressed = keys[pygame.K_l] or keys[pygame.K_SPACE]
        if self.joystick is not None:
            try:
                shoot_pressed = shoot_pressed or self.joystick.get_button(0)
            except pygame.error:
                pass

        move_dir = self.get_movement_vector(keys)

        # Ralentissement lors du tir continu
        move_speed = self.speed * 0.8 if shoot_pressed else self.speed
        move_speed = move_speed * self.speed_multiplier
        move_speed = 800 if DEBUG_MODE else move_speed

        target_velocity = move_dir * move_speed
        factor = min(1.0, 30 * dt)
        self.velocity += (target_velocity - self.velocity) * factor

        dx = self.velocity.x * dt
        dy = self.velocity.y * dt
        self.move(dx, dy, obstacles)

        if move_dir.length_squared() > 0:
            if not shoot_pressed:
                self.update_look_direction(move_dir)

            if self.cast_timer <= 0:
                self.state = "walk"
        else:
            if self.cast_timer <= 0:
                self.state = "idle"

        # Gestion du tir
        if shoot_pressed and self.shoot_timer <= 0:
            self.shoot(global_projectiles)
            self.shoot_timer = self.shoot_cooldown

    def spawn_arcanic_crystal(self, target_group: pygame.sprite.Group) -> None:
        for i in range(self.shard_amount):
            shard = ArcanicCrystal(
                area=self.play_area,
                pos=self.hitbox.center,
                direction=self.look_direction,
                angle=360/self.shard_amount * i,
                owner="player",
                speed=PLAYER_BASE_PROJECTILE_SPEED,
                damage=100000000 if DEBUG_MODE else self.damage//2,
                img_scale=self.proj_size,
                source_player=self
            )


            target_group.add(shard)
            self.player_projectiles.add(shard)


    def apply_saussage_effect(self, duration=3.0):
        if self.projectile_override is None:
            self.attack_backup = self.attack_type
            self.damage_backup = self.damage

        self.projectile_override = "Saussage"
        self.projectile_override_timer = duration

        self.attack_type = ATTACK_TYPE_CLASS["Saussage"]
        self.damage = 0

    def update(self, dt: float, obstacles: pygame.sprite.Group):
        """Mise à jour principale du joueur."""
        for spell in (self.spell_1, self.spell_2):
            if spell is not None:
                spell.update(dt)
        
        if self.shoot_timer > 0:
            self.shoot_timer -= dt * self.shoot_timer_multiplier

        if self.invulnerable_timer > 0:
            self.invulnerable_timer -= dt

        if self.life_steal_timer > 0.0:
            self.life_steal_timer -= dt

        if self.cast_timer > 0:
            self.cast_timer -= dt

        if self.projectile_override is not None:
            self.projectile_override_timer -=dt

            if self.projectile_override_timer <=0:
                self.projectile_override = None
                self.projectile_override_timer = 0
                self.attack_type = self.attack_backup
                self.damage = self.damage_backup

        if not self.dead:
            self.handle_inputs(dt, obstacles, self.global_projectiles)

        self.animate(dt)

    def draw(self, surface: pygame.Surface | None = None, debug: bool = False):
        """Affiche le joueur, le réticule de visée et les éléments de débug si activés."""
        target = surface if surface is not None else self.play_surface

        # Clignotement en cas d'invulnérabilité
        if self.invulnerable_timer > 0 and int(self.invulnerable_timer * 20) % 2 == 0:
            return

        # Réticule de visée directionnelle
        aim_dist = 85
        aim_pos = self.rect.center + self.look_direction * aim_dist
        pygame.draw.circle(target, COLOR_WHITE, (round(aim_pos.x), round(aim_pos.y)), 6, 2)


        image = self.image
        if self.active_decoy is not None and self.active_decoy.alive():
            image = self.image.copy()
            image.set_alpha(110)
        target.blit(image, self.rect)

        if debug:
            pygame.draw.rect(target, COLOR_HITBOX_DEBUG, self.hitbox, 2)