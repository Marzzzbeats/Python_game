from core.sound_manager import SoundManager
import pygame


class Projectile(pygame.sprite.Sprite):
    """Classe de base complète et extensible pour tous les projectiles (joueur et ennemis)."""

    def __init__(
        self,
        play_area: pygame.Rect,
        pos: tuple[float, float] | pygame.Vector2,
        direction: tuple[float, float] | pygame.Vector2,
        speed: float,
        damage: int,
        image: pygame.Surface,
        owner: str,
        lifetime: float = 5.0,
        remaining_pierces: int = 0,
        hitbox_scale: float = 1.0,
        source_player: pygame.sprite.Sprite | None = None
    ):
        super().__init__()

        self.area = play_area
        self.pos = pygame.Vector2(pos)

        dir_vec = pygame.Vector2(direction)
        if dir_vec.length_squared() > 0:
            self.direction = dir_vec.normalize()
        else:
            self.direction = pygame.Vector2(1, 0)

        self.speed = speed
        self.damage = damage
        self.lifetime = lifetime
        self.elapsed_time = 0.0
        self.remaining_pierces = remaining_pierces
        self.hit_enemies = set()

        self.image = image
        self.rect = self.image.get_rect(center=(round(self.pos.x), round(self.pos.y)))
        self.hitbox = self.rect.copy()

        self.scale_hitbox(hitbox_scale)
        self.mask = pygame.mask.from_surface(self.image)

        self.owner = owner
        self.source_player = source_player

    def scale_hitbox(self, scale_ratio: float = 1.0):
        """Redimensionne la hitbox relative à l'image."""
        if scale_ratio != 1.0:
            self.hitbox.scale_by_ip(scale_ratio)
            self.hitbox.center = self.rect.center

    def on_hit(self, enemy, enemies: pygame.sprite.Group, effects: pygame.sprite.Group) -> None:
        """Applique les effets du projectile à l'impact."""
        SoundManager.play("hit")
        pass

    def _reset_hit_enemies(self):
        """Reset les enemies touchés"""
        self.hit_enemies = set()

    def move(self, dt: float):
        """Met à jour la position et synchronise rect et hitbox."""
        self.pos += self.direction * self.speed * dt
        self.rect.center = (round(self.pos.x), round(self.pos.y))
        self.hitbox.center = self.rect.center

    def update(self, dt: float):
        """Mise à jour à chaque frame."""
        self.elapsed_time += dt
        if self.elapsed_time >= self.lifetime:
            self.kill()
            self._reset_hit_enemies()
            return

        self.move(dt)

        # Si le projectile quitte la zone de jeu
        if not self.area.contains(self.rect):
            self.kill()
            self._reset_hit_enemies()
