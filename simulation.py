import math
import random

import database
from effects import SuperAttack
from file import unit_info_generator
from register import object_from_dict
from unit_logic import Alert, Actions


def lazy(x):
    return (x + 100) / 100


class Agent:
    def __init__(self):
        pass

    def choose_singular(self,state,available_actions):
        unit = state["unit"]
        turn = state["turn"]

        if unit.get_name() == "Super Saiyan Gogeta" and unit.get_title() == "Scattered Reflection of Overflowing Fighting Spirit":
            if Actions("active_skill") in available_actions:
                return Actions("active_skill")
        elif unit.get_name() == "Super Saiyan God SS Gogeta" and unit.get_title() == "Scattered Reflection of Overflowing Fighting Spirit":
            if Actions("active_skill") in available_actions and unit.stats["attacks_evaded"] >= 3:
                return Actions("active_skill")

        elif unit.get_name() == "Super Saiyan God SS Evolved Vegeta" and unit.get_title() == "True Warrior Race":
            if Actions("active_skill") in available_actions:
                return Actions("active_skill")
        elif unit.get_name() == "Super Saiyan God SS Gogeta" and unit.get_title() == "Ultimate and Supreme Fusion":
            if Actions("active_skill") in available_actions:
                unit.info["slot"] = 3
                return Actions("active_skill")
            elif turn >= 8:
                unit.info["slot"] = 3
                return None
            else:
                unit.info["slot"] = 2
                return None
        else:
            if Actions("active_skill") in available_actions:
                return Actions("active_skill")




        return None


class Simulation:
    def __init__(self,team,enemy,agent:Agent):
        self.team = team
        for i,player in enumerate(self.team):
            player.spawn  = i
            player.set_leader_skill_boost()
            player.game = self

        self.domain = None
        self.enemy = enemy

        self.agent = agent

        self.turn = 1
        self.slots = []
        self.attack_slots = [[],[],[],[]]

        self.loop_invalidated = False
        self.received_damage = 0

    def receive_damage(self,damage):
        dmg = (damage/100*70) - 200000
        print(dmg)
        if dmg <= 0:
            math.floor(random.random() * 100)
        else:
            self.received_damage += dmg



    def listener(self,alert):
        if alert["type"] == Alert.TRANSFORMATION:
            print(alert)
            print(self.team)
            self.loop_invalidated = True
            new_unit = alert["payload"]
            sender = alert["sender"]
            sender.__dict__.clear()
            sender.__dict__.update(new_unit.__dict__)
            sender.game = self

        if alert["type"] == Alert.DOMAIN:
            print(alert)
            self.loop_invalidated = True
            domain = alert["payload"]
            sender = alert["sender"]
            self.domain = domain



    def simulate_single_char(self):
        unit = self.team[0]
        self.turn = 1


        while True:
            print("TURN ", self.turn)



            if self.domain is not None:
                if self.domain.get_turns() > 0:
                    self.domain.run(unit)
                    self.domain.reduce_turns(2)
                else:
                    print("DOMAIN LOWERED:", self.domain.get_name())
                    self.domain = None


            unit.initialize(self.turn)
            if self.loop_invalidated:
                self.loop_invalidated = False
                continue
            #make_decisions
            available_actions = []
            for x in range(1,4):
                if unit.info["slot"] != x:
                    available_actions.append(Actions(x))
            if unit.check_active_skill_available():
                available_actions.append(Actions("active_skill"))
            state = {"turn": self.turn,
                    "unit": unit}
            action = self.agent.choose_singular(state,available_actions)
            if action is not None:
                if action == Actions("active_skill"):
                    unit.perform_active_skill()
                    self.loop_invalidated = True


            if self.loop_invalidated:
                self.loop_invalidated = False
                continue

            #Simulate_turn

            print("###################################")
            #unit.receive_damage(800000, "normal_attack")
            #unit.receive_damage(1800000, "super_attack", "ki_blast")
            print("###################################")
            unit.act()
            #print()
            print("###################################")
            unit.receive_damage(800000, "normal_attack")
            unit.receive_damage(800000, "normal_attack")
            unit.receive_damage(800000, "normal_attack")
            unit.receive_damage(800000, "normal_attack")
            #unit.receive_damage(1800000, "super_attack", "ki_blast")
            print("###################################")

            unit.report()

            print("Defence_Penalty =", (unit.received_damage/800000*100))
            print("Offence_Score =", (self.received_damage/(70000000/7)*100))
            unit.reset()
            self.received_damage = 0
            self.turn += 2
            print()

            if self.turn > 13:
                break

















#unit initialises
#Transformation occurs
#The game is listening for this and then swaps out the unit
#game needs to know which unit is which so send self and new unit







class Enemy:
    def __init__(self,char_info,enemy_stats,super_attack_stats):
        self.name = char_info["name"]
        self.categories = char_info["categories"]
        self.alignment = char_info["alignment"]


        self.hp = enemy_stats["hp"]
        self.defense = enemy_stats["defense"]
        self.attack = enemy_stats["attack"]
        self.damage_reduction = enemy_stats["damage_reduction"]
        self.number_of_attacks = enemy_stats["number_of_attacks"]


        self.super_attack_damage = super_attack_stats["damage"]
        self.percentage = super_attack_stats["percentage"]
        self.number_of_super_attacks = super_attack_stats["number_of_super_attacks"]
        self.cooldown = super_attack_stats["cooldown"]
        self.raises = super_attack_stats["raises"]


        types = {"Unarmed":"Unarmed",
                 "Ki_blast":"Ki_Blast",
                 "Weapon":"Weapon",
                 "Other":"Other",
                 None:None}

        type = super_attack_stats["type"]
        if type is not None:
            normalized_type = type.capitalize()
        else:
            normalized_type = None


        self.type = types[normalized_type]

        self.temp_tracker = [0,0]

    def distribute(self):
        ticks = 0
        number = 0
        percentage = self.percentage / 100
        slot1 = []
        slot2 = []
        slot3 = []
        slot4 = []

        for i in range(self.number_of_attacks):
            if random.random() < 0.5:
                slot1.append("a")
            elif random.random() < 0.5:
                slot2.append("a")
            elif random.random() < 0.5:
                slot3.append("a")
            else:
                slot4.append("a")

        for slot in [slot1,slot2,slot3,slot4]:
            for i,value in enumerate(slot):
                if random.random() < percentage and ticks == 0 and number <= self.number_of_super_attacks:
                    self.temp_tracker[0] += self.raises[0]
                    dmg = math.ceil(self.super_attack_damage * (lazy(self.temp_tracker[0])))
                    slot[i] = (dmg,"super_attack",self.type)
                    ticks = self.cooldown
                    number += 1
                elif ticks > 0:
                    dmg = math.ceil(self.attack * (lazy(self.temp_tracker[0])))
                    slot[i] = (dmg,"normal_attack")
                    ticks -= 1
                else:
                    dmg = math.ceil(self.attack * (lazy(self.temp_tracker[0])))#
                    slot[i] = (dmg, "normal_attack")

        self.temp_tracker = [0,0]
        return [slot1,slot2,slot3,slot4],map(len,[slot1,slot2,slot3,slot4])



e = Enemy(unit_info_generator("Super Saiyan Gogeta","Scattered Reflection of Overflowing Fighting Spirit"),
    {"hp": 50000000,"attack":770000,
     "defense":550000,
     "damage_reduction":70,
     "number_of_attacks":11},
          {"damage":2310000,
           "percentage":22.22,
           "number_of_super_attacks":2,
           "cooldown":5,
           "raises":(30,0),
           "type":"Other"}
          )

unit = object_from_dict(database.get_unit("U-000040"))
agent = Agent()
s = Simulation([unit],e, agent)
s.simulate_single_char()

