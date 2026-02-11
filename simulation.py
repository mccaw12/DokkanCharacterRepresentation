import copy
import json
import math
import os
import random


import database
from effects import SuperAttack, ActiveSkill
from file import unit_info_generator, Unit
#from policy import Policy
from register import object_from_dict
from unit_logic import Alert, Actions

def seconds_to_denominations(num):
    units = [
        ("days", 24 * 60 * 60),
        ("hours", 60 * 60),
        ("minutes", 60),
        ("seconds", 1),
    ]

    result = {}

    for name, size in units:
        count, num = divmod(num, size)
        if count != 0:              # filter here
            result[name] = count

    return result

def lazy(x):
    return (x + 100) / 100

def safe_load_json(path):
    try:
        with open(path, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


class Policy:
    def __init__(self):
        pass

    def select_action(self,state,available_actions,Q):
        best_value = float("-inf")
        best_action = []

        for action in available_actions:
            action_value = Q.get((state, action), 0.0)
            if action_value > best_value:
                best_value = action_value
                best_action.clear()
                best_action.append(action)
            elif action_value == best_value:
                best_action.append(action)
        return random.choice(best_action)


class Agent:
    def __init__(self):
        self.Q = {}
        self.epsilon = 0.0
        self.alpha = 0.01
        self.gamma = 0.95
        self.trajectory = []
        self.policy = Policy()

        if os.path.exists("q_table.json"):
            data = safe_load_json("q_table.json")

            for state_key, actions in data.items():

                decoded = json.loads(state_key)

                name = decoded["name"]
                turn = decoded["turn"]
                active = decoded["active"]
                slot = decoded["slot"]
                swapped = decoded["swapped"]

                state = (name, turn, active, slot, swapped)

                for action_key, q_value in actions.items():
                    try:
                        action = Actions(int(action_key))
                    except Exception as e:
                        action = Actions(str(action_key))

                    self.Q[(state, action)] = q_value

    def choose(self,state,available_actions):
        if random.random() < self.epsilon:
            return random.choice(available_actions)
        else:
            return self.policy.select_action(state,available_actions,self.Q)

    def record(self,state, action,reward):
        self.trajectory.append((state,action,reward))

    def learn(self):
        G = 0
        seen = []

        for state, action, reward in reversed(self.trajectory):
            G = reward + self.gamma * G

            if (state, action) in seen:
                continue
            seen.append((state, action))

            old_reward = self.Q.get((state, action), 0.0)
            self.Q[(state, action)] = old_reward + self.alpha * (G - old_reward)

        self.trajectory.clear()

    def save_policy(self):
        data = {}
        for ((name, turn, active, slot, swapped), action), value in self.Q.items():

            state_key = json.dumps({
                "turn": turn,
                "name": name,
                "active": active,
                "slot": slot,
                "swapped": swapped
            }, sort_keys=True)

            action_key = str(action.value)   # or action.name

            if state_key not in data:
                data[state_key] = {}

            data[state_key][action_key] = value

        save_json("q_table.json", data)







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
        self.training = True

    def receive_damage(self,damage):
        dmg = (damage/100*70) - 200000
        if dmg <= 0:
            math.floor(random.random() * 100)
        else:
            self.received_damage += dmg



    def listener(self,alert):
        if alert["type"] == Alert.TRANSFORMATION:
            
            if not self.training:
                print(alert)
                print(self.team)
            self.loop_invalidated = True
            new_unit = alert["payload"]
            sender = alert["sender"]
            sender.__dict__.clear()
            sender.__dict__.update(new_unit.__dict__)
            sender.game = self

        if alert["type"] == Alert.DOMAIN:
            if not self.training:
                print(alert)
            self.loop_invalidated = True
            domain = alert["payload"]
            sender = alert["sender"]
            self.domain = domain



    def simulate_single_char(self):
        unit = self.team[0]
        self.turn = 1
        has_swapped = False


        while True:
            if not self.training:
                print("TURN ", self.turn)
            if self.domain is not None:
                if self.domain.get_turns() > 0:
                    self.domain.run(unit)
                    self.domain.reduce_turns(2)
                else:
                    if not self.training:
                        print("DOMAIN LOWERED:", self.domain.get_name())
                    self.domain = None


            unit.initialize(self.turn)
            if self.loop_invalidated:
                self.loop_invalidated = False
                continue

            state = (unit.get_name(),
                     self.turn,
                     unit.active_skill.check_condition(unit) if unit.active_skill is not None else None,
                     unit.info["slot"],
                     has_swapped)

            #make_decisions
            available_actions = []
            for x in range(1,4):
                if unit.info["slot"] != x:
                    available_actions.append(Actions(x))
            if unit.check_active_skill_available():
                available_actions.append(Actions("active_skill"))
            available_actions.append(Actions("done"))
            action = self.agent.choose(state,available_actions)
            if not self.training:
                print(action)
            if action is not None:
                if action == Actions("active_skill"):
                    unit.perform_active_skill()
                    self.loop_invalidated = True
                    agent.record(state, action, 0)
                    has_swapped = False
                elif action == Actions(1):
                    unit.info["slot"] = 1
                    self.loop_invalidated = True
                    if not self.training:
                        print("SWITCH TO SLOT 1")
                    agent.record(state, action, -70 * has_swapped)
                    has_swapped = True
                elif action == Actions(2):
                    unit.info["slot"] = 2
                    if not self.training:
                        print("SWITCH TO SLOT 2")
                    self.loop_invalidated = True
                    agent.record(state, action, -70 * has_swapped)
                    has_swapped = True
                elif action == Actions(3):
                     unit.info["slot"] = 3
                     if not self.training:
                        print("SWITCH TO SLOT 3")
                     self.loop_invalidated = True
                     agent.record(state, action, -70 * has_swapped)
                     has_swapped = True
                elif action == Actions("done"):
                    pass
                else:
                    raise Exception("Unknown Action")



            if self.loop_invalidated:
                self.loop_invalidated = False
                continue

            #Simulate_turn
            if not self.training:
                print("###################################")
            unit.receive_damage(800000, "normal_attack")
            unit.receive_damage(1800000, "super_attack", "ki_blast")
            if not self.training:
                print("###################################")
            unit.act()
            if not self.training:
                print()
                print("###################################")
            unit.receive_damage(800000, "normal_attack")
            unit.receive_damage(1800000, "super_attack", "ki_blast")
            if not self.training:
                print("###################################")

            if not self.training:
                unit.report()
            def_pen = (unit.received_damage/800000*100)
            off_score = (self.received_damage/(70000000/7)*100)
            if not self.training:
                print("Defence_Penalty =", def_pen)
                print("Offence_Score =", off_score)
            agent.record(state, action, off_score)
            unit.reset()
            self.received_damage = 0
            self.turn += 2
            has_swapped = False
            if not self.training:
                print()

            if self.turn >= 13:
                agent.learn()
                break


    def simulate_atk_collect_stats(self):
        raise NotImplementedError






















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


#e = Enemy(unit_info_generator("Super Saiyan Gogeta","Scattered Reflection of Overflowing Fighting Spirit"),
#    {"hp": 50000000,"attack":770000,
#     "defense":550000,
#     "damage_reduction":70,
#     "number_of_attacks":11},
#          {"damage":2310000,
#           "percentage":22.22,
#           "number_of_super_attacks":2,
#           "cooldown":5,
#           "raises":(30,0),
#           "type":"Other"}
#          )




def train():
    import time
    agent = Agent()
    global e
    # Linear exploration settings
    epsilon_start = 0.95
    epsilon_final = 0.2
    num_episodes = 200_000
    training = True
    agent.epsilon = epsilon_start

    # Precompute decay per episode
    epsilon_decay_per_episode = (epsilon_start - epsilon_final) / num_episodes

    start = time.perf_counter()

    unit_data = object_from_dict(database.get_unit("U-000040"))

    for i in range(1, num_episodes + 1):
        unit = copy.deepcopy(unit_data)
        s = Simulation([unit], e, agent)
        s.training = training
        s.simulate_single_char()

        # Linear decay epsilon
        agent.epsilon = max(epsilon_final, agent.epsilon - epsilon_decay_per_episode)

        if i % 10_000 == 0:
            print("save_checkpoint")
            agent.save_policy()

        if i % 2_000 == 0:
            elapsed = time.perf_counter() - start
            avg = elapsed / i
            eta = avg * (num_episodes - i)

            elapsed_str = seconds_to_denominations(elapsed)
            eta_str = seconds_to_denominations(eta)
            print(
                f"Ep {i}/{num_episodes} | "
                f"Elapsed: {elapsed_str} | "
                f"ETA: {eta_str} | "
                f"Epsilon: {agent.epsilon:.5f}"
            )


    agent.save_policy()



