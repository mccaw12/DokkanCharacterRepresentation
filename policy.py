
class Policy:
    class Policy:
        def __init__(self, path, alpha=0.1, gamma=0.9):
            self.path = path
            self.alpha = alpha
            self.gamma = gamma
            #self.q = self._load()

    def score(self, state, available_actions):
        """
        Return Q-values for available actions in this state.
        Does not choose an action.
        """
        raise NotImplementedError

    def update(self, state, action, reward, next_state=None):
        """
        Update Q(s, a) based on observed reward (and optional next_state).
        """
        raise NotImplementedError

    def save(self):
        """Persist policy to JSON."""
        raise NotImplementedError
