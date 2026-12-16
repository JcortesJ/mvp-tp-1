import math
import warnings
from typing import Dict, List, Optional, Set, Tuple

import numpy as np

from model import MDP


def check_markov_chain(mdp: MDP) -> None:
    """Checks if the model is a Markov chain, if it has any action different from N then it is"""
    no_action = [s for s, actions in mdp.transitions.items() if "N" in actions]
    with_action = [s for s, actions in mdp.transitions.items() if "N" not in actions]
    if not with_action:
        return
    if not no_action:
        raise ValueError(f"The model is an MDP (states with actions: {with_action}).")
    raise ValueError(
        f"The model mixes states without actions {no_action} and states with actions {with_action}, it is not a Markov chain"
    )


def build_A_b(mdp: MDP, S1: Set[str], S_q: List[str]) -> Tuple[np.ndarray, np.ndarray]:
    """Return the matrix A (probabilities between the states of S_q) and
    the vector b (probability of going from each state of S_q to S1 in one step)"""
    index = {s: i for i, s in enumerate(S_q)}
    A = np.zeros((len(S_q), len(S_q)))
    b = np.zeros(len(S_q))
    for s in S_q:
        targets = mdp.transitions[s]["N"]
        total = sum(targets.values())
        for t, w in targets.items():
            if t in index:
                A[index[s], index[t]] = w / total
            elif t in S1:
                b[index[s]] += w / total
    return A, b


def all_states(
    mdp: MDP, S1: Set[str], S_q: List[str], x: np.ndarray
) -> Dict[str, float]:
    """Return {state: probability} with 1 in S1, 0 in S0 and the values of x in S_q"""
    probabilities = {s: 1.0 if s in S1 else 0.0 for s in mdp.states}
    probabilities.update({s: float(p) for s, p in zip(S_q, x)})
    return probabilities


def reach_linear(mdp: MDP, targets: List[str]) -> Dict[str, float]:
    """Return the probability of reaching targets from each state, solving (I - A)x = b"""
    check_markov_chain(mdp)
    S1, S0, S_q = mdp.get_states_of_interest(targets)
    A, b = build_A_b(mdp, S1, S_q)
    x = np.linalg.solve(np.eye(len(S_q)) - A, b)
    return all_states(mdp, S1, S_q, x)


def reach_iterative(
    mdp: MDP,
    targets: List[str],
    n: Optional[int] = None,
    eps: float = 1e-10,
    max_iter: int = 10_000,
) -> Tuple[Dict[str, float], List[Dict[str, float]]]:
    """Return the probability of reaching targets from each state, iterating x = Ax + b from x = 0,
    and the history of the iterations. With n, stop after n steps (reach targets in at most n steps)
    """
    check_markov_chain(mdp)
    S1, S0, S_q = mdp.get_states_of_interest(targets)
    A, b = build_A_b(mdp, S1, S_q)
    x = np.zeros(len(S_q))
    history = [all_states(mdp, S1, S_q, x)]
    for _ in range(max_iter if n is None else n):
        new_x = A @ x + b
        change = np.max(np.abs(new_x - x), initial=0)
        x = new_x
        history.append(all_states(mdp, S1, S_q, x))
        if n is None and change < eps:
            break
    else:
        if n is None:
            warnings.warn(f"No convergence after {max_iter} iterations")
    return history[-1], history


def expected_reward(mdp: MDP, targets: List[str]) -> Dict[str, float]:
    """Return the expected reward until reaching targets from each state, solving (I - A)x = rew,
    0 in targets and math.inf if the probability of reaching them is < 1"""
    if not mdp.has_reward:
        raise ValueError("The model does not declare rewards")
    probabilities = reach_linear(mdp, targets)
    S1 = set(targets)
    R = [s for s in mdp.states if s not in S1 and probabilities[s] > 1 - 1e-12]
    A, _ = build_A_b(mdp, S1, R)
    rew = np.array([mdp.states[s] for s in R], dtype=float)
    x = np.linalg.solve(np.eye(len(R)) - A, rew)
    result = {s: 0.0 if s in S1 else math.inf for s in mdp.states}
    result.update({s: float(v) for s, v in zip(R, x)})
    return result
