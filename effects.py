import numpy as np
import random
import math
import database
from register import register, object_from_dict
from unit_logic import TurnCondition, EventType, Alert


def lazy(x):
    return (x + 100) / 100






@register
class LeaderSkill:
    def __init__(self, constraint, hp=None, attack=None, defense=None):
        constraint = constraint.lower().title()
        self.constraint_type = None
        self.hp = hp
        self.attack = attack
        self.defense = defense

        types = {"Phy": "PHY",
                 "Agl": "AGL",
                 "Teq": "TEQ",
                 "Int": "INT",
                 "Str": "STR"}

        alignment = {"Super": "Super",
                     "Extreme": "Extreme"}

        matches = []

        checks = [
            (database.get_category_id, "category"),
            (database.get_link_skill, "link"),
            (lambda c: types[c], "type"),
            (lambda c: alignment[c], "alignment"),
        ]

        for func, ctype in checks:
            try:
                func(constraint)
                matches.append(ctype)
            except KeyError:
                pass

        for a in alignment:
            for t in types:
                if constraint == a + " " + t:
                    matches.append("Alignment Type")

        if not matches:
            raise ValueError(f"Invalid constraint: {constraint}")

        self.constraint = constraint
        self.constraint_type = " ".join(matches)

    def activate(self):
        pass

    def to_dict(self):
        return {
            "type": "LeaderSkill",
            "constraint": self.constraint,
            "hp": self.hp,
            "attack": self.attack,
            "defense":self.defense
        }

    @classmethod
    def from_dict(cls, data):
        pass




@register
class RaiseAtk:
    def __init__(self, atk, increment=0, maximum=999):
        self.atk = atk
        self.maximum = maximum
        self.increment = increment
        self.priority = 10
        self.force_run_flag = False

    def run(self, character):
        if self not in character.records or self.force_run_flag:
            atk = self.atk
            maximum = self.maximum

            if atk > maximum:
                character.start_passive[0] += maximum
            else:
                character.start_passive[0] += atk

            if self.increment > 0:
                self.atk += self.increment
            character.add_to_records(self)

    def to_dict(self):
        return {
            "type": "RaiseAtk",
            "atk": self.atk,
            "increment": self.increment,
            "maximum": self.maximum
        }

    def force_run(self):
        self.force_run_flag = True



    @classmethod
    def from_dict(cls, data):
        return cls(atk=data["atk"],
                   increment=data["increment"],
                   maximum=data["maximum"])




@register
class RaiseAtkDomain:
    def __init__(self, atk, increment=0, maximum=999):
        self.atk = atk
        self.maximum = maximum
        self.increment = increment
        self.priority = 10
        self.force_run_flag = False

    def run(self, character):
        if self not in character.records or self.force_run_flag:
            atk = self.atk
            maximum = self.maximum

            if atk > maximum:
                character.domain_boost[0] += maximum
            else:
                character.domain_boost[0] += atk

            if self.increment > 0:
                self.atk += self.increment
            character.add_to_records(self)

    def to_dict(self):
        return {
            "type": "RaiseAtkDomain",
            "atk": self.atk,
            "increment": self.increment,
            "maximum": self.maximum
        }

    def force_run(self):
        self.force_run_flag = True



    @classmethod
    def from_dict(cls, data):
        return cls(atk=data["atk"],
                   increment=data["increment"],
                   maximum=data["maximum"])




@register
class RaiseAtkSupport:
    def __init__(self, atk, increment=0, maximum=999):
        self.atk = atk
        self.maximum = maximum
        self.increment = increment
        self.priority = 10
        self.force_run_flag = False

    def run(self, character):
        if self not in character.records or self.force_run_flag:
            atk = self.atk
            maximum = self.maximum

            if atk > maximum:
                character.support[0] += maximum
            else:
                character.support[0] += atk

            if self.increment > 0:
                self.atk += self.increment
            character.add_to_records(self)

    def to_dict(self):
        return {
            "type": "RaiseAtkSupport",
            "atk": self.atk,
            "increment": self.increment,
            "maximum": self.maximum
        }

    def force_run(self):
        self.force_run_flag = True



    @classmethod
    def from_dict(cls, data):
        return cls(atk=data["atk"],
                   increment=data["increment"],
                   maximum=data["maximum"])







@register
class RaiseAtkLinks:

    def __init__(self, atk):
        self.atk = atk
        self.priority = 10

    def run(self, character):
        atk = self.atk
        character.links[0] += atk

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "atk": self.atk,
        }

    @classmethod
    def from_dict(cls,data):
        return cls(atk=data["atk"])

@register
class RaiseDefLinks:
    def __init__(self, defense):
        self.defense = defense
        self.priority = 10

    def run(self, character):
        defense = self.defense
        character.links[1] += defense

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "defense": self.defense,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(defense=data["defense"])

@register
class RaiseDefSupport:
    def __init__(self, defense):
        self.defense = defense

    def run(self, character):
        defense = self.defense
        character.support[1] += defense

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "defense": self.defense,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(defense=data["defense"])


@register
class RaiseDefDomain:
    def __init__(self, defense):
        self.defense = defense

    def run(self, character):
        defense = self.defense
        character.domain_boost[1] += defense

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "defense": self.defense,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(defense=data["defense"])

@register
class RaiseDef:
    def __init__(self, defense, increment=0, maximum=999):
        self.defense = defense
        self.maximum = maximum
        self.increment = increment
        self.priority = 10
        self.force_run_flag = False

    def run(self, character):
        if self not in character.records or self.force_run_flag:
            character.add_to_records(self)
            defense = self.defense
            maximum = self.maximum

            if (defense > maximum):
                character.start_passive[1] += maximum
            else:
                character.start_passive[1] += defense

            if (self.increment > 0):
                self.defense += self.increment


    def to_dict(self):
        return {
            "type": "RaiseDef",
            "defense": self.defense,
            "increment": self.increment,
            "maximum": self.maximum
        }

    def force_run(self):
        self.force_run_flag = True

    @classmethod
    def from_dict(cls, data):
        return cls(
            defense=data["defense"],  # matches "atk" in to_dict
            increment=data.get("increment", 0),
            maximum=data.get("maximum", 999)
        )




@register
class LowerEnemyDef:
    def __init__(self, defense, increment=0, maximum=999):
        self.defense = defense
        self.maximum = maximum
        self.increment = increment

    def run(self, character):
        pass

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "defense": self.defense,
            "increment": self.increment,
            "maximum": self.maximum
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            defense=data["defense"],  # matches "atk" in to_dict
            increment=data.get("increment", 0),
            maximum=data.get("maximum", 999)
        )


@register
class RaiseAtkPost:
    def __init__(self, atk, increment=0, maximum=999):
        self.atk = atk
        self.maximum = maximum
        self.increment = increment
        self.priority = 20
        self.force_run_flag = False

    def run(self, character):
        if self not in character.records or self.force_run_flag:
            character.add_to_records(self)

            atk = self.atk
            maximum = self.maximum

            if (atk > maximum):
                character.end_passive[0] += maximum
            else:
                character.end_passive[0] += atk

            if (self.increment > 0):
                self.atk += self.increment

    def to_dict(self):
        return {
            "type": "RaiseAtkPost",
            "atk": self.atk,
            "increment": self.increment,
            "maximum": self.maximum
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            atk=data["atk"],  # matches "atk" in to_dict
            increment=data.get("increment", 0),  # default if key missing
            maximum=data.get("maximum", 999)  # default if key missing
        )

    def force_run(self):
        self.force_run_flag = True


@register
class RaiseDefPost:
    def __init__(self, defense, increment=0, maximum=999):
        self.defense = defense
        self.maximum = maximum
        self.increment = increment
        self.priority = 20
        self.force_run_flag = False

    def run(self, character):
        if self not in character.records or self.force_run_flag:
            character.add_to_records(self)
            defense = self.defense
            maximum = self.maximum

            if (defense > maximum):
                character.end_passive[1] += maximum
            else:
                character.end_passive[1] += defense

            if (self.increment > 0):
                self.defense += self.increment

    def to_dict(self):
        return {
            "type": "RaiseDefPost",
            "defense": self.defense,
            "increment": self.increment,
            "maximum": self.maximum
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            defense=data["defense"],  # matches "atk" in to_dict
            increment=data.get("increment", 0),  # default if missing
            maximum=data.get("maximum", 999)  # default if missing
        )

    def force_run(self):
        self.force_run_flag = True


class RaiseAtkPer:
    def __init__(self, atk, increment=0, maximum=999):
        self.atk = atk
        self.maximum = maximum
        self.increment = increment

    def run(self, character, variable):
        atk = self.atk
        maximum = self.maximum
        value = self.increment * variable

        if (value > maximum):
            character.start_passive[0] += maximum
        else:
            character.start_passive[0] += value


def increase_temp(character, increment, type):
    if type == "atk":
        character.temp_tracker[0] += increment
    elif type == "defense":
        character.temp_tracker[1] += increment


def increase_stacks(character, increment, type, stacks, turns):
    if type == "atk":
        stacks[character.turn - 1] += increment

        if character.turn - 1 - turns >= 0:
            stacks[character.turn - 1 - turns] = 0

        character.stack_tracker[0] = sum(stacks)
    elif type == "defense":
        stacks[character.turn - 1] += increment

        if character.turn - 1 - turns >= 0:
            stacks[character.turn - 1 - turns] = 0

        character.stack_tracker[1] = sum(stacks)


@register
class SuperAttack:
    def __init__(self, multiplier, increment=(0, 0), stacking=(False, False), turns=(99, 99),type = None):

        types = {"Unarmed":"Unarmed",
                 "Ki_blast":"Ki_Blast",
                 "Weapon":"Weapon",
                 "Other":"Other",
                 None:None}

        if type is not None:
            normalized_type = type.capitalize()
        else:
            normalized_type = None

        self.increment, self.increment_def = increment
        self.stacking, self.stacking_def = stacking
        self.turns, self.turns_def = turns
        self.stacks = np.zeros(200)
        self.stacks_def = np.zeros(200)
        self.multiplier = multiplier
        self.priority = 50
        self.type = types[normalized_type]

    def run(self, character):
        character.roll_add()
        if not self.stacking:
            increase_temp(character, self.increment, "atk")
        if not self.stacking_def:
            increase_temp(character, self.increment_def, "defense")


        if not character.game.training:
            print("SUPER ATTACK: ",end="")
        character.notify_listeners(EventType("when_attacking"))
        character.notify_listeners(EventType("when_super_attacking"))
        character.record_damage(crit(character, super_attack_calc(character, self.multiplier)))
        character.modify_defense(defense_calc(character))
        character.increment("super_attacks_performed")
        character.increment("attacks_performed")
        character.notify_listeners(EventType("after_attacking"))
        character.notify_listeners(EventType("after_super_attacking"))

        if self.stacking:
            increase_stacks(character, self.increment, "atk", self.stacks, self.turns)

        if self.stacking_def:
            increase_stacks(character, self.increment_def, "defense", self.stacks_def, self.turns_def)

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "multiplier": self.multiplier,
            "increment": list((self.increment, self.increment_def)),
            "stacking": list((self.stacking, self.stacking_def)),
            "turns": list((self.turns, self.turns_def)),
            "typing":self.type

        }

    @classmethod
    def from_dict(cls, data):
        # Unpack lists stored in to_dict back into tuples for the constructor
        increment = tuple(data.get("increment", (0, 0)))
        stacking = tuple(data.get("stacking", (False, False)))
        turns = tuple(data.get("turns", (99, 99)))
        typing = data.get("typing", None)

        return cls(
            multiplier=data.get("multiplier", 1),
            increment=increment,
            stacking=stacking,
            turns=turns,
            type = typing
        )


@register
class ActiveSkillAttack:
    def __init__(self, multiplier, increment=(0, 0),temporarily = True,type = None):
        types = {"Unarmed":"Unarmed",
                 "Ki_blast":"Ki_Blast",
                 "Weapon":"Weapon",
                 "Other":"Other",
                 None:None}

        if type is not None:
            normalized_type = type.capitalize()
        else:
            normalized_type = None

        self.increment, self.increment_def = increment
        self.temporarily = temporarily
        self.turns = 0
        self.stacks = np.zeros(200)
        self.multiplier = multiplier
        self.priority = 0
        self.activated = False
        self.type = types[normalized_type]

    def run(self, character):

        if not character.initialised:
            character.initialize(character.turn)

        if not character.acted:
            character.act(30)



        character.roll_add()
        increase_temp(character, self.increment, "atk")
        increase_temp(character, self.increment_def, "defense")
        if not character.game.training:
            print("ACTIVE SKILL LAUNCHED")

        character.notify_listeners(EventType("when_attacking"))
        character.notify_listeners(EventType("when_super_attacking"))
        character.record_damage(crit(character, active_skill_calc(character, self.multiplier)))
        character.increment("super_attacks_performed")
        character.increment("attacks_performed")
        character.notify_listeners(EventType("after_attacking"))
        character.notify_listeners(EventType("after_super_attacking"))
        if self.temporarily:
            increase_temp(character, -1 * self.increment, "atk")
            increase_temp(character, -1 *self.increment_def, "defense")

        character.modify_defense(defense_calc(character))
        self.activated = True


    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "multiplier": self.multiplier,
            "increment": list((self.increment, self.increment_def)),
            "temporarily":self.temporarily,
            "types": self.type
        }

    @classmethod
    def from_dict(cls, data):
        increment, increment_def = data.get("increment", (0, 0))
        return cls(
            multiplier=data.get("multiplier"),
            increment=(increment, increment_def),
            temporarily= data.get("temporarily", True),
            type=data.get("types")

        )

@register
class SuperEffective:
    def __init__(self):
        self.force_run_flag = None
        self.priority = 0

    def run(self, character):
        character.info["super_effective"] = True

    def to_dict(self):
        return {
            "type": self.__class__.__name__
        }

    @classmethod
    def from_dict(cls, data):
        return cls()

    def force_run(self):
        self.force_run_flag = True





@register
class CounterAttack:
    def __init__(self, multiplier, increment=(0, 0)):
        self.force_run_flag = None
        self.increment, self.increment_def = increment
        self.stacking = False
        self.turns = 99
        self.stacks = np.zeros(200)
        self.multiplier = multiplier

    def run(self, character):
        if not character.initialised:
            character.initialize(character.turn)

        if not character.acted:
            character.act(30)



        character.roll_add()
        if not self.stacking:
            increase_temp(character, self.increment, "atk")
            increase_temp(character, self.increment_def, "defense")
        if not character.game.training:
            print("COUNTER ATTACK ",end="")
        character.notify_listeners(EventType("when_attacking"))
        character.record_damage(crit(character, counter_calc(character, self.multiplier)))
        character.modify_defense(defense_calc(character))
        character.increment("attacks_performed")
        character.notify_listeners(EventType("after_attacking"))


    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "multiplier": self.multiplier,
            "increment": list((self.increment, self.increment_def)),
        }

    @classmethod
    def from_dict(cls, data):
        increment, increment_def = data.get("increment", (0, 0))
        return cls(
            multiplier=data.get("multiplier"),
            increment=(increment, increment_def)
        )
    
    def force_run(self):
        self.force_run_flag = True


@register
class StandbyAttack:
    def __init__(self, multiplier, raiser):
        self.turns = 99
        self.raiser = raiser
        self.stacks = np.zeros(200)
        self.multiplier = multiplier
        self.priority = 30

    def run(self, character):
        character.notify_listeners(EventType("when_attacking"))
        character.notify_listeners(EventType("when_super_attacking"))
        if not character.game.training:
            print("STANDBY ATTACK: ", end = "")

        character.roll_add()
        character.record_damage(crit(character, standby_calc(character,self.multiplier, self.raiser)))
        character.modify_defense(defense_calc(character))
        character.increment("super_attacks_performed")
        character.increment("attacks_performed")
        character.notify_listeners(EventType("after_attacking"))
        character.notify_listeners(EventType("after_super_attacking"))


    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "multiplier": self.multiplier,
            "raiser":self.raiser,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            multiplier=data.get("multiplier"),
            raiser=data.get("raiser")
        )

class Random:
    def __init__(self, possibilities):
        self.possibilities

@register
class NormalAttack:
    def __init__(self):
        pass

    def run(self, character):

        character.notify_listeners(EventType("when_attacking"))
        if not character.game.training:
            print("NORMAL ATTACK: ", end="")
        character.record_damage(crit(character, normal_attack_calc(character)))
        character.increment("attacks_performed")
        character.roll_add()
        character.notify_listeners(EventType("after_attacking"))

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
        }

    @classmethod
    def from_dict(cls, data):
        return cls()


@register
class Condition:
    def __init__(self, condition, effect):
        self.condition = condition
        self.effect = effect
        self.priority = self.effect.priority


    def run(self, character):
        # Check if condition passes
        if self.condition(character):
            if callable(self.effect):
                output = self.effect(character)
                if output is not None:
                    return output
            else:
                output = self.effect.run(character)
                if output is not None:
                    return output
        return None

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "condition": self.condition.to_dict(),
            "effect": self.effect.to_dict()
        }

    @classmethod
    def from_dict(cls, data):
        condition_obj = object_from_dict(data["condition"])
        effect_obj = object_from_dict(data["effect"])
        return cls(
            condition=condition_obj,
            effect=effect_obj
        )

    def force_run(self):
        self.effect.force_run()






@register
class And:
    def __init__(self, *effects):
        self.effects = effects
        self.priority = 25

    def acquire_authorisation(self,character):
        for effect in self.effects:
            if isinstance(effect,RaiseDomain):
                if not effect.acquire_authorisation(character):
                    return False
        return True

    def contains_instance(self,instance):
        for effect in self.effects:
            if isinstance(effect,instance):
                return True
            return False


    def run(self, character):
        output = None
        for effect in self.effects:
            output = effect.run(character)
        if(output is not None):
            return output

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "effects": [effect.to_dict() for effect in self.effects]
        }

    @classmethod
    def from_dict(cls, data):
        effects_list = [object_from_dict(d) for d in data.get("effects", [])]
        return cls(*effects_list)

    def force_run(self):
        [effect.force_run() for effect in self.effects]





@register
class Chance:
    def __init__(self, chance, outcome1, outcome2=None):
        self.chance = chance / 100
        self.outcome1 = outcome1
        self.outcome2 = outcome2
        self.priority = self.outcome1.priority

    def run(self, character):
        roll = random.random()
        if roll < self.chance:
            self.outcome1.run(character)
        elif self.outcome2 is not None:
            self.outcome2.run(character)


    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "chance": self.chance * 100,  # store as percentage
            "outcome1": self.outcome1.to_dict(),
            "outcome2": self.outcome2.to_dict() if self.outcome2 else None
        }

    @classmethod
    def from_dict(cls, data):
        outcome1 = object_from_dict(data["outcome1"])
        outcome2 = object_from_dict(data["outcome2"]) if data.get("outcome2") else None
        return cls(chance=data.get("chance", 0), outcome1=outcome1, outcome2=outcome2)

    def force_run(self):
        self.outcome1.force_run()
        self.outcome2.force_run() if self.outcome2 else None



@register
class Additional:
    def __init__(self, chance=0):
        self.chance = chance  # store as a percentage (0–100)
        self.priority = 100
        self.force_run_flag = False

    def run(self, character):
        roll = random.random()
        if roll < (self.chance / 100):  # convert here instead
            character.perform_super_attack()
        else:
            character.perform_normal_attack()

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "chance": self.chance
        }

    @classmethod
    def from_dict(cls, data):
        return cls(chance=data.get("chance", 0))

    def force_run(self):
        self.force_run_flag = True


@register
class AdditionalSuperAttack:
    def __init__(self):
        self.priority = 100
        self.force_run_flag = False

    def run(self, character):
        character.perform_super_attack()

    def to_dict(self):
        return {
            "type": self.__class__.__name__
        }

    @classmethod
    def from_dict(cls, data):
        return cls()

    def force_run(self):
        self.force_run_flag = True


@register
class RaiseDamageReduction:
    def __init__(self, amount, increment=0, maximum=999):
        self.force_run_flag = None
        self.amount = amount
        self.increment = increment
        self.maximum = maximum
        self.priority = 10

    def run(self, character):
        if self not in character.records or self.force_run_flag:
            character.add_to_records(self)
            amount = self.amount
            maximum = self.maximum

            if (amount > maximum):
                character.combat_stats["damage_reduction"] += maximum

            else:
                character.combat_stats["damage_reduction"] += amount

            if (self.increment > 0):
                self.amount += self.increment

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "amount": self.amount,
            "increment": self.increment,
            "maximum": self.maximum
        }

    @classmethod
    def from_dict(cls, data):
        return cls(amount=data["amount"],
                   increment=data["increment"],
                   maximum=data["maximum"])
    
    def force_run(self):
        self.force_run_flag = True



@register
class SetDamageReduction:
    def __init__(self, amount):
        self.force_run_flag = None
        self.amount = amount
        self.priority = 10

    def run(self, character):
        if self not in character.records or self.force_run_flag:
            character.add_to_records(self)
            amount = self.amount
            character.combat_stats["damage_reduction"] = amount

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "amount": self.amount
        }

    @classmethod
    def from_dict(cls, data):
        return cls(amount=data["amount"])

    def force_run(self):
        self.force_run_flag = True


@register
class RaiseEvasion:
    def __init__(self, amount, increment=0, maximum=999):
        self.amount = amount
        self.increment = increment
        self.maximum = maximum
        self.priority = 0
        self.force_run_flag = False

    def run(self, character):
        if self not in character.records or self.force_run_flag:
            character.add_to_records(self)
            amount = self.amount
            maximum = self.maximum

            if (amount > maximum):
                character.combat_stats["evade_chance"] += maximum

            else:
                character.combat_stats["evade_chance"] += amount

            if (self.increment > 0):
                self.amount += self.increment

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "amount": self.amount,
            "increment": self.increment,
            "maximum": self.maximum
        }

    @classmethod
    def from_dict(cls, data):
        return cls(amount=data["amount"],
                   increment=data["increment"],
                   maximum=data["maximum"])

    def force_run(self):
        self.force_run_flag = True


@register
class RaiseCritical:
    def __init__(self, amount, increment=0, maximum=999):
        self.amount = amount
        self.increment = increment
        self.maximum = maximum
        self.force_run_flag = False

    def run(self, character):
        if self not in character.records or self.force_run_flag:
            character.add_to_records(self)
            amount = self.amount
            maximum = self.maximum

            if (amount > maximum):
                character.combat_stats["crit_chance"] += maximum

            else:
                character.combat_stats["crit_chance"] += amount

            if (self.increment > 0):
                self.amount += self.increment

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "amount": self.amount,
            "increment": self.increment,
            "maximum": self.maximum
        }

    @classmethod
    def from_dict(cls, data):
        return cls(amount=data["amount"],
                   increment=data["increment"],
                   maximum=data["maximum"])

    def force_run(self):
        self.force_run_flag = True


class MyCustomError(Exception):
    pass

@register
class ActivateGuard:
    def __init__(self):
        self.priority = 0

    def run(self, character):
        character.activate_guard()

    def to_dict(self):
        return {
            "type": self.__class__.__name__
        }

    @classmethod
    def from_dict(cls, data):
        return cls()

    def force_run(self):
        self.force_run_flag = True




@register
class With:
    def __init__(self, event_type, effect, reset_flag=False, max_triggers=None):
        # Normalize event_type to a list of strings
        if isinstance(event_type, (list, tuple, set)):
            self.event_types = list(event_type)
        else:
            self.event_types = [event_type]

        self.effect = effect
        self.max_triggers = max_triggers
        self.reset_flag = reset_flag
        self.triggers = 0
        self.activation = False
        self.finish_turn = None

    def reset(self):
        if self.reset_flag:
            self.triggers = 0

    def initialize(self, character):
        if not self.reset_flag:
            runs = self.triggers
            for _ in range(runs):
                self.run(character)
                self.triggers -= 1

    def get_event_types(self):
        """Return all event types as EventType objects."""
        return [EventType(et) for et in self.event_types]

    def force_run(self):
        self.effect.force_run()

    def run(self, character):
        if self.max_triggers is None or self.triggers < self.max_triggers:
            self.effect.run(character)
            self.triggers += 1
            self.force_run()

    def check_type(self, event_type):
        return event_type in map(EventType,self.event_types)

    def to_dict(self):
        data = {
            "type": self.__class__.__name__,
            "event_type": (
                self.event_types[0]
                if len(self.event_types) == 1
                else list(self.event_types)
            ),
            "effect": self.effect.to_dict(),
            "reset_flag": self.reset_flag
        }

        if self.max_triggers is not None:
            data["max_triggers"] = self.max_triggers

        return data

    @classmethod
    def from_dict(cls, data):
        effect_obj = object_from_dict(data["effect"])
        max_triggers = data.get("max_triggers")

        event_type = data["event_type"]

        # Defensive normalization (supports string or list)
        if isinstance(event_type, (list, tuple, set)):
            event_type = list(event_type)

        return cls(
            event_type=event_type,
            effect=effect_obj,
            reset_flag=data.get("reset_flag", False),
            max_triggers=max_triggers
        )



@register
class RaiseChargeCount:
    def __init__(self, amount = 1):
        self.amount = amount
        self.priority = 10
        self.force_run_flag = False

    def run(self, character):
        if self not in character.records or self.force_run_flag:
            character.add_to_records(self)
            character.increment("charge_count",self.amount)
    
    def force_run(self):
        self.force_run_flag = True 

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "amount": self.amount
        }

    @classmethod
    def from_dict(cls, data):
        return cls(amount=data["amount"])


@register
class Transform:
    def __init__(self, new_id):
        self.new_id = new_id
        self.previous_character = None
        self.priority = 0

    def run(self, character):
            character.reset()
            unit = object_from_dict(database.get_unit(self.new_id))
            self.previous_character = character
            unit.set_leader_skill_boost(character.leader_skill_boost)
            unit.set_hp_stats(character.hp_stats)
            unit.set_stacks(character.get_stacks())
            unit.set_links((30,5))
            unit.accumulated_damage = character.accumulated_damage
            unit.stats = {"turns_in_battle": 0,
                      "attacks_performed": 0,
                      "super_attacks_performed": 0,
                      "attacks_received": 0,
                      "guard_activations": 0,
                      "attacks_evaded": 0,
                      "charge_count":0}
            unit.stats["turns_in_battle"] = character.stats["turns_in_battle"]
            unit.sot_stats = character.sot_stats
            unit.set_activation_turn(character.turn)
            unit.info["slot"] = character.info["slot"]
            if not character.game.training:
                print("Transformed into Unit: ", unit.name + " | " + unit.title)
            return  character.game.listener({"type":Alert.TRANSFORMATION,
                                             "payload":unit,
                                             "sender":character})



    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "new_id": self.new_id
        }

    @classmethod
    def from_dict(cls, data):
        return cls(data["new_id"])





class TransformToInstance:
    def __init__(self, unit):
        self.unit = unit

    def run(self, character):
        return self.unit



@register
class Schedule:
    def __init__(self, effect):
        self.effect = effect
        self.priority = effect.priority

    def run(self, character):
        character.add_to_scheduler_post((self,self.effect))

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "effect": self.effect.to_dict(),
        }

    @classmethod
    def from_dict(cls, data):
        return cls(effect=object_from_dict(data["effect"]))

    def force_run(self):
        self.effect.force_run()

@register
class StandBy:
    def __init__(self,new_id,turns):
        self.new_id = new_id
        self.priority = 30
        self.turns = turns
        self.finish_turn = None
        self.activated = False
        self.previous_character = None

    def run(self, character):
        if not self.activated:
            self.activated = True
            character.reset()
            self.finish_turn = character.turn + self.turns
            unit = object_from_dict(database.get_unit(self.new_id))
            self.previous_character = character
            unit.set_leader_skill_boost(character.leader_skill_boost)
            unit.set_hp_stats(character.hp_stats)
            unit.set_stacks(character.get_stacks())
            unit.accumulated_damage = character.accumulated_damage
            unit.stats = character.stats
            unit.sot_stats = character.sot_stats
            unit.set_activation_turn(character.turn)
            unit.set_transformation(self)
            unit.slot = 1
            unit.add_basic(Condition(TurnCondition(">=", self.finish_turn), self))
            unit.set_previous_character(character)
            if not character.game.training:
                print("Transformed into Unit: ", unit.name + " | " + unit.title)
            return unit
        elif self.finish_turn is not None and self.activated and character.turn >= self.finish_turn:
            unit = self.previous_character
            self.previous_character.set_leader_skill_boost(character.leader_skill_boost)
            self.previous_character.set_hp_stats(character.hp_stats)
            self.previous_character.set_stacks(character.get_stacks())
            self.previous_character.accumulated_damage = character.accumulated_damage
            self.previous_character.stats = character.stats
            self.previous_character.sot_stats = character.sot_stats
            self.previous_character.set_activation_turn(character.turn)
            self.previous_character.slot = 2
            if not character.game.training:
                print("Reverted to Unit: ", unit.name + " | " + unit.title)
            self.finish_turn = None
            return self.previous_character
        else:
            pass

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "new_id": self.new_id,
            "turns": self.turns
        }

    @classmethod
    def from_dict(cls, data):
        return cls(data["new_id"],data["turns"])


@register
class EarlyRevert:
    def __init__(self):
        pass

    def run(self, character):
        if not character.game.training:
            print("REVERTED")
        return character.early_revert()



    def to_dict(self):
        return {
            "type": self.__class__.__name__,
        }

    @classmethod
    def from_dict(cls, data):
        return cls()




class Per:
    def __init__(self, tracked_variable, effect, maximum=999):
        self.tracked_variable = tracked_variable
        self.effect = effect
        self.maximum = maximum

    def run(self, character):
        tracked_variable = self.tracked_variable(character)
        if tracked_variable <= self.maximum:
            for x in range(tracked_variable):
                self.effect.run(character)





@register
class ForTurns:
    def __init__(self, turns, effect):
        self.turns = turns
        self.effect = effect
        self.activation_turn = None  # turn when effect was activated

    @property
    def active(self):
        """Effect is active if it has been activated and not expired yet."""
        if self.activation_turn is None:
            return False
        return True

    def finished(self, current_turn):
        """Check if the effect has expired based on turn."""
        if self.activation_turn is None:
            return True
        return current_turn >= self.activation_turn + self.turns

    def run(self, character):
        if self.active and not self.finished(character.turn):
            pass

        # Effect triggers immediately
        self.effect.run(character)
        self.activation_turn = character.turn

        # Schedule future runs only if duration > 1
        if self.turns > 1:
            character.add_to_scheduler(self)



    def run_from_schedule(self, character):
        if self.finished(character.turn):
            # Reset so the task can be reused
            self.activation_turn = None
            return

        # Effect triggers each scheduled tick
        self.effect.run(character)
        character.add_to_scheduler(self)  # re-add if still within duration

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "turns": self.turns,
            "effect": self.effect.to_dict()  # nested object
        }

    @classmethod
    def from_dict(cls, data):
        effect_obj = object_from_dict(data["effect"])
        return cls(
            turns=data["turns"],
            effect=effect_obj
        )






@register
class RaiseHP:
    def __init__(self, amount):
        self.amount = amount
        self.force_run_flag = False

    def run(self, character):
        if self not in character.records or self.force_run_flag:
            character.add_to_records(self)
            pass

    def to_dict(self):
        return {
            "type": "RaiseHP",
            "amount": self.amount,

        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            amount=data["amount"],
        )

    def force_run(self):
        self.force_run_flag = True


@register
class Nullify:
    def __init__(self):
        self.force_run_flag = None
        self.priority = 25

    def run(self, character):
        character.info["nullification"] = True

    def to_dict(self):
        return {
            "type":self.__class__.__name__,
        }

    @classmethod
    def from_dict(cls, data):
        return cls()

    def force_run(self):
        self.force_run_flag = True


@register
class ActiveSkill:
    def __init__(self,condition,effect):
        self.force_run_flag = None
        self.condition = condition
        self.effect = effect
        self.activation_flag = False

    def acquire_authorisation(self,character):
        if isinstance(self.effect,RaiseDomain):
            return self.effect.acquire_authorisation(character)
        elif isinstance(self.effect,And):
            return self.effect.acquire_authorisation(character)
        else:
            return True

    def check_condition(self,character):
        return self.acquire_authorisation(character) and self.condition(character) and not self.activation_flag

    def run(self, character):
            self.effect.run(character)
            self.activation_flag = True
            character.info["active_skill_performed"] = True

    @classmethod
    def from_dict(cls, data):
        condition_obj = object_from_dict(data["condition"])
        effect_obj = object_from_dict(data["effects"])
        return cls(
            condition= condition_obj,
            effect = effect_obj
        )

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "condition": self.condition.to_dict(),
            "effects": self.effect.to_dict(),
        }

    def force_run(self):
        self.force_run_flag = False

@register
class Domain:
    def __init__(self, name, effect, turns):
        self.force_run_flag = None
        self.name = name
        self.effect = effect
        self.turns = turns
    
    def run(self, character):
        if not character.game.training:
            print("DOMAIN RAISED:",self.name)
        self.effect.run(character)
    
    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "name": self.name,
            "effect": self.effect.to_dict(),
            "turns": self.turns,
        }
    @classmethod
    def from_dict(cls, data):
        return cls(
        name= data["name"],
        effect= object_from_dict(data["effect"]),
        turns= data["turns"])
    
    def force_run(self):
        self.force_run_flag = True

    def reduce_turns(self,amount):
        self.turns -= amount

    def get_name(self):
        return self.name

    def get_turns(self):
        return self.turns

@register
class RaiseDomain:
    def __init__(self, domain_id):
        self.force_run_flag = False
        self.domain_id = domain_id

    def acquire_authorisation(self,character):
        if character.game.domain is None:
            return True
        else:
            return False

    def run(self, character):
        if self.acquire_authorisation(character):
            character.game.listener({"type": Alert.DOMAIN,
                                     "payload": object_from_dict(database.get_domain(self.domain_id)),
                                     "sender": character})
            return True
        else:
            return False

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "domain_id": self.domain_id
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            domain_id=data["domain_id"]
        )

    def force_run(self):
        self.force_run_flag = True








def super_attack_calc(character, multiplier):
    multiplier = multiplier.lower()
    sa_multipliers = {
        "colossal": (425, 450),
        "mega-colossal": (570, 620),
        "immense": (505, 530),
        "supreme": (430, 530),
        "destructive": (420, 470),
        "ferocious": (400, 400),  # EZA doesn't change
        "tremendous": (300, 300),
        "enormous": (200, 200)
    }

    try:
        normal_val, eza_val = sa_multipliers[multiplier]
    except KeyError:
        raise MyCustomError("multiplier typo")

    # Select based on EZA
    attack_stat = character.attack_stat
    leader_skill = lazy(character.leader_skill_boost[0] * 2)
    sa_mult = eza_val if character.EZA else normal_val
    start_passive = lazy(character.start_passive[0] + character.support[0])
    links = lazy(character.links[0])
    active_boost = lazy(character.active_boost[0])
    domain_boost = lazy(character.domain_boost[0])

    ki = character.ki[11] / 100
    if multiplier == "mega-colossal":
        ki = character.ki[23] / 100
    end_passive = lazy(character.end_passive[0])

    if character.sa_nodes:
        sa_mult += (15 * 5)
    else:
        sa_mult += (6 * 5)

    sa_mult += character.stack_tracker[0] + character.temp_tracker[0]
    sa_mult = lazy(sa_mult) - 1


    damage_list = [attack_stat, leader_skill, start_passive, links, domain_boost, active_boost, ki, end_passive,
                   sa_mult]

    cuml = attack_stat
    for x in range(1, len(damage_list)):
        if x == 5:
            cuml = math.ceil(cuml * damage_list[x])
        else:
            cuml = math.floor(cuml * damage_list[x])
    return cuml


def normal_attack_calc(character):
    attack_stat = character.attack_stat
    leader_skill = lazy(character.leader_skill_boost[0] * 2)
    start_passive = lazy(character.start_passive[0] + character.support[0])
    end_passive = lazy(character.end_passive[0])
    stacks = lazy(character.stack_tracker[0] + character.temp_tracker[0])
    links = lazy(character.links[0])
    active_boost = lazy(character.active_boost[0])
    ki = character.ki[11] / 100
    domain_boost = lazy(character.domain_boost[0])

    damage_list = [attack_stat, leader_skill, start_passive, stacks, domain_boost, links, active_boost, ki, end_passive]
    cuml = attack_stat
    for x in range(1, len(damage_list)):
        if x == 6:
            cuml = math.ceil(cuml * damage_list[x])
        else:
            cuml = math.floor(cuml * damage_list[x])

    return cuml


def active_skill_calc(character, multiplier):
    multiplier = multiplier.lower()
    sa_multipliers = {
        "ultimate": 550,
        "mega-colossal": 440
    }

    attack_stat = character.attack_stat
    leader_skill = lazy(character.leader_skill_boost[0] * 2)
    sa_mult = sa_multipliers[multiplier]
    start_passive = lazy(character.start_passive[0] + character.support[0])
    links = lazy(character.links[0])
    active_boost = lazy(character.active_boost[0])
    ki = character.ki[23] / 100
    end_passive = lazy(character.end_passive[0])
    domain_boost = lazy(character.domain_boost[0])
    if character.sa_nodes:
        sa_mult += (15 * 5)
    else:
        sa_mult += (6 * 5)

    sa_mult += character.stack_tracker[0] + character.temp_tracker[0]
    sa_mult = lazy(sa_mult) - 1

    damage_list = [attack_stat, leader_skill, start_passive, links, domain_boost, active_boost, ki, end_passive,
                   sa_mult]

    cuml = attack_stat
    for x in range(1, len(damage_list)):
        if x == 5:
            cuml = math.ceil(cuml * damage_list[x])
        else:
            cuml = math.floor(cuml * damage_list[x])

    return cuml


def counter_calc(character, multiplier):
    multiplier = multiplier.lower()
    sa_multipliers = {
        "ferocious": 400,
        "tremendous": 300,
        "enormous": 200,
        "super intense": 500
    }

    attack_stat = character.attack_stat
    leader_skill = lazy(character.leader_skill_boost[0] * 2)
    sa_mult = sa_multipliers[multiplier]
    start_passive = lazy(character.start_passive[0] + character.support[0])
    links = lazy(character.links[0])
    active_boost = lazy(character.active_boost[0])
    ki = character.ki[23] / 100
    end_passive = lazy(character.end_passive[0])
    domain_boost = lazy(character.domain_boost[0])
    if character.sa_nodes:
        sa_mult += (15 * 5)
    else:
        sa_mult += (6 * 5)

    sa_mult += character.stack_tracker[0] + character.temp_tracker[0]
    sa_mult = lazy(sa_mult) - 1

    damage_list = [attack_stat, leader_skill, start_passive, links, domain_boost, active_boost, ki, end_passive,
                   sa_mult]

    cuml = attack_stat
    for x in range(1, len(damage_list)):
        if x == 5:
            cuml = math.ceil(cuml * damage_list[x])
        else:
            cuml = math.floor(cuml * damage_list[x])

    return cuml


def standby_calc(character, multiplier, raiser):
    sa_multipliers = {
        "ultimate": 550,
        "super-ultimate": 660
    }

    if character.stats["charge_count"] == 0:
        character.stats["charge_count"] = 1

    attack_stat = character.attack_stat
    leader_skill = lazy(character.leader_skill_boost[0] * 2)
    sa_mult = sa_multipliers[multiplier] + (character.stats["charge_count"] * raiser)
    start_passive = lazy(character.start_passive[0] + character.support[0])
    links = lazy(character.links[0])
    active_boost = lazy(character.active_boost[0])
    ki = character.ki[23] / 100
    end_passive = lazy(character.end_passive[0])
    domain_boost = lazy(character.domain_boost[0])
    if character.sa_nodes:
        sa_mult += (15 * 5)
    else:
        sa_mult += (6 * 5)

    sa_mult += character.stack_tracker[0] + character.temp_tracker[0]
    sa_mult = lazy(sa_mult) - 1

    damage_list = [attack_stat, leader_skill, start_passive, links, domain_boost, active_boost, ki, end_passive,
                   sa_mult]

    cuml = attack_stat
    for x in range(1, len(damage_list)):
        if x == 5:
            cuml = math.ceil(cuml * damage_list[x])
        else:
            cuml = math.floor(cuml * damage_list[x])



    return cuml


class DefenseCalc:
    def __init__(self):
        pass

    def run(self, character):
        return defense_calc(character)


def defense_calc(character):
    defense_stat = character.defense_stat
    leader_skill = lazy(character.leader_skill_boost[1] * 2)
    start_passive = lazy(character.start_passive[1] + character.support[1])
    links = lazy(character.links[1])
    active_boost = lazy(character.active_boost[1])
    end_passive = lazy(character.end_passive[1])
    domain_boost = lazy(character.domain_boost[1])
    stacks = lazy(character.stack_tracker[1] + character.temp_tracker[1])

    defense_list = [defense_stat, leader_skill, start_passive, links, active_boost, end_passive, stacks, domain_boost]
    cuml = defense_stat
    for x in range(1, len(defense_list)):
        cuml = math.floor(cuml * defense_list[x])

    return cuml


def crit(character, damage):
    crit1 = character.combat_stats["crit_chance"] / 100
    crit2 = (character.hp_stats["crit"] * 2) / 100
    proc1 = random.random() <= crit1
    proc2 = random.random() <= crit2
    if proc1 or proc2:
        if not character.game.training:
            print("CRITICAL ",end = "")
        return 1.9 * damage
    else:
        return super_effective(character, damage)


def super_effective(character, damage):
    if character.info["super_effective"]:
        if not character.game.training:
            print("SUPER EFFECTIVE ", end="")
        return 1.5 * damage
    else:
        return damage
