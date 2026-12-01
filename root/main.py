import pygame
import random
import math
import matplotlib.pyplot as plt
import csv
import json

class Movement:
    """Store a position and velocity for one moving object."""

    def __init__(self, position: pygame.Vector2,
                 velocity: pygame.Vector2) -> None:
        """Create independent vectors for this component."""
        self.position = pygame.Vector2(position)
        self.velocity = pygame.Vector2(velocity)

    def move(self, delta: float) -> None:
        """Advance the position by the given elapsed time in seconds."""
        self.position += self.velocity * delta


movement = Movement(pygame.Vector2(100, 300), pygame.Vector2(60, 0))

def movement_to_data(movement: Movement) -> dict:
    """Convert a movement component to JSON-compatible data."""
    return {
        "position": list(movement.position),
        "velocity": list(movement.velocity),
    }

def movement_from_data(data: dict) -> Movement:
    """Rebuild a movement component from saved coordinates."""
    return Movement(
        pygame.Vector2(data["position"]),
        pygame.Vector2(data["velocity"]),
    )

original = Movement(pygame.Vector2(100, 300), pygame.Vector2(60, -20))
while True:
    n = int(input("""Which Save File Should Be Used
    1 | 2 | 3:\n"""))
    if n >= 4:
        print("Invalid Number")
    else:
        break

def save_game(filename="save" + str(n) + ".json"):
    data = {
        "calendar": {
            "day": calendar.day,
            "seconds": calendar.seconds,
        },
        "simulation": {
            "seconds": simulation.seconds,
            "updates": simulation.updates,
            "fast": simulation.fast,
            "days": simulation.days,
            "populations": simulation.populations,
            "sicks": simulation.sicks,
            "deads": simulation.deads,
            "healeds": simulation.healeds,
            "healthys": simulation.healthys,
        },
        "circles": [
            {
                "x": circle.x,
                "y": circle.y,
                "velocity_x": circle.velocity_x,
                "velocity_y": circle.velocity_y,
                "dead": circle.dead,
                "infected": circle.infected,
                "immune": circle.immune,
                "recovered": circle.recovered,
            }
            for circle in circles
        ],
    }

    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


def load_game(filename="save" + str(n) + ".json"):
    global circles

    with open(filename, "r", encoding="utf-8") as file:
        data = json.load(file)

    calendar.day = data["calendar"]["day"]
    calendar.seconds = data["calendar"]["seconds"]

    saved_simulation = data["simulation"]
    simulation.seconds = saved_simulation["seconds"]
    simulation.updates = saved_simulation["updates"]
    simulation.fast = saved_simulation["fast"]

    for name in ("days", "populations", "sicks", "deads", "healeds", "healthys"):
        setattr(simulation, name, saved_simulation[name])

        circles = [
            Circle(
                item["x"],
                item["y"],
                item["velocity_x"],
                item["velocity_y"],
                item["dead"],
                item["infected"],
                item["immune"],
                item["recovered"],
            )
            for item in data["circles"]
        ]


class Simulation:
    def __init__(self) -> None:
        """Set the starting values for this simulation."""
        self.paused = False
        self.updates = 0
        self.fast = False
        self.seconds = 0.0
        self.days = []
        self.populations = []
        self.sicks = []
        self.deads = []
        self.healeds = []
        self.healthys = []


    def data_write(self):
        with open("data.csv", "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["day", "population", "sick", "dead", "healed", "healthy"])
            writer.writerows(zip(
                self.days, self.populations, self.sicks,
                self.deads, self.healeds, self.healthys
            ))

    def data_show(self):
        plt.plot(self.days, self.populations, label = "population", color = "black")
        plt.plot(self.days, self.sicks, label = "sick", color = "green")
        plt.plot(self.days, self.deads, label = "dead", color = "grey")
        plt.plot(self.days, self.healeds, label = "recovered", color = "blue")
        plt.plot(self.days, self.healthys, label = "healthy", color = "skyblue")
        plt.xlabel("Day")
        plt.ylabel("Population")
        plt.show()


simulation = Simulation()

class Calendar:
    def __init__(self) -> None:
        """Set the starting values for this calendar."""
        self.day = 0
        self.seconds = 0.0


calendar = Calendar()


class Circle:
    def __init__(self, x: float, y: int, velocity_x: float, velocity_y: float, dead: bool, infected: bool, immune: bool,
                 recovered: bool) -> None:
        """Set the starting values for this circle."""
        self.x = x
        self.y = y
        self.velocity_x = velocity_x
        self.velocity_y = velocity_y
        self.dead = dead
        self.infected = infected
        self.immune = immune
        self.recovered = recovered

    def move(self, delta: float, width: int, radius: int, height: int) -> None:
        if self.dead:
            self.velocity_x = 0
            self.velocity_y = 0
        """Move horizontally and bounce at the walls."""
        self.x += self.velocity_x * delta
        self.y += self.velocity_y * delta
        # Limit the centre so the circle stays inside the window.
        right_wall = width - radius
        if self.x < radius:
            self.x = radius
            self.velocity_x *= -1
        elif self.x > right_wall:
            self.x = right_wall
            self.velocity_x *= -1
        bottom_wall  = height - radius
        if self.y < radius:
            self.y = radius
            self.velocity_y *= -1
        elif self.y > bottom_wall:
            self.y = bottom_wall
            self.velocity_y *= -1

    def distance_to(self, other):
        return math.hypot(self.x - other.x, self.y - other.y)

population = int(input("How big is the population:"))

touching = set()
close = set()
dead = set()
unhealthy = set()
healed = set()
healthy = set()
total = population

circles = []
for index in range(population):
    sick = random.random()
    immune = random.random()
    if sick < 0.01:
        circle = Circle(random.randint(8, 792), random.randint(8, 592), random.randint(-60, 60), random.randint(-60, 60), False, True, False, False)
    elif immune < 0.01:
        circle = Circle(random.randint(8, 792), random.randint(8, 592), random.randint(-60, 60), random.randint(-60, 60), False, False, True, False)
    else:
        circle = Circle(random.randint(8, 792), random.randint(8, 592), random.randint(-60, 60), random.randint(-60, 60), False, False, False, False)
    circles.append(circle)

def run_sim():
    # Handle a press once when its event arrives.
    for event in events:
        # Use the same flag that controls the main loop.
        global running
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_f:
                simulation.fast = not simulation.fast
                print("fast")
            if event.key == pygame.K_SPACE:
                simulation.paused = not simulation.paused
                print("paused")
            if event.key == pygame.K_q:
                running = False
            if event.key == pygame.K_d:
                was_paused = simulation.paused
                simulation.paused = True
                try:
                    simulation.data_show()  # plt.show(block=True)
                finally:
                    simulation.paused = was_paused
                    clock.tick(60)
                return
            if event.key == pygame.K_s:
                save_game()
                print("Game saved")
            if event.key == pygame.K_l:
                save = int(input("""Which File Would You Like To Load?
                1 | 2 | 3\n"""))
                if save == 1:
                    try:
                        save_game()
                        load_game("save1.json")
                        print("Game loaded")
                    except FileNotFoundError:
                        print("No save file found")
                elif save == 2:
                    try:
                        save_game()
                        load_game("save2.json")
                        print("Game loaded")
                    except FileNotFoundError:
                        print("No save file found")
                elif save == 3:
                    try:
                        save_game()
                        load_game("save3.json")
                        print("Game loaded")
                    except FileNotFoundError:
                        print("No save file found")
                else:
                    print("Invalid Input")
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                print(event.pos)
        # Advance the simulation only while it is running.
    if not simulation.paused:
        if simulation.fast:
            multiplier = 4
        else:
            multiplier = 1
        simulation.updates += 1
        # Check whether a key is still held this frame.
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            pygame.draw.circle(screen, "white", (40, 60), 10)
        """Handle simulation input and draw the current frame."""
        touching.clear()
        close.clear()
        # Move the circles before measuring the current distances.
        delta = clock.get_time() / 1000
        simulation.seconds += delta * multiplier
        calendar.seconds += delta * multiplier
        pygame.display.set_caption(f"{simulation.seconds:.1f} seconds")
        # Update the position before drawing.
        movement.move(delta)
        # Count every completed day and carry over the unused time.
        while calendar.seconds >= 5:
            calendar.seconds -= 5
            calendar.day += 1
        # pygame.display.set_caption(f"Day {calendar.day}")
        # Render the text as a surface before copying it to the screen.
        label = font.render(f"Day {calendar.day}", True, "white")
        screen.blit(label, (10, 10))
        for index in range(len(circles)):
            circle = circles[index]
            speed = circle.velocity_x
            circle.x += speed * delta * multiplier
        distances = []
        # Start the inner loop one position later so each pair is measured once.
        for first_index in range(len(circles)):
            first_circle = circles[first_index]
            for second_index in range(first_index + 1, len(circles)):
                second_circle = circles[second_index]
                if first_circle.distance_to(second_circle) <= 20:
                    if first_circle.infected == True or second_circle.infected == True:
                        touching.add(first_circle)
                        touching.add(second_circle)
                if first_circle.distance_to(second_circle) <= 50:
                    if first_circle.infected == True or second_circle.infected == True:
                        close.add(first_circle)
                        close.add(second_circle)
                distance = first_circle.distance_to(second_circle)
                distances.append(distance)
        for circle in circles:
            circle.move(delta, screen.get_width(), 10, screen.get_height())
            if circle.infected == True:
                die = random.random()
                recover = random.random()
                if die < 0.001:
                    dead.add(circle)
                    circle.dead = True
                    circle.infected = False
                if recover < 0.001 and circle.infected == True:
                    circle.infected = False
                    circle.recovered = True
                    healed.add(circle)
            if circle.dead == True:
                color = "grey"
            elif circle.immune == True:
                color = "white"
            elif circle.recovered == True:
                color = "blue"
            elif circle.infected == True:
                color = "green"
            elif circle in touching:
                if circle.dead == True:
                    pass
                elif circle.immune == True:
                    pass
                elif circle.recovered == True:
                    pass
                else:
                    sick = random.random()
                    if sick < 1:
                        circle.infected = True
                        color = "green"
                        unhealthy.add(circle)
                    else:
                        color = "red"
            elif circle in close:
                if circle.dead == True:
                    pass
                elif circle.immune == True:
                    pass
                elif circle.recovered == True:
                    pass
                else:
                    sick = random.random()
                    if sick < 0.50:
                        circle.infected = True
                        color = "green"
                        unhealthy.add(circle)
                    else:
                        color = "yellow"
            else:
                color = "skyblue"
                healthy.add(circle)
            pygame.draw.circle(screen, color, (circle.x, circle.y), 10)
        if not simulation.days or simulation.days[-1] != calendar.day:
            simulation.days.append(calendar.day)
            simulation.populations.append(sum(not circle.dead for circle in circles))
            simulation.sicks.append(sum(circle.infected for circle in circles))
            simulation.deads.append(sum(circle.dead for circle in circles))
            simulation.healeds.append(sum(circle.recovered for circle in circles))
            simulation.healthys.append(sum(
                not circle.infected and not circle.dead and not circle.recovered
                for circle in circles
            ))
            simulation.data_write()

# Prepare Pygame and create the drawing surface.
# Initialize Pygame before creating the window or using its modules.
pygame.init()
# Create the font once after Pygame is initialized.
font = pygame.font.Font(None, 28)
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Infection")
clock = pygame.time.Clock()
running = True

while running:
    # Handle the window's events each frame.
    # Read the event queue once so the loop and run_sim share the same events.
    events = pygame.event.get()
    for event in events:
        if event.type == pygame.QUIT:
            running = False

    # Clear the old frame, then draw the new one.
    # Clear the previous frame before drawing the next one.
    screen.fill((30, 30, 40))
    run_sim()
    pygame.display.flip()
    clock.tick(60)  # Limit the loop to 60 frames per second.

save_game()
pygame.quit()