import pygame
from core.constants import DEBUG_MODE
from entities.projectiles.enemy_projectile.cursed_saussage import CursedSaussage


def collide_hitbox(a: pygame.sprite.Sprite, b: pygame.sprite.Sprite) -> bool:
    """Vérifie la collision entre deux sprites en se basant sur leurs hitboxes et masques éventuels."""
    hitbox_a = getattr(a, "hitbox", a.rect)
    hitbox_b = getattr(b, "hitbox", b.rect)

    if not hitbox_a.colliderect(hitbox_b):
        return False

    mask_a = getattr(a, "mask", None)
    mask_b = getattr(b, "mask", None)

    if mask_a is not None and mask_b is not None:
        offset = (b.rect.x - a.rect.x, b.rect.y - a.rect.y)
        return mask_a.overlap(mask_b, offset) is not None

    return True


class CollisionSystem:
    """Système dédié à la détection et résolution de toutes les collisions du jeu."""

    @staticmethod
    def handle_player_projectiles_vs_enemies(player_projectiles: pygame.sprite.Group, enemies: pygame.sprite.Group, effects: pygame.sprite.Group):
        """Gère l'impact des projectiles du joueur contre les ennemis."""
        hits = pygame.sprite.groupcollide(
            player_projectiles,
            enemies,
            dokilla=False,
            dokillb=False,
            collided=collide_hitbox
        )

        for projectile, enemies_hit in hits.items():
            is_rotating_object: bool = getattr(projectile, "persistent", False)
            for enemy in enemies_hit:

                if is_rotating_object:
                    if enemy in projectile.hit_timers:
                        continue
                    projectile.hit_timers[enemy] = projectile.hit_cooldown
                else:
                    if enemy in projectile.hit_enemies:
                        continue
                    projectile.hit_enemies.add(enemy)

                enemy.take_damage(projectile.damage)
                projectile.on_hit(enemy, enemies, effects)

                if projectile.remaining_pierces > 0 or is_rotating_object:
                    projectile.remaining_pierces -= 1
                else:
                    projectile.kill()
                    projectile._reset_hit_enemies()
                    break

    @staticmethod
    def handle_enemy_projectiles_vs_player(enemy_projectiles: pygame.sprite.Group, player):
        """Gère l'impact des projectiles ennemis sur le joueur."""
        if player.dead:
            return

        hits = pygame.sprite.spritecollide(
            player,
            enemy_projectiles,
            dokill=False,
            collided=collide_hitbox
        )

        for projectile in hits:
            player.take_damage(getattr(projectile, "damage", 1), DEBUG_MODE)
            if isinstance(projectile, CursedSaussage):
                player.apply_saussage_effect()
            if not getattr(projectile, "permanent", False):
                projectile.kill()

    @staticmethod
    def handle_projectiles_vs_obstacles(projectiles: pygame.sprite.Group, obstacles: pygame.sprite.Group):
        """Détruit les projectiles mobiles qui heurtent un obstacle."""
        hits = pygame.sprite.groupcollide(
            projectiles,
            obstacles,
            dokilla=False,
            dokillb=False,
            collided=lambda projectile, obstacle: (not getattr(projectile, "persistent", False) and collide_hitbox(projectile, obstacle))
        )
        for projectile in hits:
            if not getattr(projectile, "permanent", False):
                projectile.kill()

    @staticmethod
    def handle_player_vs_enemies_contact(player, enemies: pygame.sprite.Group):
        """Gère les dégâts de contact des ennemis au corps-à-corps."""
        if player.dead:
            return

        hits = pygame.sprite.spritecollide(
            player,
            enemies,
            dokill=False,
            collided=collide_hitbox
        )

        for enemy in hits:
            # Si l'ennemi inflige des dégâts de contact (ex: Gorehound)
            contact_damage = getattr(enemy, "contact_damage", 1)
            player.take_damage(contact_damage, DEBUG_MODE)

    @staticmethod
    def check_obstacle_collision(hitbox: pygame.Rect, obstacles: pygame.sprite.Group) -> bool:
        """Vérifie si une hitbox entre en collision avec un des obstacles."""
        for obstacle in obstacles:
            obs_hitbox = getattr(obstacle, "hitbox", obstacle.rect)
            if hitbox.colliderect(obs_hitbox):
                return True
        return False
