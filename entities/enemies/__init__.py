from .enemy import Enemy
from .cinder_imp import CinderImp
from .gorehound import Gorehound
from .bloodwing import Bloodwing
from .spikeborn import Spikeborn
from .blight_brewer import BlightBrewer
from .boss import FinalBoss
from core.enemy_loader import ENEMY_STATS
from core.constants import (
    ENEMY_HP_PER_TIER,
    ENEMY_DAMAGE_PER_TIER,
    ENEMY_CONTACT_DAMAGE_PER_TIER
)

# Registre des classes d'ennemis instanciables depuis rooms.json
ENEMIES_CLASS = {
    "CinderImp": CinderImp,
    "Gorehound": Gorehound,
    "Bloodwing": Bloodwing,
    "Spikeborn": Spikeborn,
    "BlightBrewer": BlightBrewer,
    "finalBoss": FinalBoss
}


def create_enemy(enemy_type: str, pos: tuple[float, float], **kwargs) -> Enemy | None:
    """Fabrique une instance d'ennemi à partir de son nom de classe."""
    cls = ENEMIES_CLASS.get(enemy_type)
    if cls is not None:
        return cls(pos=pos, **kwargs)
    return None


def create_enemy(enemy_type: str, pos: tuple[float, float], tier: int = 0, **kwargs) -> Enemy | None:
    """Fabrique une instance d'ennemi à partir de son nom de classe."""
    cls = ENEMIES_CLASS.get(enemy_type)
    if cls is None:
        return None
    enemy = cls(pos=pos)

    if tier > 0 and cls is not FinalBoss:
        enemy.max_hp = round(enemy.max_hp * (1 + ENEMY_HP_PER_TIER * tier))
        enemy.hp = enemy.max_hp
        enemy.damage = round(enemy.damage * (1 + ENEMY_DAMAGE_PER_TIER * tier))
        enemy.contact_damage = round(enemy.contact_damage * (1 + ENEMY_CONTACT_DAMAGE_PER_TIER * tier))
    return enemy