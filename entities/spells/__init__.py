from .spell import Spell
from .desintegration import Purification
from .surcharge import Surcharge


SPELLS_CLASS = {
    "purification": Purification,
    "overcharge" : Surcharge
}


def create_spell(spell_id: str) -> Spell:
    spell_class = SPELLS_CLASS[spell_id]
    return spell_class()