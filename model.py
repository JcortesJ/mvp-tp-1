import random
import math
import numpy as np
from scipy.optimize import linprog

from formal_mdp_verif import build_pmax_system, s_i
from graphics import Visualization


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

    @property
    def is_mdp(self):
        for actions in self.transitions.values():
            for action in actions:
                if action != 'N': return True
        return False

    def set_initial_state(self, initial_state):
        self.initial_state = initial_state

    def set_initial_distribution(self, initial_distribution):
        self.initial_distribution = initial_distribution

    def set_states(self, states, rewards=None):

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



    def add_transition(self, state1:str, states:list, weights:list, action:str):
        """Add a transition using a defined action from a source state to a set of states
        It may sound complex but this is the way we store transitions in our code, it includes states, actions and transitions
        transitions = {
            state: {
                action (may be N if it is a M.C): {
                    state : {
                        weight
                    },
                    ...
                },
                ...
            }
        """
        existing_actions = self.transitions.get(state1, {}).keys()
        # check if the new action violates any rule
        if action != "N" and "N" in existing_actions:
            raise ValueError(
                f"States without actions cannot receive an action {list(existing_actions)} != {action}"
            )
        elif (
            action == "N" and "N" not in existing_actions and len(existing_actions) > 0
        ):
            raise ValueError(
                f"States with defined actions cannot have a transition without actions {list(existing_actions)} != {action}"
            )
        # if not we can add the action and its transitions
        else:
            final_transitions = {}
            for state, weight in zip(states, weights):
                final_transitions[state] = weight
            existing = self.transitions.get(state1, {}).get(action, {})
            final_transitions = existing | final_transitions
            self.transitions[state1] = self.transitions.get(state1, {}) | {
                action: final_transitions
            }

    def simulate_state(
        self,
        state_tree: dict,
    ):
        """Simulates a transition using a defined action and evaluating a probability in the prefered action"""
        if not state_tree:
            return None
        total_weight = sum(list(state_tree.values()))
        choice = random.random() * total_weight
        acc = 0
        for state, weight in state_tree.items():
            acc += weight
            if choice < acc:
                return state

    def choose_action(self, state_tree, state):
        current_state = None
        if "N" in state_tree.keys():
            print(f"State: {state} simulating with no action.\n")
            current_state = self.simulate_state(state_tree["N"])
        else:
            action = input(
                f"State {state}, please select an action: {list(state_tree.keys())}\n"
            )
            current_state = self.simulate_state(state_tree.get(action, {}))
        return current_state

    def continue_simulation(self, simulated):
        print(f"Simulated states are: {simulated}.")
        if self.has_reward:
            print(f"the current reward is {self.reward}")
        decision = input("Do you whish to continue? Y/N\n")

        return decision.capitalize() == 'Y'

    def simulate(self, show=True):
        if not self.initial_state:
            raise ValueError(
                "No initial state detected, please review your mdp definition"
            )
        continue_sim = True
        print(f"Starting simulation, Initial state: {self.initial_state}")
        if self.has_reward:
            print(f"the current reward is {self.reward}")
        simulated_states = [self.initial_state]
        visualization = Visualization(self)
        if show:
            visualization.show_simulation(simulated_states)
        state_tree = self.transitions.get(self.initial_state, {})
        current_state = self.initial_state

        while continue_sim and state_tree:
            next_state = self.choose_action(state_tree, current_state)
            if not next_state:
                break
            reward = self.states[current_state]
            if reward is not None:
                self.reward += reward
            current_state = next_state
            simulated_states.append(current_state)
            if show:
                visualization.show_simulation(simulated_states)
            state_tree = self.transitions.get(current_state, {})
            continue_sim = self.continue_simulation(simulated_states)
        return simulated_states


    def get_states_of_interest(self, targets):
        """Return the states S1, S0 and S_q"""
        unknown = set(targets) - self.states.keys()
        if unknown:
            raise ValueError(f'Unknown states: {sorted(unknown)}')
        reach = set().union(*(s_i(t, self.transitions) for t in targets))
        S1 = set(targets)
        S0 = set(self.states) - reach
        S_q = [s for s in self.states if s in reach and s not in S1]
        return S1, S0, S_q


    def P_max(self, state):

        A, b, states = build_pmax_system(state, self.states, self.transitions)

        result = linprog(
            c=np.ones(len(states)),
            A_ub=-A,
            b_ub=-b,
            bounds=(None, None),
            method="highs",
        )

        if not result.success:
            raise RuntimeError(result.message)

        return dict(zip(states, result.x))

    def P_min(self, state):

        A, b, states = build_pmax_system(state, self.states, self.transitions)

        result = linprog(
            c=np.ones(len(states)), A_ub=A, b_ub=b, bounds=(None, None), method="highs"
        )

        if not result.success:
            raise RuntimeError(result.message)

        return dict(zip(states, result.x))



    def simulate_k(self, k):
        if self.is_mdp:
            raise ValueError("not a markov chain")
        curr = self.initial_state
        for _ in range(k):
            curr = self.simulate_state(self.transitions[curr]['N'])
        return curr


    def smc(self, state, m, eps, delt):
        N = int((math.log(2)-math.log(delt))//(4*eps**2))

        cnt = 0
        for _ in range(N):
            x = self.simulate_k(m)
            if x==state: cnt+=1
        return cnt/N

    def sprt(self, state, k, alpha, beta, eps, theta):
        A = (1-beta)/alpha
        B = beta/(1-alpha)
        gamma1 = theta-eps
        gamma0 = theta+eps
        Rm = 1

        while True:# on pourra faire en mm temps du monte carlo, si le sprt ne converge pas avant le N iterations on renvoie la valeur donnee par monte carlo
            x = self.simulate_k(k)
            if x==state:
                Rm*=gamma1/gamma0
            else:
                Rm*=(1-gamma1)/(1-gamma0)
            if Rm<=B: return True
            if Rm>=A: return False

    def __str__(self):
        return f"States: {self.states}\nActions: {self.actions}\nInitial State: {self.initial_state}\nInitial Distribution: {self.initial_distribution}\nTransitions: \n"
