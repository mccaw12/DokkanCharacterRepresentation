import random
import math
from copy import deepcopy

import database
from database import object_from_dict, get_or_create_unit_entry, \
    get_or_create_transformation_entry
from register import register
from effects import *
from unit_logic import TurnsFromEntry, EventType, AttacksReceivedCondition, AllCondition, SlotCondition, DomainCondition


def unit_info_generator(name, title, transformation = 0, hp_stats = {"evade": 0, "additional": 0, "crit": 0},EZA = False):
    name = name
    title = title
    l, c, stats, a, t, r = database.get_char_information(name, title, transformation)
    hp = int(stats[0][3])
    atk = int(stats[1][3])
    defence = int(stats[2][3])

    hp_ext = (int(stats[0][2]) - int(stats[0][1])) * 0.4839
    atk_ext = (int(stats[1][2]) - int(stats[1][1])) * 0.4839
    defence_ext = (int(stats[2][2]) - int(stats[2][1])) * 0.4839

    if EZA and r == "UR":
        hp += hp_ext
        atk += atk_ext
        defence += defence_ext


    dictionary = {"name": name,
                  "title": title,
                  "typing": t,
                  "attack_stat": int(atk),
                  "defense_stat": int(defence),
                  "health_stat": int(hp),
                  "ki": [104.17, 108.33, 112.5, 116.67, 120.83, 125, 129.17, 133.33, 137.5, 141.67, 145.83, 150, 154.17,
                         158.33, 162.5, 166.67, 170.83, 175, 179.17, 183.33, 187.5, 191.67, 195.83, 200],
                  "EZA": EZA,
                  "sa_nodes": True,
                  "hp_stats": hp_stats,
                  "link_skills": l,
                  "categories": c,
                  "alignment":a
                  }
    return dictionary

def apply_transformation(active_unit):
    incoming = active_unit.info.get("incoming_transformation")
    if incoming is not None:
        print("ACTIVE UNIT SWITCH")
        active_unit.info["incoming_transformation"] = None
        return incoming, True
    return active_unit, False

def apply_domain(active_unit):
    incoming = active_unit.info["incoming_domain"]
    if incoming is not None:
        print("DOMAIN RAISED")
        active_unit.info["incoming_domain"] = None
        return  object_from_dict(database.get_domain(incoming)), True
    else:
        return None, False




def simulated_environment(active_unit,decision_fn = None):
    x = 1
    domain = None
    while x < 15:
        if domain is not None:
            if domain.get_turns() <= 0:
                active_unit.info["active_domain"] = None
                domain = None
                print("DOMAIN DOWN")
            else:
                active_unit.info["active_domain"] = domain.get_name()
                domain.run(active_unit)
                domain.reduce_turns(2)






        print("TURN", x)
        active_unit.initialize(x)
        if decision_fn is not None:
            decision_fn(active_unit)
        if domain is None:
         domain, raised = apply_domain(active_unit)
        active_unit, switched = apply_transformation(active_unit)
        if switched or raised:
            switched = False
            raised = False
            continue


        if active_unit.decisions:
            active_unit.decide()
            if domain is None:
                domain, raised = apply_domain(active_unit)
            active_unit, switched = apply_transformation(active_unit)
            if switched or raised or active_unit.info["active_skill_performed"]:
                switched = False
                raised = False
                active_unit.info["active_skill_performed"] = False
                continue

        active_unit.receive_damage(800000,"normal_attack")
        active_unit.receive_damage(1800000,"super_attack","ki_blast")
        active_unit.act()
        active_unit.report()
        active_unit.receive_damage(800000,"normal_attack")
        active_unit.receive_damage(1800000,"super_attack","ki_blast")
        active_unit.reset()
        print()
        x += 2

def percentage_to_decimal(p: float) -> float:
    return p / 100.0


@register
class Unit:
    def __init__(self, dictionary):

        self.name = dictionary["name"]
        self.title = dictionary["title"]
        self.health_stat = dictionary["health_stat"]
        self.attack_stat = dictionary["attack_stat"]
        self.defense_stat = dictionary["defense_stat"]
        self.typing = dictionary["typing"].upper()
        self.link_skills = list(map(database.get_link_skill, dictionary["link_skills"]))
        self.categories = dictionary["categories"]
        self.ki = dictionary["ki"]
        self.EZA = dictionary["EZA"]
        self.sa_nodes = dictionary["sa_nodes"]
        self.hp_stats = dictionary["hp_stats"]
        self.alignment = dictionary["alignment"]
        self.records = []


        self.game = None
        self.spawn = None
        self.initialised = False
        self.acted = False
        self.leader_skill = None
        self.id = None
        self.activation_turn = 0
        self.previous_character = None
        self.active_skill = None
        self.super_attack = None
        self.ultra_attack = None
        self.leader_skill_boost = None
        self.finish_skill = None
        self.standby_skill = None
        self.transformation = None
        self.stack_tracker = [0, 0]
        self.temp_tracker = [0, 0]
        self.start_passive = [0, 0]
        self.support = [0,0]
        self.active_boost = [0, 0]
        self.domain_boost = [0, 0]
        self.end_passive = [0, 0]
        self.links = [0,0]
        self.initialActions = []
        self.decisions = []
        self.actions = []
        self.listeners = []
        self.turn = 0
        self.accumulated_damage = 0
        self.received_damage = 0
        self.current_defense = 0
        self.charge_count = 0
        self.sot_stats = {"turns_in_battle": 0,
                          "attacks_performed": 0,
                          "super_attacks_performed": 0,
                          "attacks_received": 0,
                          "guard_activations": 0,
                          "attacks_evaded": 0,
                          "charge_count":0}
        self.stats = {"turns_in_battle": 0,
                      "attacks_performed": 0,
                      "super_attacks_performed": 0,
                      "attacks_received": 0,
                      "guard_activations": 0,
                      "attacks_evaded": 0,
                      "charge_count":0}
        self.combat_stats = {"evade_chance": 0,
                             "damage_reduction": 0,
                             "crit_chance": 0}
        self.info = {"slot": 2,
                     "hp_additional_proc": 0,
                     "guard": False,
                     "super_effective": False,
                     "nullification":False,
                     "active_skill":False,
                     "incoming_transformation":None,
                     "incoming_domain": None,
                     "active_domain": None,
                     "active_skill_performed": False,}

        self.scheduled_actions = []
        self.post_scheduled_actions = []
        self.id = database.get_unit_id(self.get_identification())

    def deactivate_guard(self):
        self.guard = False

    def add_to_records(self,instance):
        self.records.append(instance)

    def activate_guard(self):
        self.info["guard"] = True

    def add_to_scheduler_post(self, item):
        existing_first_values = {t[0] for t in self.post_scheduled_actions}
        if item[0] not in existing_first_values:
            self.post_scheduled_actions.append(item)

    def get_player_spawn(self):
        return self.spawn

    def set_leader_skill(self,lskill):
        self.leader_skill = lskill

    def add_to_scheduler(self, effect):
        self.scheduled_actions.append(effect)

    def execute_schedule(self):
        schedule = self.scheduled_actions[:]
        self.scheduled_actions = []

        for action in schedule:
            action.run_from_schedule(self)

    def set_leader_skill_boost(self, leader_skill=None):
        if leader_skill is None:
            leader_skill = [200, 200]
        self.leader_skill_boost = leader_skill

    def set_transformation(self,transformation):
        self.transformation = transformation

    def set_active_skill(self,active_skill):
        self.active_skill = active_skill

    def record_damage(self, damage):
        d1 = deepcopy(damage)
        self.accumulated_damage += damage
        self.game.receive_damage(d1)
        print(damage)


    def set_activation_turn(self, turn):
        self.activation_turn = turn

    def report(self):
        print(
            f"leader_skill = {self.leader_skill_boost}\n"
            f"start_passive = {self.start_passive}\n"
            f"end_passive = {self.end_passive}\n"
            f"links = {self.links}\n"
            f"domain_boost = {self.domain_boost}\n"
            f"stack_tracker = {self.stack_tracker}\n"
            f"temp_tracker  = {self.temp_tracker}\n"
            f"combat_stats = {self.combat_stats}\n"
            f"hp_stats = {self.hp_stats}\n"
            f"sot_stats = {self.sot_stats}\n"
            f"stats = {self.stats}\n\n"
            

            f"Total Damage Dealt {self.accumulated_damage}\n"
            f"Total Damage Received {self.received_damage}\n"
            f"EoT Defense {self.current_defense}"
        )

    def increment(self, type, amount = 1):
        self.stats[type] += amount
        self.sot_stats[type] += amount
        self.check_listeners(EventType(type))


    def add_basic(self, action):
        self.initialActions.append(action)


    def initialize(self, turn):
        if(self.stats["turns_in_battle"] == 0):
            self.id = database.get_unit_id(self.get_identification())
        self.increment("turns_in_battle")
        self.initialised = True


        if self.activation_turn == 0:
            self.activation_turn = turn
        self.turn = turn
        self.info["hp_additional_proc"] = 0
        self.execute_schedule()
        for action in self.initialActions:
            output = action.run(self)
            if output is not None:
                return output

        for listener in self.listeners:
            listener.initialize(self)
        temp = DefenseCalc()
        self.current_defense = temp.run(self)

    def add_action(self, action):
        self.actions.append(action)
        self.actions = sorted(self.actions, key=lambda action: action.priority)

    def modify_defense(self, defense):
        self.current_defense = defense

    def act(self,priority = 999):

        if self.ultra_attack is None and self.super_attack is None:
            pass
        elif self.ultra_attack is not None and self.ultra_attack not in self.actions:
            self.actions.append(self.ultra_attack)
        elif self.ultra_attack is None and self.super_attack not in self.actions:
            self.actions.append(self.super_attack)

        for action in self.actions:
            if action.priority < priority:
                action.run(self)

        if priority > 100:
            for action in self.post_scheduled_actions:
                action[1].run(self)
        self.post_scheduled_actions.clear()
        self.hp_add()
        self.acted = True

    def decide(self):
        for action in self.actions:
            if action.priority < 24:
                action.run(self)

        for decision in self.decisions[:]:
            x = decision.run(self)
            if x is not None:
                return x

        #for action in self.post_scheduled_actions:
        #    if
        #    action[1].run(self)
        #self.post_scheduled_actions.clear()
        return None

    def notify_listeners(self,notify:EventType):
        self.check_listeners(notify)

    def add_decision(self,decision):
        self.decisions.append(decision)

    def add_listener(self, listener):
        self.listeners.append(listener)

    def check_listeners(self, type):
        output = []
        for listener in self.listeners:
            if listener.check_type(type):
                temp = listener.run(self)
                if temp is not None:
                    output.append(temp)

        if len(output) > 0:
            return output

        return []

    def set_turn(self, turn):
        self.turn = turn

    def set_super(self, sp):
        self.super_attack = sp

    def set_ultra(self, sp):
        self.ultra_attack = sp

    def set_finish(self,act):
        self.finish_skill = act


    #def perform_ultra_attack(self):
    #    print("ULTRA")
    #    self.ultra_attack.run(self)

    def perform_super_attack(self):
        if self.super_attack is not None:
            self.super_attack.run(self)
        elif self.ultra_attack is not None:
            self.ultra_attack.run(self)
        else:
            print("This Character Cannot Attack")

    def perform_finish_skill(self):
        self.finish_skill.run(self)

    def perform_active_skill(self):
        self.active_skill.run(self)

    def perform_standby(self):
        self.standby_skill.run(self)

    def perform_normal_attack(self):
        if self.super_attack is not None or self.ultra_attack is not None:
            char = NormalAttack()
            char.run(self)
        else:
            print("This Character Cannot Attack")

    def roll_add(self):
        roll = random.random()
        add_chance = (self.hp_stats["additional"]*2) / 100
        if roll <= add_chance:
            self.info["hp_additional_proc"] += 1

    def hp_add(self):
        if self.info["hp_additional_proc"] > 0:
            print("HIDDEN POTENTIAL ADDITIONAL")
            rolls = self.info["hp_additional_proc"]
            flag = False
            for x in range(rolls):
                if random.random() < 0.5:
                    flag = True

            if flag:
                AdditionalSuperAttack().run(self)
            else:
                Additional(0).run(self)

    def receive_damage(self, incoming_damage, damage_type, super_type=None):

        # BEFORE / WHEN listeners
        self.notify_listeners(EventType("targeted"))
        self.check_listeners(EventType(f"{damage_type}_when"))
        self.notify_listeners(EventType("receiving_attack_when"))
        if super_type is not None:
            l2 = self.check_listeners(EventType(f"{super_type}_when"))

        if self.info["nullification"]:
            print("NULLIFIED")
            self.info["nullification"] = False
            damage_dealt = 0
        else:
            damage_dealt = self.damage_calculation(incoming_damage, damage_type, super_type)

        # AFTER listeners
        self.notify_listeners(EventType("receiving_attack_after"))
        self.check_listeners(EventType(f"{damage_type}_after"))
        if super_type is not None:
            self.check_listeners(EventType(f"{super_type}_after"))

        self.received_damage += damage_dealt
        return damage_dealt



    def damage_calculation(self,incoming_damage,damage_type,super_type):
        evade_chance = self.hp_stats["evade"] / 100
        evade_chance2 = self.combat_stats["evade_chance"] / 100
        evade = random.random() <= evade_chance or random.random() <= evade_chance2
        variance = random.uniform(1.0, 1.03)
        guard_multiplier = 0.5 if self.info["guard"] else 1.0
        if self.info["guard"]:
            self.increment("guard_activations")
        reduction_multiplier = percentage_to_decimal(100.0 - self.combat_stats["damage_reduction"])
        damage_after_reduction = incoming_damage * reduction_multiplier * variance
        damage_after_defence = damage_after_reduction - self.current_defense
        final_damage_float = damage_after_defence * guard_multiplier


        # 7) Evasion check — if evaded, return 0 immediately
        if evade:
            self.increment("attacks_evaded")
            print("dodged", damage_type)
            return 0

        # 8) If damage is non-positive, return fallback random 0..99 (preserves old logic)
        if final_damage_float <= 0:
            self.increment("attacks_received")
            print("Double Digits", damage_type)
            return math.floor(random.random() * 100)
        else:
            self.increment("attacks_received")
            print("Attack Received ", damage_type, str(math.floor(final_damage_float)))
            return math.floor(final_damage_float)  # 1) Random variance (small multiplier)

    def reset(self):
        self.acted = False
        self.initialised = False
        self.deactivate_guard()
        self.info["nullification"] = False
        self.accumulated_damage = 0
        self.received_damage = 0
        self.current_defense = 0
        self.temp_tracker = [0, 0]
        self.start_passive = [0, 0]
        self.end_passive = [0, 0]
        self.domain_boost = [0,0]
        self.sot_stats = {"turns_in_battle": 0,
                          "attacks_performed": 0,
                          "super_attacks_performed": 0,
                          "attacks_received": 0,
                          "guard_activations": 0,
                          "attacks_evaded": 0,
                          "charge_count":0}
        self.combat_stats = {"evade_chance": 0,
                             "damage_reduction": 0,
                             "crit_chance": 0}

        for listener in self.listeners:
            listener.reset()
        self.post_scheduled_actions.clear()
        self.records.clear()

    def set_support(self, support=(0, 0)):
        if not isinstance(support, (list, tuple)) or len(support) != 2:
            raise ValueError("Support must be a tuple or list of length 2.")
        self.support = list(support)  # store as a list for consistency

    def set_links(self, support=(0, 0)):
        if not isinstance(support, (list, tuple)) or len(support) != 2:
            raise ValueError("Support must be a tuple or list of length 2.")
        self.links = list(support)  # store as a list for consistency

    def set_sa_nodes(self, bool):
        self.sa_nodes = bool

    def set_hp_stats(self,dicto):
        self.hp_stats = dicto

    def set_links(self, links = (0, 0)):
        self.links = links

    def get_stacks(self):
        return self.stack_tracker

    def set_stacks(self, stacks):
        self.stack_tracker = stacks

    def set_previous_character(self,instance):
        self.previous_character = instance

    def get_id(self):
        return self.id
    def get_name(self):
        return self.name
    def get_title(self):
        return self.title

    def get_categories(self):
        return self.categories

    def to_dict(self):
        temp = []
        for i in self.link_skills:
            temp.append(list(i.keys())[0])

        return {
            "type": "Unit",
            "name": self.name,
            "title":self.title,
            "alignment":self.alignment,
            "typing": self.typing,
            "leaderskill":self.leader_skill.to_dict(),
            "stats": {
                "health_stat": self.health_stat,
                "attack_stat": self.attack_stat,
                "defense_stat": self.defense_stat},
            "link_skills": list(map(database.get_link_skill_id, temp)),
            "categories": list(map(database.get_category_id, self.categories)),
            "ki": self.ki,
            "EZA": self.EZA,
            "sa_nodes": self.sa_nodes,
            "hp_stats": self.hp_stats,
            "initialActions": [i.to_dict() for i in self.initialActions],
            "actions": [a.to_dict() for a in self.actions],
            "listeners": [l.to_dict() for l in self.listeners],
            "decisions": [d.to_dict() for d in self.decisions],
            "active_skill": self.active_skill.to_dict() if self.active_skill is not None else None,
            "super_attack": self.super_attack.to_dict() if self.super_attack is not None else None,
            "ultra_attack": self.ultra_attack.to_dict() if self.ultra_attack is not None else None,
            "standby_skill": self.standby_skill.to_dict() if self.standby_skill is not None else None,
            "finish_skill": self.finish_skill.to_dict() if self.finish_skill is not None else None,
            "transformation":self.transformation.to_dict() if self.transformation is not None else None,
        }


    @classmethod
    def from_dict(cls, data):
        # Reconstruct nested objects if present
        stats = data["stats"]

        # Reconstruct the two dictionaries expected by the constructor
        dict1 = {
            "name": data["name"],
            "title": data["title"],
            "typing": data["typing"],
            "alignment": data["alignment"],
            "attack_stat": stats["attack_stat"],
            "defense_stat": stats["defense_stat"],
            "health_stat": stats["health_stat"],
            "support": data.get("support", 0),
            "ki": data.get("ki", []),
            "EZA": data.get("EZA", False),
            "sa_nodes": data.get("sa_nodes", False),
            "hp_stats": data.get("hp_stats", {}),
            "link_skills": data["link_skills"],
            "categories": [database.get_category(cat)["name"] for cat in data["categories"]]
        }
        # Create the instance
        obj = cls(dict1)
        info = database.get_unit(database.get_unit_id(obj.get_identification()))
        passive = database.get_passive(info["passive_id"])
        super_attack = database.get_super_attack(info["super_attack_id"])
        ultra_attack = database.get_super_attack(info["ultra_attack_id"])

        obj.initialActions = [object_from_dict(d) for d in passive.get("initialActions", [])]
        obj.actions = [object_from_dict(d) for d in passive.get("actions", [])]
        obj.listeners = [object_from_dict(d) for d in passive.get("listeners", [])]
        obj.decisions = [object_from_dict(d) for d in passive.get("decisions", [])]
        obj.super_attack = object_from_dict(super_attack)
        obj.ultra_attack = object_from_dict(ultra_attack)
        obj.active_skill = object_from_dict(passive.get("active_skill") )if passive.get("active_skill") else None
        obj.finish_skill = object_from_dict(data["finish_skill"]) if passive.get("finish_skill") else None
        obj.standby_skill = object_from_dict(data["standby_skill"]) if passive.get("standby_skill") else None
        obj.transformation = object_from_dict(data["transformation"]) if passive.get("transformation") else None


        return obj

    def set_standby(self,standby):
        self.standby_skill = standby


    def early_revert(self):
        self.previous_character.set_leader_skill_boost(self.leader_skill_boost)
        self.previous_character.set_hp_stats(self.hp_stats)
        self.previous_character.set_stacks(self.get_stacks())
        self.previous_character.accumulated_damage = self.accumulated_damage
        self.previous_character.stats = self.stats
        self.previous_character.sot_stats = self.sot_stats
        self.previous_character.set_activation_turn(self.turn)
        self.previous_character.slot = 2
        return self.previous_character

    def clear_values(self):
        self.initialActions.clear()
        self.actions.clear()
        self.decisions.clear()
        self.listeners.clear()

    def get_super_attack(self):
        return self.super_attack.to_dict()

    def get_ultra_attack(self):
        return self.ultra_attack.to_dict()

    def get_passive(self):
        passive = {
        "uid": database.get_or_create_unit_entry(self.get_identification()),
        "initialActions": [i.to_dict() for i in self.initialActions],
        "actions": [a.to_dict() for a in self.actions],
        "listeners": [l.to_dict() for l in self.listeners],
        "decisions": [d.to_dict() for d in self.decisions],
        "active_skill": self.active_skill.to_dict() if self.active_skill is not None else None,
        "finish_skill": self.finish_skill.to_dict() if self.finish_skill is not None else None,
        "transformation": self.transformation.to_dict() if self.transformation is not None else None,
        "standby_skill": self.standby_skill.to_dict() if self.standby_skill is not None else None}
        return passive
    def get_identification(self):
        return {"name": self.name,
                "title": self.title}


    def get_payload(self):
        temp = []
        for i in self.link_skills:
            temp.append(list(i.keys())[0])
        assigned_id = database.get_or_create_unit_entry(self.get_identification())
        return {
            "type": "Unit",
            "name": self.name,
            "title": self.title,
            "alignment":self.alignment,
            "typing": self.typing,
            "leader_skill": self.leader_skill.to_dict() if self.leader_skill else None,
            "stats": {
                "health_stat": self.health_stat,
                "attack_stat": self.attack_stat,
                "defense_stat": self.defense_stat},
            "link_skills": list(map(database.get_link_skill_id, temp)),
            "categories": list(map(database.get_category_id, self.categories)),
            "ki": self.ki,
            "EZA": self.EZA,
            "sa_nodes": self.sa_nodes,
            "hp_stats": self.hp_stats,
            "passive_id": database.get_or_create_passive_entry(assigned_id, self.get_passive()),
            "super_attack_id": database.get_or_create_super_entry(self.get_super_attack()) if self.super_attack is not None else None,
            "ultra_attack_id": database.get_or_create_super_entry(self.get_ultra_attack()) if self.ultra_attack is not None else None,
        }

    def check_active_skill_available(self):
        if self.active_skill is not None:
            return self.active_skill.check_condition(self)
        else:
            return False

def additional_logic(unit):
    if unit.get_name() == "Super Saiyan Gogeta":
        unit.info["active_skill"] = True
    if unit.get_name() == "Super Saiyan God SS Gogeta" and unit.get_title() == "Scattered Reflection of Overflowing Fighting Spirit":
        if unit.stats["attacks_evaded"] > 3:
            unit.info["active_skill"] = True
    if unit.get_name() == "Super Saiyan God SS Gogeta" and unit.get_title() == "Ultimate and Supreme Fusion":
        c = TurnsFromEntry(">",2)
        unit.info["active_skill"] = True
        active_skill = unit.decisions[0]
        if active_skill.activation_flag == False and active_skill.condition(unit):
            unit.info["slot"] = 3
            print("MOVED SLOT 3")
        else:
            pass
        if active_skill.activation_flag == True and active_skill.condition(unit):
            unit.info["slot"] = 2
            print("MOVED SLOT 2")
        if c(unit):
            print("MOVED SLOT 3")
            unit.info["slot"] = 3
    if unit.get_name() == "Super Saiyan Broly":
        unit.info["active_skill"] = True
    if ("Super Saiyan God SS Evolved Vegeta", "True Warrior Race") == (unit.get_name(),unit.get_title()):
        unit.info["active_skill"] = True











def reserve_spaces(info_lists: list):
    info = info_lists[0]
    unit = Unit(info)
    uid = get_or_create_unit_entry(unit.get_identification())
    other_uids = []


    for x in range(1,len(info_lists)):
        unit = Unit(info_lists[x])
        other_uids.append(get_or_create_transformation_entry(uid,x,unit.get_identification()))

    return uid,other_uids


#info = unit_info_generator("Golden Frieza","Despotic Punishment",0,{"evade":20,"additional":7,"crit":5},False)
#unit = Unit(info)
#unit.super_attack = SuperAttack("supreme",(50,50),(False,False),type="other")
#unit.add_basic(And(RaiseAtk(160),RaiseDef(130)))
#unit.add_listener(With(["attacks_recieved","attacks_evaded"],And(RaiseCritical(100),ForTurns(3,And(RaiseAtk(160),RaiseDef(130))))))
#unit.add_basic(Condition(TurnsFromEntry("<=",1),RaiseDamageReduction(60)))
#b = AllCondition(TurnsFromEntry(">=",2),TurnsFromEntry("<=",4),)
#unit.add_basic(Condition(b,RaiseDamageReduction(50)))
#b = TurnsFromEntry(">=",5)
#unit.add_basic(Condition(b,RaiseDamageReduction(40)))
#unit.add_basic(RaiseDamageReduction(20))
#database.add_unit_to_db(unit)





