# agent.py

from collections import deque
import heapq
import random


# ============================================================
# GREEDY GRID AGENT
# ============================================================

class GreedyGridAgent:
    """A simple agent that tries to move around systematically."""

    def __init__(self):
        self.actions_pool = ['Up', 'Down', 'Left', 'Right']

    def sense_and_act(self, percept: dict) -> str:
        # Current agent position
        pos = percept['agent_pos']

        # Random movement
        return random.choice(self.actions_pool)


# ============================================================
# HELPER FUNCTION - GET NEIGHBORS
# ============================================================

def get_neighbors(state, grid):
    """
    Return valid neighboring states.

    state = (row, column)

    Returns:
        (next_state, action)
    """

    row, col = state

    moves = [
        ((row - 1, col), 'Up'),
        ((row + 1, col), 'Down'),
        ((row, col - 1), 'Left'),
        ((row, col + 1), 'Right')
    ]

    neighbors = []

    for next_state, action in moves:

        r, c = next_state

        # Check boundaries
        if r < 0 or r >= len(grid):
            continue

        if c < 0 or c >= len(grid[0]):
            continue

        # 1 means wall
        if grid[r][c] == 1:
            continue

        neighbors.append((next_state, action))

    return neighbors


# ============================================================
# HELPER FUNCTION - RECONSTRUCT PATH
# ============================================================

def reconstruct_path(parent, start, goal):
    """
    Reconstruct the action sequence from start to goal.
    """

    path = []

    current = goal

    while current != start:

        previous, action = parent[current]

        path.append(action)

        current = previous

    path.reverse()

    return path


# ============================================================
# BFS - BREADTH FIRST SEARCH
# ============================================================

def bfs_search(grid, start, goal):
    """
    Breadth First Search.

    Uses:
        FIFO Queue -> deque
        reached set -> Graph Search
    """

    # FIFO queue
    frontier = deque()

    # Add starting state
    frontier.append(start)

    # Reached set
    reached = set()
    reached.add(start)

    # Parent dictionary
    parent = {}

    while frontier:

        # FIFO
        current = frontier.popleft()

        # Goal test
        if current == goal:
            return reconstruct_path(
                parent,
                start,
                goal
            )

        # Expand current node
        for next_state, action in get_neighbors(
            current,
            grid
        ):

            # Graph Search:
            # only visit unreached states
            if next_state not in reached:

                reached.add(next_state)

                parent[next_state] = (
                    current,
                    action
                )

                frontier.append(next_state)

    # No path found
    return []


# ============================================================
# DFS - DEPTH FIRST SEARCH
# ============================================================

def dfs_search(grid, start, goal):
    """
    Depth First Search.

    Uses:
        LIFO Stack -> list.pop()
        reached set -> Graph Search
    """

    # LIFO stack
    frontier = []

    # Add starting state
    frontier.append(start)

    # Reached set
    reached = set()
    reached.add(start)

    # Parent dictionary
    parent = {}

    while frontier:

        # LIFO
        current = frontier.pop()

        # Goal test
        if current == goal:
            return reconstruct_path(
                parent,
                start,
                goal
            )

        # Expand current node
        for next_state, action in get_neighbors(
            current,
            grid
        ):

            # Graph Search
            if next_state not in reached:

                reached.add(next_state)

                parent[next_state] = (
                    current,
                    action
                )

                frontier.append(next_state)

    # No path found
    return []


# ============================================================
# UCS - UNIFORM COST SEARCH
# ============================================================

def ucs_search(grid, start, goal):
    """
    Uniform Cost Search.

    Uses:
        Priority Queue -> heapq
        Priority -> total path cost g(n)
        reached dictionary -> lowest cost found
    """

    # Priority queue
    frontier = []

    # Starting node has cost 0
    heapq.heappush(
        frontier,
        (0, start)
    )

    # Store cheapest cost reached
    reached = {}

    reached[start] = 0

    # Parent dictionary
    parent = {}

    while frontier:

        # Get lowest-cost node
        current_cost, current = heapq.heappop(
            frontier
        )

        # Ignore old / more expensive entry
        if current_cost > reached[current]:
            continue

        # Goal test
        if current == goal:
            return reconstruct_path(
                parent,
                start,
                goal
            )

        # Expand current node
        for next_state, action in get_neighbors(
            current,
            grid
        ):

            # Cost of one movement
            step_cost = 1

            # Calculate g(n)
            new_cost = current_cost + step_cost

            # If new state OR cheaper path
            if (
                next_state not in reached
                or new_cost < reached[next_state]
            ):

                reached[next_state] = new_cost

                parent[next_state] = (
                    current,
                    action
                )

                heapq.heappush(
                    frontier,
                    (
                        new_cost,
                        next_state
                    )
                )

    # No path found
    return []


# ============================================================
# SEARCH AGENT
# ============================================================

class SearchAgent:
    """
    Search-based agent.

    Supports:
        BFS
        DFS
        UCS
    """

    def __init__(self):

        # Required by the task
        self.plan = []

        # Select active search algorithm
        self.active_algo = 'BFS'

    def sense_and_act(self, percept):
        """
        Sense the environment and select an action.
        """

        # ====================================================
        # STEP 1
        # Check whether current plan is empty
        # ====================================================

        if not self.plan:

            # Current agent position
            start = percept['agent_pos']

            # =================================================
            # STEP 2
            # Get all food
            # =================================================

            all_food = percept['all_food']

            # If there is no food
            if not all_food:

                return random.choice([
                    'Up',
                    'Down',
                    'Left',
                    'Right'
                ])

            # =================================================
            # STEP 3
            # Find closest food
            # =================================================

            def distance(food):

                return (
                    abs(start[0] - food[0])
                    +
                    abs(start[1] - food[1])
                )

            goal = min(
                all_food,
                key=distance
            )

            # =================================================
            # Get grid
            # =================================================

            grid = percept['grid']

            # =================================================
            # STEP 4
            # Select search algorithm
            # =================================================

            if self.active_algo == 'BFS':

                self.plan = bfs_search(
                    grid,
                    start,
                    goal
                )

            elif self.active_algo == 'DFS':

                self.plan = dfs_search(
                    grid,
                    start,
                    goal
                )

            elif self.active_algo == 'UCS':

                self.plan = ucs_search(
                    grid,
                    start,
                    goal
                )

            else:

                raise ValueError(
                    "Invalid algorithm: "
                    + str(self.active_algo)
                )

        # ====================================================
        # STEP 5
        # Execute first action from plan
        # ====================================================

        if self.plan:

            return self.plan.pop(0)

        # ====================================================
        # If no path exists
        # ====================================================

        return random.choice([
            'Up',
            'Down',
            'Left',
            'Right'
        ])


# ============================================================
# TESTING
# ============================================================

if __name__ == "__main__":

    # 0 = free
    # 1 = wall

    grid = [
        [0, 0, 0, 0, 0],
        [0, 1, 1, 1, 0],
        [0, 0, 0, 0, 0],
        [0, 1, 1, 1, 0],
        [0, 0, 0, 0, 0]
    ]

    start = (0, 0)

    goal = (4, 4)

    # ========================================================
    # BFS TEST
    # ========================================================

    print("================================")
    print("BFS SEARCH")
    print("================================")

    bfs_path = bfs_search(
        grid,
        start,
        goal
    )

    print("BFS Path:")
    print(bfs_path)

    print("Number of actions:", len(bfs_path))

    # ========================================================
    # DFS TEST
    # ========================================================

    print("\n================================")
    print("DFS SEARCH")
    print("================================")

    dfs_path = dfs_search(
        grid,
        start,
        goal
    )

    print("DFS Path:")
    print(dfs_path)

    print("Number of actions:", len(dfs_path))

    # ========================================================
    # UCS TEST
    # ========================================================

    print("\n================================")
    print("UCS SEARCH")
    print("================================")

    ucs_path = ucs_search(
        grid,
        start,
        goal
    )

    print("UCS Path:")
    print(ucs_path)

    print("Number of actions:", len(ucs_path))

    # ========================================================
    # SEARCH AGENT TEST
    # ========================================================

    print("\n================================")
    print("SEARCH AGENT")
    print("================================")

    agent = SearchAgent()

    # Change this to:
    # 'BFS'
    # 'DFS'
    # 'UCS'

    agent.active_algo = 'BFS'

    percept = {
        'agent_pos': start,
        'all_food': [goal],
        'grid': grid
    }

    print("Active Algorithm:")
    print(agent.active_algo)

    print("Plan:")

    # Generate the plan
    agent.sense_and_act(percept)

    print(agent.plan)