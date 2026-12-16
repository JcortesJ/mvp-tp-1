from typing import Dict, List, Optional

from cuantitative_smc import get_N, smc_reach
from formal_mc_verification import expected_reward, reach_iterative, reach_linear
from graphics import Visualization
from model import MDP


def ask_targets(mdp: MDP) -> List[str]:
    """Ask for the target states (comma separated) until they all exist"""
    while True:
        answer = input(f"Target states, comma separated {list(mdp.states)}: ")
        targets = [t.strip() for t in answer.split(",") if t.strip()]
        unknown = [t for t in targets if t not in mdp.states]
        if targets and not unknown:
            return targets
        print(f"Unknown states: {unknown}" if unknown else "No states given")


def ask_steps() -> Optional[int]:
    """Ask for the maximum number of steps n, None if empty"""
    answer = input("Maximum number of steps n (empty = no limit): ").strip()
    return int(answer) if answer else None


def print_table(values: Dict[str, float], title: str) -> None:
    print(f"\n{'State':<10}{title}")
    for s, v in values.items():
        print(f"{s:<10}{v:.6f}")
    print()


def simulate(mdp: MDP) -> None:
    mdp.reward = 0
    mdp.simulate(show=True)


def draw(mdp: MDP) -> None:
    Visualization(mdp).draw()


def reachability(mdp: MDP) -> None:
    """P(◇B) solving the linear system, or P(◇≤n B) iterating n times"""
    targets = ask_targets(mdp)
    n = ask_steps()
    if n is None:
        print_table(reach_linear(mdp, targets), "P(◇B)")
    else:
        print_table(reach_iterative(mdp, targets, n)[0], f"P(◇≤{n} B)")


def reward(mdp: MDP) -> None:
    print_table(expected_reward(mdp, ask_targets(mdp)), "ExpRew(◇B)")


def smc(mdp: MDP) -> None:
    """Estimate P(◇B) or P(◇≤n B) from the initial state with Monte Carlo"""
    targets = ask_targets(mdp)
    n = ask_steps()
    precision = float(input("Precision ε (e.g. 0.01): "))
    error_rate = float(input("Error rate δ (e.g. 0.05): "))
    N = int(get_N(precision, error_rate)) + 1
    p = smc_reach(error_rate, precision, targets, mdp, n)
    print(f"\nP({mdp.initial_state} ⊨ ◇B) ≈ {p:.6f} ± {precision} with {N} simulations\n")


def pmax(mdp: MDP) -> None:
    target = input(f"Target state {list(mdp.states)}: ").strip()
    print_table(mdp.P_max(target), "Pmax(◇B)")


OPTIONS = {
    "1": ("Simulate", simulate),
    "2": ("Draw the model", draw),
    "3": ("Reachability (MC)", reachability),
    "4": ("Expected reward (MC)", reward),
    "5": ("Statistical model checking (MC)", smc),
    "6": ("Pmax (MDP)", pmax),
}


def run_menu(mdp: MDP) -> None:
    """Interactive menu, loops until the user exits"""
    while True:
        for key, (name, _) in OPTIONS.items():
            print(f"{key}) {name}")
        print("0) Exit")
        choice = input("> ").strip()
        if choice == "0":
            return
        if choice not in OPTIONS:
            print("Invalid option")
            continue
        try:
            OPTIONS[choice][1](mdp)
        except (ValueError, KeyError, RuntimeError) as e:
            print(f"Error: {e}\n")
