import io
import random
from ast import List

import matplotlib.image as mpimg
import matplotlib.pyplot as plt
from graphviz import Digraph


class MDP:
    def __init__(self):
        self.states = {}
        self.actions = None
        self.initial_state = None
        self.initial_distribution = None
        self.transitions = {}
        self.reward = 0

    @property
    def has_reward(self):
        return any(reward is not None for reward in self.states.values())

    def set_initial_state(self, initial_state):
        self.initial_state = initial_state

    def set_initial_distribution(self, initial_distribution):
        self.initial_distribution = initial_distribution

    def set_states(self, states, rewards = None):

        values = [None for _ in range(len(states))] if not rewards else rewards
        self.states = dict(zip(states, values))
        self.initial_state = states[0]

    def set_actions(self, actions):
        self.actions = actions

    def update_rewards(self, ids, weights):
        if len(ids) != len(weights):
            raise ValueError("ids and weights lengths do not correspond")
        for i in range(len(ids)):
            self.states[ids[i]] = weights[i]



    def add_transition(self, state1:str, states:List, weights:List, action:str):
        """Add a transition using a defined action from a source state to a set of states

        transition = {
            state: {
                action: str,
                poids: int
                }
            }
        """
        existing_actions = self.transitions.get(state1,{}).keys()
        # check if the new action violates any rule
        if action != 'N' and 'N' in existing_actions:
            raise ValueError(f'States without actions cannot receive an action {list(existing_actions)} != {action}')
        elif action == 'N' and 'N' not in existing_actions and len(existing_actions)>0:
            raise ValueError(f'States with defined actions cannot have a transition without actions {list(existing_actions)} != {action}')
        # if not we can add the action and its transitions
        else:
            final_transitions = {}
            for state,weight in zip(states,weights):
                final_transitions[state] = weight
            existing = self.transitions.get(state1,{}).get(action,{})
            final_transitions = existing | final_transitions
            self.transitions[state1] = self.transitions.get(state1,{}) | {action:final_transitions}

    def simulate_state(self,state_tree:dict,):
        """Simulates a transition using a defined action and evaluating a probability in the prefered action"""
        if not state_tree:
            return None
        total_weight = sum(list(state_tree.values()))
        choice = random.random() * total_weight
        acc = 0
        for state,weight in state_tree.items():
            acc += weight
            if choice < acc:
                return state

    def choose_action(self,state_tree,state):
        current_state = None
        if 'N' in state_tree.keys():
            print(f'State: {state} simulating with no action.\n')
            current_state = self.simulate_state(state_tree['N'])
        else:
            action = input(f'State {state}, please select an action: {list(state_tree.keys())}\n')
            current_state = self.simulate_state(state_tree.get(action,{}))
        return current_state

    def continue_simulation(self,simulated):
        print(f'Simulated states are: {simulated}.')
        if self.has_reward:
            print(f'the current reward is {self.reward}')
        decision = input('Do you whish to continue? Y/N\n')

        if decision.capitalize() == 'Y':
            return True
        return False


    def simulate(self, show=True):
        if not self.initial_state:
            raise ValueError('No initial state detected, please review your mdp definition')
        continue_sim = True
        print(f'Starting simulation, Initial state: {self.initial_state}')
        if self.has_reward:
            print(f'the current reward is {self.reward}')
        simulated_states = [self.initial_state]
        if show:
            self.show_simulation(simulated_states)
        state_tree = self.transitions.get(self.initial_state,{})
        current_state = self.initial_state

        while continue_sim and state_tree:
            next_state = self.choose_action(state_tree,current_state)
            if not next_state:
                break
            if self.has_reward:
                self.reward += self.states[current_state]
            current_state = next_state
            simulated_states.append(current_state)
            if show:
                self.show_simulation(simulated_states)
            state_tree = self.transitions.get(current_state,{})
            continue_sim = self.continue_simulation(simulated_states)

        if show:
            import matplotlib.pyplot as plt
            plt.show(block=True)
        return simulated_states


    def reverse_transitions(self):
        reverse = {}

        for source, dest in self.transitions.items():
            for state, way in dest.items():
                for action, w in way.items():
                    reverse.setdefault(state, {})
                    reverse[state].setdefault(source, {})
                    reverse[state][source][action] = w

        return reverse

    def s_i(self, state):
        reverse = self.reverse_transitions()
        s_i = set()

        def dfs(current):
            if current in s_i:
                return

            s_i.add(current)

            for predecessor in reverse.get(current, {}):
                dfs(predecessor)

        s_i = dfs(state)
        return s_i

    def s_0(self, state):
        s_0 = set()
        s_i = self.s_i(state)
        for s in self.states:
            if s not in s_i:
                s_0.add(s)
        return s_0

    def action_successors(self, state, action):
        successors = set()

        for dest, actions in self.transitions[state].items():
            if action in actions and actions[action] > 0:
                successors.add(dest)

        return successors


    def s_1(self, state):
        candidates = self.s_i(state)

        reverse = self.reverse_transitions()

        def dfs(state):
            if state in s_1:
                return
            s_1.add(state)

            for predecessor, way in reverse.get(state, {}).items():
                if predecessor not in candidates:
                    continue
                for action, w in way.items():
                    successors = self.action_successors(predecessor, action)

                    if successors.issubset(candidates):
                        dfs(predecessor)
                        break

        while True:
            s_1 = set()
            dfs(state)
            if s_1 == candidates: break

            candidates = s_1

















    def to_graphviz(self, current=None, visited=()):
        """Build a graphviz Digraph of the MDP.

        States are circles, actions are small black dots between a state and its
        targets ('N' transitions go straight to the targets). Weights are
        normalised to probabilities. `current` is filled in red and `visited`
        states are filled in light blue (used to follow a simulation).
        """
        g = Digraph('MDP', graph_attr={'rankdir': 'LR'}, node_attr={'shape': 'circle'})
        for s in self.states or []:
            if s == current:
                g.node(s, style='filled', fillcolor='tomato')
            elif s in visited:
                g.node(s, style='filled', fillcolor='lightblue')
            else:
                g.node(s)
        for state, actions in self.transitions.items():
            for action, targets in actions.items():
                total = sum(targets.values())
                if action == 'N':
                    src = state
                else:
                    src = f'{state}_{action}'
                    g.node(src, label='', shape='point', width='0.12')
                    g.edge(state, src, label=action)
                for target, weight in targets.items():
                    g.edge(src, target, label=f'{weight / total:.2g}')
        return g

    def draw(self, path=None):
        """Represent the MDP defined by the grammar. Saves a PNG at `path`
        (without extension) if given, otherwise opens it in the system viewer."""
        g = self.to_graphviz()
        if path:
            g.render(path, format='png', cleanup=True)
        else:
            g.view(cleanup=True)

    def show_simulation(self, simulated):
        """Show the MDP in a matplotlib window with the simulated path highlighted
        (last state in red, previous ones in blue). Non-blocking: reuses the same
        window on every call, so it can be called after each simulation step."""
        png = self.to_graphviz(simulated[-1], simulated[:-1]).pipe(format='png')
        img = mpimg.imread(io.BytesIO(png), format='png')
        plt.ion()
        plt.figure('MDP simulation', figsize=(9, 6))
        plt.clf()
        plt.imshow(img)
        plt.axis('off')
        plt.title(' → '.join(simulated))
        plt.show(block=False)
        plt.pause(0.1)

    def __str__(self):
        return f"States: {self.states}\nActions: {self.actions}\nInitial State: {self.initial_state}\nInitial Distribution: {self.initial_distribution}\nTransitions: \n"
