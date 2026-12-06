from Graph import *
from itertools import permutations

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
    
    return visited_nodes, [graph.nodes.index(node) for node in visited_nodes]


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
    n = len(nodes)

    dist, pred = floyd_warshall(graph.adj_matrix)

    best_value = 0
    best_cost = 0
    best_collected = []

    # Generate permutations of every possible collection size
    for k in range(n + 1):
        for order in permutations(range(n), k):

            step += 1

            # Check weight constraint
            weight = sum(nodes[j].weight for j in order)

            if weight > weight_budget:
                continue

            # Calculate shortest travel cost, including return
            stops = [start_idx] + list(order) + [start_idx]

            energy = sum(
                dist[a][b] for a, b in zip(stops, stops[1:])
            )

            # Check energy constraint
            if energy > energy_budget:
                continue

            # Calculate total collected value
            value = sum(nodes[j].value for j in order)

            # Update best solution
            if (value > best_value or
                (value == best_value and energy < best_cost)):

                best_value = value
                best_cost = energy
                best_collected = list(order)

    # Reconstruct the full physical route
    stops = [start_idx] + best_collected + [start_idx]
    best_path = [start_idx]

    for a, b in zip(stops, stops[1:]):
        segment = reconstruct_path(a, b, pred)
        best_path.extend(segment[1:])

    # print("Collected:", best_collected)
    # print("Route:", best_path)
    # print("Total Value:", best_value)
    # print("Total Weight:", sum(nodes[j].weight for j in best_collected))
    # print("Total Energy:", best_cost)

    return [nodes[i] for i in best_path], best_collected

def greedyHeuristic(energy_budget, weight_budget, graph, start_idx):

    global step
    step = 0

    nodes = graph.nodes
    n = len(nodes)

    dist, pred = floyd_warshall(graph.adj_matrix)

    current = start_idx
    remaining_energy = energy_budget
    remaining_weight = weight_budget

    collected = []
    uncollected = set(range(n))

    while uncollected:

        best_item = None
        best_score = -1

        # Evaluate every uncollected item
        for j in uncollected:

            step += 1

            weight = nodes[j].weight
            value = nodes[j].value
            travel_energy = dist[current][j]

            # Check weight constraint
            if weight > remaining_weight:
                continue

            # Check energy constraint, including return trip
            if travel_energy + dist[j][start_idx] > remaining_energy:
                continue

            # Additional energy required compared to returning now
            additional_energy = (
                travel_energy
                + dist[j][start_idx]
                - dist[current][start_idx]
            )

            # Normalize weight and energy costs
            weight_cost = weight / max(weight_budget, 1)
            energy_cost = additional_energy / max(energy_budget, 1)

            # Calculate heuristic score
            score = value / max(weight_cost + energy_cost, 0.000001)

            if score > best_score:
                best_score = score
                best_item = j

        # No more feasible items
        if best_item is None:
            break

        # Collect the highest scoring item
        remaining_energy -= dist[current][best_item]
        remaining_weight -= nodes[best_item].weight

        collected.append(best_item)
        uncollected.remove(best_item)

        current = best_item

    # Reconstruct the full physical route
    stops = [start_idx] + collected + [start_idx]
    route = [start_idx]

    for a, b in zip(stops, stops[1:]):
        segment = reconstruct_path(a, b, pred)
        route.extend(segment[1:])

    # print("Collected:", collected)
    # print("Route:", route)
    # print("Total Value:", sum(nodes[j].value for j in collected))
    # print("Total Weight:", weight_budget - remaining_weight)
    # print("Total Energy:",
    #       energy_budget - remaining_energy + dist[current][start_idx])

    return [nodes[i] for i in route], collected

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
    pred = [[i for j in range(n)] for i in range(n)]

    for k in range(n):
        for i in range(n):
            for j in range(n):
                if dist[i][k] + dist[k][j] < dist[i][j]:
                    dist[i][j] = dist[i][k] + dist[k][j]
                    pred[i][j] = pred[k][j]

    return dist, pred


def reconstruct_path(start, end, pred):
    path = [end]

    while end != start:
        end = pred[start][end]
        path.append(end)

    path.reverse()

    return path
from itertools import combinations

def maximize_reward(graph: Graph, weights, values,
                    start, capacity, time_limit):

    global step
    step = 0

    n = len(graph.adj_matrix)
    dist, pred = floyd_warshall(graph.adj_matrix)

    # Base case: no items collected
    base_state = (frozenset(), start)

    dp = {base_state: 0}
    parent = {}

    best_value = 0
    best_time = 0
    best_state = base_state

    # Evaluate subsets in increasing order of size
    for k in range(1, n + 1):
        for items in combinations(range(n), k):

            S = frozenset(items)

            weight = sum(weights[i] for i in S)
            value = sum(values[i] for i in S)

            if weight > capacity:
                continue

            # Evaluate every possible ending vertex
            for j in S:

                previous_items = S - {j}

                min_time = float("inf")
                best_parent = None

                # Base case transition
                if len(previous_items) == 0:
                    min_time = dp[base_state] + dist[start][j]
                    best_parent = base_state
                    step += 1

                else:
                    # Evaluate every possible previous ending vertex
                    for i in previous_items:

                        step += 1

                        previous_state = (previous_items, i)

                        time = (
                            dp.get(previous_state, float("inf"))
                            + dist[i][j]
                        )

                        if time < min_time:
                            min_time = time
                            best_parent = previous_state

                # Check energy constraint, including return trip
                total_time = min_time + dist[j][start]

                if total_time > time_limit:
                    continue

                # Store the completed DP entry
                dp[(S, j)] = min_time
                parent[(S, j)] = best_parent

                # Update best solution
                if (value > best_value or
                    (value == best_value and total_time < best_time)):

                    best_value = value
                    best_time = total_time
                    best_state = (S, j)

    # Reconstruct collection order
    collection_order = []
    state = best_state

    while state != base_state:
        collection_order.append(state[1])
        state = parent[state]

    collection_order.reverse()

    # Reconstruct physical route
    stops = [start] + collection_order + [start]
    route = [start]

    for a, b in zip(stops, stops[1:]):
        segment = reconstruct_path(a, b, pred)
        route.extend(segment[1:])

    # print("Collected:", collection_order)
    # print("Route:", route)
    # print("Total Value:", best_value)
    # print("Total Weight:", sum(weights[j] for j in collection_order))
    # print("Total Energy:", best_time)

    return route, collection_order