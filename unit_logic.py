import operator

import database
from register import register, object_from_dict
from enum import Enum
@register
class TurnCondition:
    OPS = {
        "<=": operator.le,
        ">=": operator.ge,
        "==": operator.eq,
        "<": operator.lt,
        ">": operator.gt,
        "!=": operator.ne
    }

    def __init__(self, op_symbol, value):
        self.op_symbol = op_symbol  # store the symbol (serializable)
        self.value = value
        #test comment

    def __call__(self, character):
        op = self.OPS[self.op_symbol]  # resolve operator at runtime
        return op(character.turn, self.value)

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "op": self.op_symbol,
            "value": self.value
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            op_symbol=data.get("op"),
            value=data.get("value")
        )

@register
class TurnsInBattleCondition:
    OPS = {
        "<=": operator.le,
        ">=": operator.ge,
        "==": operator.eq,
        "<": operator.lt,
        ">": operator.gt,
        "!=": operator.ne
    }

    def __init__(self, op_symbol, value):
        self.op_symbol = op_symbol  # store the symbol (serializable)
        self.value = value

    def __call__(self, character):
        op = self.OPS[self.op_symbol]  # resolve operator at runtime
        return op(character.stats["turns_in_battle"], self.value)

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "op": self.op_symbol,
            "value": self.value
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            op_symbol=data.get("op"),
            value=data.get("value")
        )

@register
class TurnsFromEntry:
    OPS = {
        "<=": operator.le,
        ">=": operator.ge,
        "==": operator.eq,
        "<": operator.lt,
        ">": operator.gt,
        "!=": operator.ne
    }

    def __init__(self, op_symbol, value):
        self.op_symbol = op_symbol  # store the symbol (serializable)
        self.value = value

    def __call__(self, character):
        op = self.OPS[self.op_symbol]  # resolve operator at runtime
        return op(character.turn - character.activation_turn, self.value)

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "op": self.op_symbol,
            "value": self.value
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            op_symbol=data.get("op"),
            value=data.get("value")
        )






@register
class SlotCondition:
    def __init__(self, allowed_slots):
        self.allowed_slots = allowed_slots
        
    def __call__(self, character):
        return character.info["slot"] in self.allowed_slots

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "allowed_slots": list(self.allowed_slots)  # ensure JSON-compatibility
        }

    @classmethod
    def from_dict(cls, data):
        allowed_slots = tuple(data.get("allowed_slots", []))
        return cls(allowed_slots=allowed_slots)


@register
class HPCondition:
    OPS = {
        "<=": operator.le,
        ">=": operator.ge,
        "==": operator.eq,
        "<": operator.lt,
        ">": operator.gt,
        "!=": operator.ne
    }

    def __init__(self, op_symbol, value):
        self.op_symbol = op_symbol  # store the symbol (serializable)
        self.value = value

    def __call__(self, team):
        pass
        #op = self.OPS[self.op_symbol]  # resolve operator at runtime
        #return op(team.HP, self.value)

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "op": self.op_symbol,
            "value": self.value
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            op_symbol=data.get("op"),
            value=data.get("value")
        )

@register
class EvasionsCondition:
    OPS = {
        "<=": operator.le,
        ">=": operator.ge,
        "==": operator.eq,
        "<": operator.lt,
        ">": operator.gt,
        "!=": operator.ne
    }

    def __init__(self, op_symbol, value):
        self.op_symbol = op_symbol  # store the symbol (serializable)
        self.value = value

    def __call__(self, character):
        op = self.OPS[self.op_symbol]  # resolve operator at runtime
        return op(character.stats["attacks_evaded"], self.value)

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "op": self.op_symbol,
            "value": self.value
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            op_symbol=data.get("op"),
            value=data.get("value")
        )

@register
class AttacksPerformedCondition:
    OPS = {
        "<=": operator.le,
        ">=": operator.ge,
        "==": operator.eq,
        "<": operator.lt,
        ">": operator.gt,
        "!=": operator.ne
    }

    def __init__(self, op_symbol, value):
        self.op_symbol = op_symbol  # store the symbol (serializable)
        self.value = value

    def __call__(self, character):
        op = self.OPS[self.op_symbol]  # resolve operator at runtime
        return op(character.stats["attacks_performed"], self.value)

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "op": self.op_symbol,
            "value": self.value
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            op_symbol=data.get("op"),
            value=data.get("value")
        )


@register
class AttacksReceivedCondition:
    OPS = {
        "<=": operator.le,
        ">=": operator.ge,
        "==": operator.eq,
        "<": operator.lt,
        ">": operator.gt,
        "!=": operator.ne
    }

    def __init__(self, op_symbol, value):
        self.op_symbol = op_symbol  # store the symbol (serializable)
        self.value = value

    def __call__(self, character):
        op = self.OPS[self.op_symbol]  # resolve operator at runtime
        return op(character.stats["attacks_received"], self.value)

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "op": self.op_symbol,
            "value": self.value
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            op_symbol=data.get("op"),
            value=data.get("value")
        )


@register
class AttacksPerformedInTurnCondition:
    OPS = {
        "<=": operator.le,
        ">=": operator.ge,
        "==": operator.eq,
        "<": operator.lt,
        ">": operator.gt,
        "!=": operator.ne
    }

    def __init__(self, op_symbol, value):
        self.op_symbol = op_symbol  # store the symbol (serializable)
        self.value = value

    def __call__(self, character):
        op = self.OPS[self.op_symbol]  # resolve operator at runtime
        return op(character.sot_stats["attacks_performed"], self.value)

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "op": self.op_symbol,
            "value": self.value
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            op_symbol=data.get("op"),
            value=data.get("value")
        )

@register
class BeforeAttacking(AttacksPerformedInTurnCondition):
    def __init__(self):
        super().__init__("==", 0)

    @classmethod
    def from_dict(cls,data = None):
        return cls()


    def to_dict(self):
        return{
            "type": self.__class__.__name__,
        }

@register
class AfterAttacking(AttacksPerformedInTurnCondition):
    def __init__(self):
        super().__init__("==", 1)

    @classmethod
    def from_dict(cls, data = None):
        return cls()

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
        }

@register
class CategoryCondition:
    def __init__(self, *categories):
        if not categories:
            raise ValueError("At least one category is required")

        self.categories = set()

        for item in categories:
            if database.get_category_id(item) is None:
                raise ValueError(f"Invalid category: {item}")
            self.categories.add(item)

    def __call__(self, character):
        for item in character.get_categories():
            if item in self.categories:
                return True
        return False

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "categories": [database.get_category_id(category) for category in self.categories],
        }

    @classmethod
    def from_dict(cls,data):
        categories = [database.get_category(c)["name"] for c in data.get("categories", [])]
        return cls(*categories)


@register
class TypeCondition:
    def __init__(self, *types):
        for type in types:
            if type.upper() not in ["PHY","STR","AGL","TEQ","INT"]:
                raise Exception(f"Invalid type: {type}")
        self.types = set(types)


    def __call__(self, character):
        if character.typing in self.types:
            return True
        return False

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "types": [t for t in self.types],
        }

    @classmethod
    def from_dict(cls, data):
        types = [t for t in data.get("types", [])]
        return cls(*types)

@register
class ClassCondition:
    def __init__(self, alignment):
        self.alignment = alignment


    def __call__(self, character):
        if character.alignment == self.alignment:
            return True
        return False

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "alignment": self.alignment,
        }

    @classmethod
    def from_dict(cls, data):
        alignment = data.get("alignment")
        return cls(alignment)


@register
class DomainCondition:
    def __init__(self, domain_name):
        domain_name = domain_name.title()
        database.get_domain_id(domain_name)
        self.domain_name = domain_name


    def __call__(self, character):
        if character.game.domain is not None:
            if character.game.domain.get_name() == self.domain_name:
                return True
        return False

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "name": self.domain_name,
        }

    @classmethod
    def from_dict(cls, data):
        domain_name = data.get("name")
        return cls(domain_name)

@register
class AllCondition:
    def __init__(self, *conditions):
        self.conditions = tuple(conditions)

    def __call__(self, character):
        return all(condition(character) for condition in self.conditions)

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "conditions": [cond.to_dict() for cond in self.conditions],
        }

    @classmethod
    def from_dict(cls, data):
        conditions = [
            object_from_dict(cd)
            for cd in data.get("conditions", [])
        ]
        return cls(*conditions)


@register
class OneCondition:
    def __init__(self, *conditions):
        self.conditions = tuple(conditions)

    def __call__(self, character):
        return any(condition(character) for condition in self.conditions)

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "conditions": [cond.to_dict() for cond in self.conditions],
        }

    @classmethod
    def from_dict(cls, data):
        conditions = [
            object_from_dict(cd)
            for cd in data.get("conditions", [])
        ]
        return cls(*conditions)

class EventType(Enum):
    ATTACKS_PERFORMED = "attacks_performed"
    SUPER_ATTACKS_PERFORMED = "super_attacks_performed"
    CHARGE_COUNT = "charge_count"
    TURNS_IN_BATTLE = "turns_in_battle"
    GUARD_ACTIVATION = "guard_activations"
    DODGE = "attacks_evaded"
    RECEIVE_DAMAGE = "attacks_received"
    NORMAL_ATTACK_WHEN = "normal_attack_when"
    NORMAL_ATTACK_AFTER = "normal_attack_after"
    SUPER_ATTACK_WHEN = "super_attack_when"
    SUPER_ATTACK_AFTER = "super_attack_after"
    RECEIVE_DAMAGE_WHEN = "receiving_attack_when"
    RECEIVE_DAMAGE_AFTER = "receiving_attack_after"
    KI_BLAST_WHEN = "ki_blast_when"
    UNARMED_WHEN = "unarmed_when"
    WEAPON_WHEN = "weapon_when"
    OTHER_WHEN = "other_when"
    KI_BLAST_AFTER = "ki_blast_after"
    UNARMED_AFTER  = "unarmed_after"
    WEAPON_AFTER  = "weapon_after"
    OTHER_AFTER  = "other_after"
    ATTACKING_WHEN = "when_attacking"
    ATTACKING_AFTER = "after_attacking"
    PERFORM_SUPER_WHEN = "when_super_attacking"
    PERFORM_SUPER_AFTER= "after_super_attacking"
    WHEN_TARGETED = "targeted"

class Actions(Enum):
    ACTIVE_SKILL = "active_skill"
    MOVE_SLOT1 = 1
    MOVE_SLOT2 = 2
    MOVE_SLOT3 = 3
    DONE = "done"

    
class Alert(Enum):
    TRANSFORMATION = "transformation"
    DOMAIN = "domain"
    
    
    
    