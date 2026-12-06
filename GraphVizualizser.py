
import sys
import math

from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QLabel,
    QPushButton,
    QSpinBox,
    QGroupBox,
    QGraphicsView,
    QGraphicsScene,
    QGraphicsEllipseItem,
    QGraphicsLineItem,
    QGraphicsTextItem,
)

from PyQt6.QtGui import (
    QBrush,
    QPen,
    QColor,
    QPainter,
)

from PyQt6.QtCore import (
    Qt,
    QPointF,
    QTimer,
)

from Graph import Graph, PickupNode, Edge
from Algorithns import smallestEnergyAndLowestWeight, bruteForce, show_steps, maximize_reward, greedyHeuristic

## Yes the graph visualizer is AI code, no I don't think it'll matter for grading
class NodeItem(QGraphicsEllipseItem):
    """Visual representation of a PickupNode."""

    RADIUS = 25

    def __init__(self, pickup_node):
        super().__init__(
            -self.RADIUS,
            -self.RADIUS,
            self.RADIUS * 2,
            self.RADIUS * 2
        )

        self.pickup_node = pickup_node
        self.connected_edges = []

        self.setBrush(QBrush(QColor("#3498db")))
        self.setPen(QPen(QColor("#1b2631"), 2))

        # Allow vertices to be dragged and selected.
        self.setFlags(
            QGraphicsEllipseItem.GraphicsItemFlag.ItemIsMovable |
            QGraphicsEllipseItem.GraphicsItemFlag.ItemIsSelectable |
            QGraphicsEllipseItem.GraphicsItemFlag.ItemSendsGeometryChanges
        )

        self.setZValue(1)

        # Display node name and weight.
        self.label = QGraphicsTextItem(
            f"{pickup_node.name}\n(W:{pickup_node.weight})\n(V:{pickup_node.value})",
            self
        )

        self.label.setDefaultTextColor(QColor("black"))

        self.label.setPos(
            -self.label.boundingRect().width() / 2,
            -self.label.boundingRect().height() / 2
        )

        self.highlighted = False

    def highlight(self):
        self.highlighted = True
        self.setBrush(QBrush(QColor("#2ecc71")))

    def unhighlight(self):
        self.highlighted = False
        self.setBrush(QBrush(QColor("#3498db")))

    def itemChange(self, change, value):

        if change == QGraphicsEllipseItem.GraphicsItemChange.ItemPositionHasChanged:

            # Update connected edges when the node moves.
            for edge in self.connected_edges:
                edge.update_position()

        if change == QGraphicsEllipseItem.GraphicsItemChange.ItemSelectedHasChanged:

            if value:
                self.setBrush(QBrush(QColor("#e67e22")))
            else:
                if self.highlighted:
                    self.setBrush(QBrush(QColor("#2ecc71")))
                else:
                    self.setBrush(QBrush(QColor("#3498db")))

        return super().itemChange(change, value)


class EdgeItem(QGraphicsLineItem):
    """Visual representation of an Edge."""

    def __init__(self, edge, node1_item, node2_item):
        super().__init__()

        self.edge = edge
        self.node1_item = node1_item
        self.node2_item = node2_item

        self.setPen(QPen(QColor("#000000"), 2))
        self.setZValue(-1)

        # Display energy cost at the center of the edge.
        self.label = QGraphicsTextItem(str(edge.energy_cost), self)
        self.label.setDefaultTextColor(QColor("#000000"))

        self.node1_item.connected_edges.append(self)
        self.node2_item.connected_edges.append(self)

        self.update_position()

    def update_position(self):

        p1 = self.node1_item.pos()
        p2 = self.node2_item.pos()

        self.setLine(
            p1.x(), p1.y(),
            p2.x(), p2.y()
        )

        # Center the energy cost label.
        midpoint = p1 + (p2 - p1) * 0.4

        self.label.setPos(
            midpoint.x() - self.label.boundingRect().width() / 2,
            midpoint.y() - self.label.boundingRect().height() / 2
        )


class GraphVisualizer(QGraphicsView):

    def __init__(self, graph, parent=None):
        super().__init__(parent)

        self.graph = graph

        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)

        self.setRenderHint(QPainter.RenderHint.Antialiasing)

        self.setDragMode(
            QGraphicsView.DragMode.ScrollHandDrag
        )

        self.setTransformationAnchor(
            QGraphicsView.ViewportAnchor.AnchorUnderMouse
        )

        self.node_items = {}

        self.draw_graph()

    def draw_graph(self):

        if hasattr(self, "path_timer"):
            self.path_timer.stop()

        self.scene.clear()
        self.node_items.clear()

        nodes = self.graph.nodes
        edges = self.graph.edges

        if not nodes:
            return

        # Create a circular layout.
        count = len(nodes)

        center = QPointF(400, 300)
        radius = max(150, count * 30)

        # First create all node items.
        for i, node in enumerate(nodes):

            angle = (2 * math.pi * i / count) - math.pi / 2

            x = center.x() + radius * math.cos(angle)
            y = center.y() + radius * math.sin(angle)

            node_item = NodeItem(node)
            node_item.setPos(x, y)

            self.node_items[node] = node_item
            self.scene.addItem(node_item)

        # Create edges.
        # They are placed behind the nodes.
        for edge in edges:

            node1_item = self.node_items[edge.node1]
            node2_item = self.node_items[edge.node2]

            edge_item = EdgeItem(
                edge,
                node1_item,
                node2_item
            )

            self.scene.addItem(edge_item)

        # Update the scene boundaries.
        self.scene.setSceneRect(
            self.scene.itemsBoundingRect().adjusted(
                -100, -100, 100, 100
            )
        )

    def wheelEvent(self, event):

        factor = 1.15

        if event.angleDelta().y() > 0:
            self.scale(factor, factor)
        else:
            self.scale(1 / factor, 1 / factor)

    def highlight_nodes(self, pickup_nodes):
        """
        Highlight the supplied pickup nodes and edges
        connecting two highlighted nodes.
        """

        highlighted = set(pickup_nodes)

        # Highlight nodes
        for node, node_item in self.node_items.items():

            if node in highlighted:
                node_item.setBrush(QBrush(QColor("#2ecc71")))
            else:
                node_item.setBrush(QBrush(QColor("#3498db")))

        # Highlight edges
        for edge_item in self.scene.items():

            if not isinstance(edge_item, EdgeItem):
                continue

            edge = edge_item.edge

            if edge.node1 in highlighted and edge.node2 in highlighted:
                edge_item.setPen(
                    QPen(QColor("#2ecc71"), 4)
                )
            else:
                edge_item.setPen(
                    QPen(QColor("#7f8c8d"), 2)
                )
    
    def animate_path(self, path, interval=700):
        """
        Animate a path through the graph.

        Each step highlights the next node and
        the edge connecting it to the previous node.
        """
        if hasattr(self, "path_timer"):
            self.path_timer.stop()
            self.path_timer.deleteLater()
        self.path = path
        self.path_index = 0

        # Reset all nodes
        for node_item in self.node_items.values():
            node_item.setBrush(QBrush(QColor("#3498db")))

        # Reset all edges
        for item in self.scene.items():
            if isinstance(item, EdgeItem):
                item.setPen(QPen(QColor("#7f8c8d"), 2))

        if not path:
            return

        # Highlight starting node
        self.node_items[path[0]].highlight()

        self.path_index = 1

        self.path_timer = QTimer(self)
        self.path_timer.timeout.connect(self.next_path_step)
        self.path_timer.start(interval)


    def next_path_step(self):

        if self.path_index >= len(self.path):
            self.path_timer.stop()
            return

        previous_node = self.path[self.path_index - 1]
        current_node = self.path[self.path_index]

        # Highlight current node
        self.node_items[current_node].highlight()

        # Find and highlight connecting edge
        for item in self.scene.items():

            if not isinstance(item, EdgeItem):
                continue

            edge = item.edge

            if (
                (edge.node1 == previous_node and edge.node2 == current_node)
                or
                (edge.node1 == current_node and edge.node2 == previous_node)
            ):
                item.setPen(
                    QPen(QColor("#e74c3c"), 4)
                )
                break

        self.path_index += 1


class MainWindow(QMainWindow):

    def __init__(self, graph : Graph, path_function):
        super().__init__()

        self.graph : Graph = graph
        self.path_function = path_function

        self.setWindowTitle("Pickup Graph Visualizer")
        self.resize(1200, 800)

        # Main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)

        # Graph visualizer
        self.visualizer = GraphVisualizer(self.graph)
        main_layout.addWidget(self.visualizer, stretch=4)

        # Control panel
        control_panel = QWidget()
        control_layout = QVBoxLayout(control_panel)

        main_layout.addWidget(control_panel, stretch=1)

        # -------------------------
        # Budget controls
        # -------------------------

        budget_group = QGroupBox("Budgets")
        budget_layout = QFormLayout()

        budget_group.setLayout(budget_layout)

        self.energy_budget = QSpinBox()
        self.energy_budget.setRange(0, 100000)
        self.energy_budget.setValue(10)

        self.weight_budget = QSpinBox()
        self.weight_budget.setRange(0, 100000)
        self.weight_budget.setValue(10)

        budget_layout.addRow(
            "Energy budget:",
            self.energy_budget
        )

        budget_layout.addRow(
            "Weight budget:",
            self.weight_budget
        )

        control_layout.addWidget(budget_group)

        # -------------------------
        # Graph generation
        # -------------------------

        graph_group = QGroupBox("Graph")
        graph_layout = QVBoxLayout()

        graph_group.setLayout(graph_layout)

        self.node_count = QSpinBox()
        self.node_count.setRange(1, 100)
        self.node_count.setValue(len(self.graph.nodes))

        graph_layout.addWidget(QLabel("Number of nodes:"))
        graph_layout.addWidget(self.node_count)

        self.generate_button = QPushButton("Generate New Graph")
        self.generate_button.clicked.connect(
            self.generate_graph
        )

        graph_layout.addWidget(self.generate_button)

        control_layout.addWidget(graph_group)

        # -------------------------
        # Pathfinding
        # -------------------------

        path_group = QGroupBox("Pathfinding")
        path_layout = QVBoxLayout()

        path_group.setLayout(path_layout)

        self.find_mst_path_button = QPushButton("Find Path, most Value lowest Energy Prim MST Algorithm")
        self.find_mst_path_button.clicked.connect(
            lambda: self.find_paths("mst")
        )

        self.find_brute_path_button = QPushButton("Find Path, using Brute Force")
        self.find_brute_path_button.clicked.connect(
            lambda: self.find_paths("brute")
        )

        self.find_DP_path_button = QPushButton("Find Path, using Dynamic Programming")
        self.find_DP_path_button.clicked.connect(
            lambda: self.find_paths("DP")
        )

        self.find_heuristic_path_button = QPushButton("Find Path, using Greedy Heuristic")
        self.find_heuristic_path_button.clicked.connect(
            lambda: self.find_paths("heuristic")
        )

        path_layout.addWidget(self.find_mst_path_button)
        path_layout.addWidget(self.find_brute_path_button)
        path_layout.addWidget(self.find_DP_path_button)
        path_layout.addWidget(self.find_heuristic_path_button)

        control_layout.addWidget(path_group)

        # -------------------------
        # Status
        # -------------------------

        self.status_label = QLabel("Ready")
        self.status_label.setWordWrap(True)

        control_layout.addWidget(self.status_label)

        control_layout.addStretch()

    def generate_graph(self):

        number_of_nodes = self.node_count.value()

        self.graph.generateRandomGraph(number_of_nodes)

        # Redraw the graph
        self.visualizer.draw_graph()

        self.status_label.setText(
            f"Generated graph with {number_of_nodes} nodes."
        )

    def find_paths(self, algoritm: int):

        energy = self.energy_budget.value()
        weight = self.weight_budget.value()
        path = []

        match algoritm:
            case "mst":
                path, collected = smallestEnergyAndLowestWeight(
                    energy, weight, self.graph, 0
                )

            case "brute":
                path, collected = bruteForce(
                    energy, weight, self.graph, 0, None, self.graph.nodes
                )

            case "heuristic":
                path, collected = greedyHeuristic(
                    energy, weight, self.graph, 0
                )

            case "DP":
                weights = []
                for node in self.graph.nodes:
                    weights.append(node.weight)

                values = []
                for node in self.graph.nodes:
                    values.append(node.value)

                idx_path, collected = maximize_reward(
                    self.graph, weights, values, 0, weight, energy
                )

                for idx in idx_path:
                    path.append(self.graph.nodes[idx])

        if not path:
            self.status_label.setText("No valid path found.")
            return

        print(show_steps())

        self.visualizer.animate_path(path)

        route_names = [node.name for node in path]
        collected_names = [self.graph.nodes[i].name for i in collected]
        total_value = sum(self.graph.nodes[i].value for i in collected)

        self.status_label.setText(
            f"Route: {route_names}\n"
            f"Collected: {collected_names}\n"
            f"Total Value: {total_value}\n"
            f"Steps: {show_steps()}"
        )

if __name__ == "__main__":

    app = QApplication(sys.argv)

    graph = Graph()
    graph.generateRandomGraph(4)

    window = MainWindow(graph, smallestEnergyAndLowestWeight)
    window.show()
    
    
    sys.exit(app.exec())
