from .spell import Spell
from .desintegration import Desintegration
from .surcharge import Surcharge


SPELLS_CLASS = {
    "desintegration": Desintegration,
    "overcharge" : Surcharge
}


def create_spell(spell_id: str) -> Spell:
    spell_class = SPELLS_CLASS[spell_id]
    return spell_class()