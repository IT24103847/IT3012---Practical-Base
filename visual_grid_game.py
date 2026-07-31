import random
import tkinter as tk


class VisualGridHuntGame:
    """Pacman-style grid environment with local agent perception."""

    def __init__(self, width=10, height=10, num_food=10,
                 num_traps=5, custom_walls=None):

        self.width = width
        self.height = height

        self.agent_pos = [0, 0]

        # Agent facing direction
        self.direction = "Up"


        if custom_walls is not None:
            self.walls = set(custom_walls)

        else:
            self.walls = {
                (2, 2),
                (2, 3),
                (5, 5),
                (6, 5),
                (3, 7)
            }



        # Create food
        self.food_positions = set()

        while len(self.food_positions) < num_food:

            fx = random.randint(0, self.width - 1)
            fy = random.randint(0, self.height - 1)

            pos = (fx, fy)

            if pos != (0,0) and pos not in self.walls:
                self.food_positions.add(pos)



        # Create traps
        self.toxic_traps = set()

        while len(self.toxic_traps) < num_traps:

            tx = random.randint(0, self.width - 1)
            ty = random.randint(0, self.height - 1)

            pos = (tx, ty)

            if (
                pos != (0,0)
                and pos not in self.walls
                and pos not in self.food_positions
            ):
                self.toxic_traps.add(pos)



        self.score = 0
        self.steps = 0
        self.collision = False



    def get_percept(self):

        """
        LOCAL perception only.
        No global coordinates are revealed.
        """

        x, y = self.agent_pos


        # Find cell ahead
        if self.direction == "Up":
            ahead = (x, y+1)

        elif self.direction == "Down":
            ahead = (x, y-1)

        elif self.direction == "Left":
            ahead = (x-1, y)

        else:
            ahead = (x+1, y)



        outside = (
            ahead[0] < 0 or
            ahead[0] >= self.width or
            ahead[1] < 0 or
            ahead[1] >= self.height
        )


        return {

            "wall_ahead":
                outside or ahead in self.walls,


            "food_here":
                tuple(self.agent_pos) in self.food_positions,


            "toxin_here":
                tuple(self.agent_pos) in self.toxic_traps,


            "collision":
                self.collision,


            "score":
                self.score,


            "remaining_food":
                len(self.food_positions)
        }



    def execute_action(self, action):

        self.steps += 1

        # Update facing direction
        self.direction = action


        new_pos = list(self.agent_pos)


        if action == "Up":

            new_pos[1] = min(
                self.height-1,
                new_pos[1]+1
            )


        elif action == "Down":

            new_pos[1] = max(
                0,
                new_pos[1]-1
            )


        elif action == "Left":

            new_pos[0] = max(
                0,
                new_pos[0]-1
            )


        elif action == "Right":

            new_pos[0] = min(
                self.width-1,
                new_pos[0]+1
            )



        # Wall collision

        if tuple(new_pos) in self.walls:

            self.score -= 5

        else:

            self.agent_pos = new_pos



        current = tuple(self.agent_pos)



        # Eat food

        if current in self.food_positions:

            self.food_positions.remove(current)

            self.score += 20



        # Hit trap

        if current in self.toxic_traps:

            self.toxic_traps.remove(current)

            self.score -= 15





    def is_done(self):

        return (
            len(self.food_positions) == 0
            or self.steps >= 60
        )





class GridGameGUI:


    def __init__(self, root):

        self.root = root

        self.root.title(
            "Local Perception Grid Hunt"
        )


        self.env = VisualGridHuntGame(
            width=12,
            height=12,
            num_food=15,
            num_traps=5
        )


        self.cell_size = 50


        self.canvas = tk.Canvas(
            root,
            width=600,
            height=600,
            bg="white"
        )

        self.canvas.pack()



        self.label = tk.Label(
            root,
            text="Score:0",
            font=("Arial",14)
        )

        self.label.pack()



        self.button = tk.Button(
            root,
            text="Start",
            command=self.run
        )

        self.button.pack()



        self.draw()



    def draw(self):

        self.canvas.delete("all")


        for x in range(self.env.width):

            for y in range(self.env.height):

                x1 = x*self.cell_size

                y1 = (self.env.height-y-1)*self.cell_size

                x2 = x1+self.cell_size

                y2 = y1+self.cell_size


                color = "gray" if (x,y) in self.env.walls else "white"


                self.canvas.create_rectangle(
                    x1,y1,x2,y2,
                    fill=color
                )



        # Food

        for x,y in self.env.food_positions:

            self.canvas.create_oval(
                x*50+15,
                (self.env.height-y-1)*50+15,
                x*50+35,
                (self.env.height-y-1)*50+35,
                fill="orange"
            )



        # Traps

        for x,y in self.env.toxic_traps:

            self.canvas.create_text(
                x*50+25,
                (self.env.height-y-1)*50+25,
                text="X",
                fill="purple",
                font=("Arial",20)
            )



        # Agent

        x,y = self.env.agent_pos


        self.canvas.create_oval(
            x*50+10,
            (self.env.height-y-1)*50+10,
            x*50+40,
            (self.env.height-y-1)*50+40,
            fill="blue"
        )





    def run(self):

        def step():

            if not self.env.is_done():

                action = random.choice(
                    [
                        "Up",
                        "Down",
                        "Left",
                        "Right"
                    ]
                )


                self.env.execute_action(action)


                percept = self.env.get_percept()


                print(percept)


                self.draw()


                self.label.config(
                    text=f"Score: {self.env.score} | {percept}"
                )


                self.root.after(
                    500,
                    step
                )



            else:

                self.label.config(
                    text=f"Finished | Final Score: {self.env.score}"
                )



        step()





if __name__ == "__main__":

    root = tk.Tk()

    app = GridGameGUI(root)

    root.mainloop()