import random
from Graph import Graph
from Algorithns import (
    smallestEnergyAndLowestWeight, greedyHeuristic,
    bruteForce, maximize_reward, show_steps
)

TRIALS = 200
MIN_NODES = 4
MAX_NODES = 8
ENERGY = 13
WEIGHT = 13
START = 0

# Comment out algorithms you don't want to test.
ALGORITHMS = {
    'Greedy': lambda g: smallestEnergyAndLowestWeight(ENERGY, WEIGHT, g, START),
    'Heuristic': lambda g: greedyHeuristic(ENERGY, WEIGHT, g, START),
    'Brute force': lambda g: bruteForce(ENERGY, WEIGHT, g, START, None, g.nodes),
    'DP': lambda g: maximize_reward(g, [v.weight for v in g.nodes],
                                    [v.value for v in g.nodes], START, WEIGHT, ENERGY),
}

random.seed(42)

for n in range(MIN_NODES, MAX_NODES + 1):
    rewards = {name: 0 for name in ALGORITHMS}
    steps = {name: 0 for name in ALGORITHMS}
    invalid = {name: 0 for name in ALGORITHMS}

    for _ in range(TRIALS):
        graph = Graph()
        graph.generateRandomGraph(n)

        for name, algorithm in ALGORITHMS.items():
            route, collected = algorithm(graph)
            steps[name] += show_steps()

            route = [v if isinstance(v, int) else graph.nodes.index(v) for v in route]
            if name == 'Greedy' and route[-1] != START:
                route.append(START)

            weight = sum(graph.nodes[i].weight for i in collected)
            energy = sum(graph.adj_matrix[a][b] for a, b in zip(route, route[1:]))

            if weight <= WEIGHT and energy <= ENERGY:
                rewards[name] += sum(graph.nodes[i].value for i in collected)
            else:
                invalid[name] += 1

    print(f'\n{n} nodes ({TRIALS} graphs)')
    optimal = rewards.get('DP', rewards.get('Brute force', 0))

    print(f'{"Algorithm":<15} {"Avg reward":>12} {"Avg steps":>15} {"Invalid":>10} {"% Optimal":>12}')

    for name in ALGORITHMS:
        percent = f'{100 * rewards[name] / optimal:.2f}%' if optimal else 'N/A'

        print(f'{name:<15} '
            f'{rewards[name] / TRIALS:>12.2f} '
            f'{steps[name] / TRIALS:>15.2f} '
            f'{invalid[name]:>10} '
            f'{percent:>12}')
