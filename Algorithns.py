from Graph import *

step = 0
## This file shows the greedy algroithm used to determine the best path for the graph

##This strategy is a greedy one, we check for every neighbor of the current node and pick the one with the most value and lowest energy cost if there's a tie
## We stop when we either run out of enough energy to go back or if we're full on weight
## While iterating through the unvisted nodes, it iterates through every edge, so the time complexity is O(n^2) assumably
def smallestEnergyAndLowestWeight(energy_budget : int, weight_budget : int ,graph : Graph, start_idx : int):
    global step
    step = 0
    ## Mostly Set up
    unvisited_nodes : list[PickupNode] = graph.nodes.copy()

    energy_budget = energy_budget / 2 ## If our energy remaining is less than half of the energy budget, there is no garuantee we can make it to the start
    current_node_idx : int = start_idx
    weight_budget -= graph.nodes[start_idx].weight
    visited_nodes = [graph.nodes[start_idx]] ## This will be in order on when they're visited
    unvisited_nodes.remove(graph.nodes[start_idx])

    ##While there are still unvisited nodes
    while len(unvisited_nodes) > 0:
        node_to_add : PickupNode
        smallest_energy : int = 99999
        highest_value : int = 0
        ##Check every edge for the current visited node
        for node in unvisited_nodes:
            idx = graph.nodes.index(node)
            energy = graph.adj_matrix[current_node_idx][idx]
            weight = node.weight
            value = node.value

            ##if we can't go to the node, skip
            if energy_budget - energy < 0 or weight_budget - weight < 0:
                continue

            ## If the weight + energy combo is the smallest, this will be the next visited node
            if value > highest_value or (value == highest_value and energy < smallest_energy):
                smallest_energy = energy
                highest_value = value
                node_to_add = node

            ## we have two conditionals
            step += 2
                

        ## If we can afford to, travel to the next visited node
        if energy_budget - smallest_energy >= 0 and weight_budget - node_to_add.weight >= 0:
            current_node_idx = graph.nodes.index(node_to_add)
            visited_nodes.append(node_to_add)
            unvisited_nodes.remove(node_to_add)
            energy_budget -= smallest_energy
            weight_budget -= node_to_add.weight
        ##If we cannot afford to go to the node, our journy is done
        else: 
            break

        ## we have one conditionals
        step += 1
    
    return visited_nodes


# ## This algorithm is a brute force method, where it checks every possible cycle and returns the best one
# def bruteForce(energy_budget : int, weight_budget : int ,graph : Graph, start_idx : int, prev_node : PickupNode, unvisitedNodes : list[PickupNode])-> list[PickupNode]:
#     global step 
#     unvisited: list[PickupNode] = unvisitedNodes.copy()
#     if prev_node is None:
#         step = 0
#         start_node : PickupNode = graph.nodes[start_idx]
#         remaining_weight_budget = weight_budget - start_node.weight
#         unvisited.remove(start_node)
#         path = [start_node]
#         path.extend(bruteForce(energy_budget, remaining_weight_budget, graph, start_idx, start_node, unvisited))
#         path.append(start_node)
#         return path
#     else:
#         smallest_cost = float('inf')
#         highest_value = 0
#         best_path = []

#         for node in unvisited:
            
#             remaining_energy_budget = energy_budget - graph.get_edge_cost(node, prev_node)
#             remaining_weight_budget = weight_budget - node.weight
#             step += 1
#             if graph.get_edge_cost(node, graph.nodes[start_idx]) > remaining_energy_budget: ## If you can't get to the start node, not a cycle path
#                 continue
#             step += 1
#             if remaining_weight_budget < 0: ## if choosing this node makes us overwieght, bad path
#                 continue
#             step += 1
#             if remaining_energy_budget < 0: ## If we run out of energy, bad path, i dont think we need to check this?
#                 continue
#             remaining = unvisited.copy()
#             remaining.remove(node)
#             path = [node]
#             path.extend(bruteForce(remaining_energy_budget, remaining_weight_budget, graph, start_idx, node, remaining))
#             tol_val = total_value(path)
#             path_cost = total_cost(
#                 graph, [prev_node] + path + [graph.nodes[start_idx]]
#             )

#             step += len(path) + len(path)

#             if (tol_val > highest_value or (tol_val == highest_value and path_cost < smallest_cost)):
#                 highest_value = tol_val
#                 smallest_cost = path_cost
#                 best_path = path.copy()
#         print(best_path)
#         return best_path

def bruteForce(energy_budget, weight_budget, graph,
               start_idx, prev_node, unvisitedNodes):

    global step
    step = 0

    nodes = graph.nodes
    dist, _ = floyd_warshall(graph.adj_matrix)

    best_value = -1
    best_cost = float("inf")
    best_path = []
    best_collected = []

    def findBestRoute(current, energy, weight,
                      collected, value, path):

        global step
        nonlocal best_value, best_cost
        nonlocal best_path, best_collected

        # Check if we can eventually return to the start
        if dist[current][start_idx] > energy:
            return

        # Two decisions: skip or collect the current item
        options = [False]

        if current not in collected and nodes[current].weight <= weight:
            options.append(True)

        for collect in options:

            remaining_weight = weight
            new_value = value
            new_collected = collected.copy()

            if collect:
                remaining_weight -= nodes[current].weight
                new_value += nodes[current].value
                new_collected.append(current)

            # A route is complete whenever we return to start
            if current == start_idx:

                cost = energy_budget - energy

                if (new_value > best_value or
                    (new_value == best_value and cost < best_cost)):

                    best_value = new_value
                    best_cost = cost
                    best_path = path.copy()
                    best_collected = new_collected.copy()

            # Evaluate every possible next vertex
            for j in range(len(nodes)):

                step += 1

                if j == current:
                    continue

                travel_cost = graph.adj_matrix[current][j]
                remaining_energy = energy - travel_cost

                if remaining_energy < 0:
                    continue

                findBestRoute(
                    j,
                    remaining_energy,
                    remaining_weight,
                    new_collected,
                    new_value,
                    path + [j]
                )

    findBestRoute(
        start_idx,
        energy_budget,
        weight_budget,
        [],
        0,
        [start_idx]
    )

    print("Collected:", best_collected)
    print("Route:", best_path)
    print("Total Value:", best_value)

    return [nodes[i] for i in best_path]

def total_value(nodes : list[PickupNode]) -> int:
    total_val = 0
    for node in nodes:
        total_val += node.value
    return total_val

def total_cost(graph : Graph, nodes : list[PickupNode]) -> int:
    total_cost = 0
    for i in range(len(nodes) - 1):
        total_cost += graph.get_edge_cost(nodes[i], nodes[i + 1])
    return total_cost

def show_steps()-> int:
    global step
    return step

## OK below is the DP algorithm mentioned in the discord group chat and helper functions for it

def floyd_warshall(graph):
    n = len(graph)
    dist = [row[:] for row in graph]
    next_node = [[j for j in range(n)] for i in range(n)]

    for k in range(n):
        for i in range(n):
            for j in range(n):
                if dist[i][k] + dist[k][j] < dist[i][j]:
                    dist[i][j] = dist[i][k] + dist[k][j]
                    next_node[i][j] = next_node[i][k]

    return dist, next_node


def reconstruct_path(start, end, next_node):
    path = [start]

    while start != end:
        start = next_node[start][end]
        path.append(start)

    return path

## The DP state is DP[S][i] = t, S being the items chosen, i being the current_pos, and t being the minimum travel time
def maximize_reward(graph : Graph, weights, values, start, capacity, time_limit):
    global step
    step = 0
    n = len(graph.adj_matrix)
    dist, next_node = floyd_warshall(graph.adj_matrix)

    # DP state: (collected items, current location)
    # Stored value: minimum travel time
    dp = {(0, start): 0}
    parent = {}

    best_value = 0
    best_state = (0, start)

    # Group reachable states by number of collected items
    layers = [{(0, start)}] + [set() for _ in range(n)]

    for layer in layers:
        for mask, i in layer:
            time = dp[(mask, i)]

            weight = sum(
                weights[k] for k in range(n)
                if mask & (1 << k)
            )

            value = sum(
                values[k] for k in range(n)
                if mask & (1 << k)
            )

            if value > best_value:
                best_value = value
                best_state = (mask, i)

            for j in range(n):

                step += 1
                # Skip already collected items
                if mask & (1 << j):
                    continue

                
                # Check weight constraint
                if weight + weights[j] > capacity:
                    continue

                new_time = time + dist[i][j]

                # Check time constraint, including return trip
                if new_time + dist[j][start] > time_limit:
                    continue

                new_mask = mask | (1 << j)
                new_state = (new_mask, j)

                # DP recurrence
                if new_time < dp.get(new_state, float("inf")):
                    dp[new_state] = new_time
                    parent[new_state] = (mask, i)

                    layers[new_mask.bit_count()].add(new_state)

    # Reconstruct collection order
    collection_order = []
    state = best_state

    while state != (0, start):
        collection_order.append(state[1])
        state = parent[state]

    collection_order.reverse()

    # Add starting and ending depot
    stops = [start] + collection_order + [start]

    # Expand shortest paths into the complete physical route
    route = [start]

    for i in range(len(stops) - 1):
        segment = reconstruct_path(
            stops[i], stops[i + 1], next_node
        )
        route.extend(segment[1:])

    total_weight = sum(weights[j] for j in collection_order)
    total_time = dp[best_state] + dist[best_state[1]][start]
    print("Collected:", collection_order)
    print("Route:", route)
    print("Total Value:", best_value)
    return route



