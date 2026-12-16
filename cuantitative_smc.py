import math
from typing import Set

from formal_mc_verification import check_markov_chain
from model import MDP

def sample_run(end_set:Set[str],S0:Set[str],initial_state:str,model:MDP,max_trials:int|None=None):
    """
    Returns 1 if we arrive to a end set (target state) or 0 if not
    """
    state = initial_state
    iterations = 0
    while state not in end_set:
        if state in S0:
            return 0
        if max_trials is not None and iterations >= max_trials:
            return 0
        state = model.simulate_state(model.transitions[state]['N'])
        iterations+=1
    return 1



def calculate_monte_carlo(N,end_set,S0,initial_state,model,max_trials=None,):
    total = 0
    for _ in range(N):
        total += sample_run(end_set,S0,initial_state,model,max_trials)
    return total / N

def get_N(precision,error_rate):
    return ((math.log(2)-math.log(error_rate))/(2*precision**2))

def smc_reach(error_rate:float,precision:float,target_states:list,model:MDP,max_trials:int|None=None):
    """Estimates the probability of reaching target_states from the initial state"""
    check_markov_chain(model)
    S1, S0, _ = model.get_states_of_interest(target_states)
    N = int(get_N(precision,error_rate))+1
    return calculate_monte_carlo(N,S1,S0,model.initial_state,model,max_trials)
