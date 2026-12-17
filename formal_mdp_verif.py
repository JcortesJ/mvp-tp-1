import numpy as np


def reverse_transitions(transitions):
    """Invert the transitions: {target: {source: {action: weight}}}.
    The direct predecessors of t are reverse.get(t, {}).keys()."""
    reverse = {}

    for source, actions in transitions.items():
        for action, destinations in actions.items():
            for dest, w in destinations.items():

                if w > 0:
                    reverse.setdefault(dest, {})
                    reverse[dest].setdefault(source, {})
                    reverse[dest][source][action] = w

    return reverse




def s_i(state, transitions):
    reverse = reverse_transitions(transitions)
    s_i = set()

    def dfs(current):
        if current in s_i:
            return

        s_i.add(current)

        for predecessor in reverse.get(current, {}):
            dfs(predecessor)

    dfs(state)

    return s_i

def s_0(state, states):
    return states - s_i(state, states)

def action_successors(state, action, transitions):
    return {
        dest
        for dest, w in transitions[state][action].items()
        if w > 0
    }


def s_1(state, states, transitions):
    candidates = s_i(state, states)
    reverse = reverse_transitions(transitions)

    def dfs(current):
        if current in s_1:
            return

        s_1.add(current)

        for predecessor, way in reverse.get(current, {}).items():

            if predecessor not in candidates:
                continue

            for action, w in way.items():

                successors = action_successors(
                    predecessor, action, transitions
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


def partition_max(state, states, transitions):
    si = s_i(state, transitions)

    s0 = s_0(state, states)
    s1 = s_1(state, states, transitions)
    s_unknown = si - s1

    return s0, s1, s_unknown


def build_pmax_system(state, states, transitions):

    s_0, s_1, s_unknown = partition_max(state, states, transitions)

    states = list(states)

    index = {
        s: i for i, s in enumerate(states)
    }

    n = len(states)

    k = sum(
        len(actions)
        for actions in transitions.values()
    )

    A = np.zeros((k + 2*n, n))
    b = np.zeros(k + 2*n)

    i = 0

    for s, actions in transitions.items():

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
