import io
import textwrap
from typing import TYPE_CHECKING, List, Optional, Sequence

import matplotlib.image as mpimg
import matplotlib.pyplot as plt
from graphviz import Digraph

if TYPE_CHECKING:
    from model import MDP


class Visualization:
    """Graphical representation of an MDP with graphviz and matplotlib"""

    def __init__(self, mdp: "MDP"):
        self.mdp = mdp

    def to_graphviz(self, current: Optional[str] = None, visited: Sequence[str] = ()) -> Digraph:
        """Build a graphviz Digraph of the MDP.

        States are circles, actions are small black dots between a state and its
        targets ('N' transitions go straight to the targets). Weights are
        normalised to probabilities. `current` is filled in red and `visited`
        states are filled in light blue (used to follow a simulation).
        """
        g = Digraph('MDP', graph_attr={'rankdir': 'LR'}, node_attr={'shape': 'circle'})
        for s in self.mdp.states or []:
            if s == current:
                g.node(s, style='filled', fillcolor='tomato')
            elif s in visited:
                g.node(s, style='filled', fillcolor='lightblue')
            else:
                g.node(s)
        for state, actions in self.mdp.transitions.items():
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

    def draw(self, path: Optional[str] = None) -> None:
        """Represent the MDP defined by the grammar. Saves a PNG at `path`
        (without extension) if given, otherwise opens it in the system viewer."""
        g = self.to_graphviz()
        if path:
            g.render(path, format='png', cleanup=True)
        else:
            g.view(cleanup=True)

    def show_simulation(self, simulated: List[str]) -> None:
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

    def keep_window_open(self) -> None:
        """Block until the user closes the simulation window."""
        print('Close the window to exit.')
        plt.ioff()
        plt.show()
