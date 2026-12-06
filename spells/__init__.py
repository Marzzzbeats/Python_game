from .spell import Spell
from .desintegration import Desintegration
from .surcharge import Surcharge
from .blood_contract import BloodContract
from .flash import Flash
from .shield_spell import ShieldSpell
from .poison_splash import PoisonSplash
from .shadow_clone import ShadowCloneSpell 


SPELLS_CLASS = {
    "desintegration": Desintegration,
    "overcharge": Surcharge,
    "blood_contract": BloodContract,
    "flash": Flash,
    "shield_spell": ShieldSpell,
    "poison_splash": PoisonSplash,
    "shadow_clone": ShadowCloneSpell
}


def create_spell(spell_id: str) -> Spell:
    spell_class = SPELLS_CLASS[spell_id]
    return spell_class()