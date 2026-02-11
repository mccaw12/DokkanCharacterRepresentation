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
        T = len(self.trajectory)
        t = T

        for state, action, reward in reversed(self.trajectory):

            G = reward + self.gamma * G
            G_norm = G / t
            t -= 1


            if (state, action) in seen:
                continue
            seen.append((state, action))

            old_reward = self.Q.get((state, action), 0.0)
            self.Q[(state, action)] = old_reward + self.alpha * (G_norm - old_reward)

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