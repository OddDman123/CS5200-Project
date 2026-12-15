  

# CS 5200 Analysis of Algorithms Project

This Repository is dedicated to my course project for CS 5200 **Analysis of Algorithms**, which is about finding algorithms for a given problem. I am doing this with other teammates


## AI Disclosure

AI was used to help code the graph visualizer, specifically bugs found when using PyQt8 for the first time

# Problem

Our Problem is a resource-constrainted routing problem.

  

There is a forest of trees with varying fruits with different value. So each tree has a value, and weight. Paths connecting the trees have a cost (distance). Each tree connects to every other tree (complete graph). We have a starting energy budget and weight budget. From a starting node we will try to maximize value while still being able to return to the starting node without running out of energy (edges cost energy).

- Graph: Fully connected, weighted, undirected

  

- Nodes: Each contain a value and weight, not required to pick up

  

- Edges: Energy cost

  

- Storage: Maximum weight capacity

  

- Objective: Maximize collected value from a starting node, ending on the same starting node (and find its path)

## How to use the project

1. Download the Project

```Clone the Repo or download the repo as a zip```

2. Open the project in a Terminal or an IDE

3. Create a virtual enviorment

Type ```python -m venv .venv``` into the Terminal

4. Download Dependancies

Type ```pip install -r requirements.txt``` into the Terminal

5. Run GraphVisualizer.py

Type ```python GraphVisualizer.py```

  

### Benchmark
Type ```python benchmark.py``` to run the benchmark
The benchmark simulates 200 graphs of n nodes up to 8, and prints out the average steps, reward and optimal percentage of each algorithm

### Psuedo-Code
Because we have 4 algorithms, the explanations for them is in a seperate file, ```algorithm_explanations.txt```
### Implementation
The implementation of our algorithms can be found in ```Algorithms.py``` including comments describing each step in the functionss

## How to Use Visualizer

When you run the GraphVisualizer, you will be met with a window. In this window you will be able to see our algorithm discover a path, show you the route and the total value of the route. Along with the steps it takes to reach it.

To generate a new graph, change the Number o nodes to one that you want, then press the ```Generate New Graph``` button below it

To change the energy and weight budget, change the values in ```Energy Budget``` and ```Weight budget```. The Algorithms use these values when calculating a path.

To run a path finding algorithm, press any of the buttons under Pathfinding
