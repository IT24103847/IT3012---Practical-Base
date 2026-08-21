import tkinter as tk
import random

from agent import SearchAgent


class VisualGridHuntGame:

    def __init__(
        self,
        width=12,
        height=12,
        num_food=15,
        num_traps=5
    ):

        self.width = width
        self.height = height

        self.agent_pos = [0, 0]
        self.direction = 'Up'

        self.walls = {
            (2, 2),
            (2, 3),
            (5, 5),
            (6, 5),
            (3, 7)
        }

        self.food_positions = set()

        while len(self.food_positions) < num_food:

            x = random.randint(0, width - 1)
            y = random.randint(0, height - 1)

            pos = (x, y)

            if (
                pos != (0, 0)
                and pos not in self.walls
            ):
                self.food_positions.add(pos)

        self.toxic_traps = set()

        while len(self.toxic_traps) < num_traps:

            x = random.randint(0, width - 1)
            y = random.randint(0, height - 1)

            pos = (x, y)

            if (
                pos != (0, 0)
                and pos not in self.walls
                and pos not in self.food_positions
            ):
                self.toxic_traps.add(pos)

        self.score = 0
        self.steps = 0


    def get_percept(self):

        x, y = self.agent_pos

        up = (x, y + 1)
        down = (x, y - 1)
        left = (x - 1, y)
        right = (x + 1, y)

        def blocked(pos):

            return (
                pos[0] < 0
                or pos[0] >= self.width
                or pos[1] < 0
                or pos[1] >= self.height
                or pos in self.walls
            )

        if self.direction == 'Up':
            ahead = up
        elif self.direction == 'Down':
            ahead = down
        elif self.direction == 'Left':
            ahead = left
        else:
            ahead = right

        return {
            'position': self.agent_pos.copy(),

            'wall_ahead': blocked(ahead),
            'wall_up': blocked(up),
            'wall_down': blocked(down),
            'wall_left': blocked(left),
            'wall_right': blocked(right),

            'food_here':
                tuple(self.agent_pos)
                in self.food_positions,

            'toxin_here':
                tuple(self.agent_pos)
                in self.toxic_traps,

            'direction': self.direction,
            'score': self.score,

            'grid_size': (
                self.width,
                self.height
            ),

            'walls': list(self.walls),

            'all_food':
                list(self.food_positions)
        }


    def execute_action(self, action):

        self.steps += 1
        self.direction = action

        if action == 'suck':

            current = tuple(
                self.agent_pos
            )

            if current in self.food_positions:

                self.food_positions.remove(
                    current
                )

                self.score += 20

            return

        new_pos = list(
            self.agent_pos
        )

        if action == 'Up':
            new_pos[1] += 1

        elif action == 'Down':
            new_pos[1] -= 1

        elif action == 'Left':
            new_pos[0] -= 1

        elif action == 'Right':
            new_pos[0] += 1

        if (
            new_pos[0] < 0
            or new_pos[0] >= self.width
            or new_pos[1] < 0
            or new_pos[1] >= self.height
            or tuple(new_pos) in self.walls
        ):

            self.score -= 5

        else:

            self.agent_pos = new_pos

        current = tuple(
            self.agent_pos
        )

        if current in self.food_positions:

            self.food_positions.remove(
                current
            )

            self.score += 20

        if current in self.toxic_traps:

            self.toxic_traps.remove(
                current
            )

            self.score -= 15


    def is_done(self):

        return (
            len(self.food_positions) == 0
            or self.steps >= 150
        )


class GridGameGUI:

    def __init__(self, root):

        self.root = root

        self.root.title(
            'A* Search Agent Grid Hunt'
        )

        self.env = VisualGridHuntGame()

        self.agent = SearchAgent()

        self.agent.active_algo = 'AStar'

        self.canvas = tk.Canvas(
            root,
            width=600,
            height=600,
            bg='white'
        )

        self.canvas.pack()

        self.label = tk.Label(
            root,
            text='Score: 0',
            font=('Arial', 10),
            wraplength=600
        )

        self.label.pack()

        self.button = tk.Button(
            root,
            text='Start',
            command=self.run
        )

        self.button.pack()

        self.draw()


    def draw(self):

        self.canvas.delete('all')

        for x in range(self.env.width):

            for y in range(self.env.height):

                x1 = x * 50
                y1 = (
                    self.env.height
                    - y
                    - 1
                ) * 50

                x2 = x1 + 50
                y2 = y1 + 50

                if (x, y) in self.env.walls:
                    color = 'gray'
                else:
                    color = 'white'

                self.canvas.create_rectangle(
                    x1,
                    y1,
                    x2,
                    y2,
                    fill=color,
                    outline='black'
                )

        for x, y in self.env.food_positions:

            self.canvas.create_oval(
                x * 50 + 15,
                (
                    self.env.height
                    - y
                    - 1
                ) * 50 + 15,
                x * 50 + 35,
                (
                    self.env.height
                    - y
                    - 1
                ) * 50 + 35,
                fill='orange'
            )

        for x, y in self.env.toxic_traps:

            self.canvas.create_text(
                x * 50 + 25,
                (
                    self.env.height
                    - y
                    - 1
                ) * 50 + 25,
                text='X',
                fill='purple',
                font=('Arial', 20)
            )

        x, y = self.env.agent_pos

        self.canvas.create_oval(
            x * 50 + 10,
            (
                self.env.height
                - y
                - 1
            ) * 50 + 10,
            x * 50 + 40,
            (
                self.env.height
                - y
                - 1
            ) * 50 + 40,
            fill='blue'
        )


    def run(self):

        def step():

            if not self.env.is_done():

                percept = self.env.get_percept()

                action = self.agent.sense_and_act(
                    percept
                )

                self.env.execute_action(
                    action
                )

                self.draw()

                self.label.config(

                    text=

                    f'Algorithm: '
                    f'{self.agent.active_algo}\n'

                    f'Score: '
                    f'{self.env.score}\n'

                    f'Steps: '
                    f'{self.env.steps}\n'

                    f'Action: '
                    f'{action}\n'

                    f'Remaining Food: '
                    f'{len(self.env.food_positions)}\n'

                    f'Planned Actions: '
                    f'{len(self.agent.plan)}\n\n'

                    f'Percept:\n'
                    f'{percept}'
                )

                self.root.after(
                    300,
                    step
                )

            else:

                self.label.config(

                    text=

                    f'Finished!\n\n'

                    f'Algorithm: '
                    f'{self.agent.active_algo}\n'

                    f'Final Score: '
                    f'{self.env.score}\n'

                    f'Total Steps: '
                    f'{self.env.steps}\n'

                    f'Remaining Food: '
                    f'{len(self.env.food_positions)}'
                )

        step()


if __name__ == '__main__':

    root = tk.Tk()

    app = GridGameGUI(root)

    root.mainloop()