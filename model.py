import io
import random
import textwrap
from typing import List

import matplotlib.image as mpimg
import matplotlib.pyplot as plt
import numpy as np
from graphviz import Digraph
from scipy.optimize import linprog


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
        return simulated_states

    def keep_window_open(self):
        """Block until the user closes the simulation window."""
        print('Close the window to exit.')
        plt.ioff()
        plt.show()

    def reverse_transitions(self):
        """Invert the transitions: {target: {source: {action: weight}}}.
        The direct predecessors of t are reverse.get(t, {}).keys()."""
        reverse = {}

        for source, actions in self.transitions.items():
            for action, destinations in actions.items():
                for dest, w in destinations.items():

                    if w > 0:
                        reverse.setdefault(dest, {})
                        reverse[dest].setdefault(source, {})
                        reverse[dest][source][action] = w

        return reverse

    def get_states_of_interest(self, targets):
        """Return the states S1, S0 and S_q"""
        unknown = set(targets) - self.states.keys()
        if unknown:
            raise ValueError(f'Unknown states: {sorted(unknown)}')
        reach = set().union(*(self.s_i(t) for t in targets))
        S1 = set(targets)
        S0 = set(self.states) - reach
        S_q = [s for s in self.states if s in reach and s not in S1]
        return S1, S0, S_q

    def s_i(self, state):
        reverse = self.reverse_transitions()
        s_i = set()

        def dfs(current):
            if current in s_i:
                return

            s_i.add(current)

            for predecessor in reverse.get(current, {}):
                dfs(predecessor)

        dfs(state)

        return s_i

    def s_0(self, state):
        s_0 = set()
        s_i = self.s_i(state)
        for s in self.states:
            if s not in s_i:
                s_0.add(s)
        return s_0

    def action_successors(self, state, action):
        return {
            dest
            for dest, w in self.transitions[state][action].items()
            if w > 0
        }


    def s_1(self, state):
        candidates = self.s_i(state)
        reverse = self.reverse_transitions()

        def dfs(current):
            if current in s_1:
                return

            s_1.add(current)

            for predecessor, way in reverse.get(current, {}).items():

                if predecessor not in candidates:
                    continue

                for action, w in way.items():

                    successors = self.action_successors(
                        predecessor, action
                    )

                    if successors.issubset(candidates):
                        dfs(predecessor)
                        break

        while True:
            s_1 = set()

            dfs(state)

            if s_1 == candidates:
                return s_1

            candidates = s_1


    def partition_max(self, state):
        s_i = self.s_i(state)

        s_0 = set(self.states) - s_i
        s_1 = self.s_1(state)
        s_unknown = s_i - s_1

        return s_0, s_1, s_unknown


    def build_pmax_system(self, state):

        s_0, s_1, s_unknown = self.partition_max(state)

        states = list(self.states)

        index = {
            s: i for i, s in enumerate(states)
        }

        n = len(states)

        k = sum(
            len(actions)
            for actions in self.transitions.values()
        )

        A = np.zeros((k + 2*n, n))
        b = np.zeros(k + 2*n)

        i = 0

        for s, actions in self.transitions.items():

            for action, destinations in actions.items():

                A[i, index[s]] = 1

                total = sum(destinations.values())

                if total <= 0 or any(w < 0 for w in destinations.values()):
                    raise ValueError(f"Invalid weights: {s}, {action}")

                for dest, w in destinations.items():

                    probability = w / total

                    if dest in s_unknown:
                        A[i, index[dest]] -= probability

                    elif dest in s_1:
                        b[i] += probability

                i += 1

        for s in states:

            A[i, index[s]] = 1
            A[i+1, index[s]] = -1

            b[i] = 1 if s in s_1 else 0
            b[i+1] = 0 if s in s_0 else -1

            i += 2

        return A, b, states


    def P_max(self, state):

        A, b, states = self.build_pmax_system(state)

        result = linprog(
            c=np.ones(len(states)),
            A_ub=-A,
            b_ub=-b,
            bounds=(None, None),
            method="highs"
        )

        if not result.success:
            raise RuntimeError(result.message)

        return dict(zip(states, result.x))

    def P_min(self, state):

        A, b, states = self.build_pmax_system(state)

        result = linprog(
            c=np.ones(len(states)),
            A_ub=A,
            b_ub=b,
            bounds=(None, None),
            method="highs"
        )

        if not result.success:
            raise RuntimeError(result.message)

        return dict(zip(states, result.x))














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
        fig = plt.figure('MDP simulation', figsize=(9, 6))
        plt.clf()
        plt.imshow(img)
        plt.axis('off')
        trace = textwrap.fill(' → '.join(simulated), width=40)
        fig.text(0.01, 0.99, f'Trace\n{trace}', ha='left', va='top',
                 family='monospace', fontsize=9,
                 bbox=dict(boxstyle='round', facecolor='white', edgecolor='gray'))
        plt.show(block=False)
        plt.pause(0.1)

    def __str__(self):
        return f"States: {self.states}\nActions: {self.actions}\nInitial State: {self.initial_state}\nInitial Distribution: {self.initial_distribution}\nTransitions: \n"
