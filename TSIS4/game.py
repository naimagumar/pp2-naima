import random
import pygame

WIDTH = 600
HEIGHT = 640
CELL = 20
TOP = 40

BLACK = (15, 15, 20)
WHITE = (245, 245, 245)
GREEN = (0, 200, 0)
RED = (220, 40, 40)
YELLOW = (255, 220, 0)
BLUE = (40, 120, 255)
PURPLE = (170, 70, 220)
DARK_RED = (100, 0, 20)
GRAY = (90, 90, 100)


class SnakeGame:
    def __init__(self, snake_color, personal_best):
        self.snake = [(300, 300), (280, 300), (260, 300)]
        self.direction = "RIGHT"
        self.next_direction = "RIGHT"
        self.score = 0
        self.level = 1
        self.speed = 10
        self.food_eaten = 0
        self.snake_color = tuple(snake_color)
        self.personal_best = personal_best

        # Create obstacles before generating food because random_empty() checks them.
        self.obstacles = []
        self.food = self.make_item()
        self.poison = None
        self.powerup = None
        self.powerup_start = 0
        self.powerup_end = 0
        self.powerup_kind = None
        self.shield = False

        self.poison_timer = pygame.time.get_ticks()
        self.power_timer = pygame.time.get_ticks()
        self.game_over = False
        self.move_timer = 0

    def random_position(self):
        while True:
            x = random.randrange(0, WIDTH, CELL)
            y = random.randrange(TOP, HEIGHT, CELL)
            point = (x, y)

            if point not in self.snake and point not in self.obstacles:
                if self.food["position"] != point if hasattr(self, "food") else True:
                    return point

    def make_item(self):
        points = random.choice([1, 2, 5])
        color = {1: RED, 2: YELLOW, 5: BLUE}[points]
        return {
            "position": self.random_empty(),
            "points": points,
            "color": color,
            "time": pygame.time.get_ticks()
        }

    def random_empty(self):
        while True:
            point = (
                random.randrange(0, WIDTH, CELL),
                random.randrange(TOP, HEIGHT, CELL)
            )
            if point not in self.snake and point not in self.obstacles:
                return point

    def make_obstacles(self):
        self.obstacles = []
        head_x, head_y = self.snake[0]
        free_cells = []

        for x in range(0, WIDTH, CELL):
            for y in range(TOP, HEIGHT, CELL):
                point = (x, y)

                if point in self.snake:
                    continue
                if point == self.food["position"]:
                    continue
                if point == self.poison:
                    continue
                if self.powerup and point == self.powerup["position"]:
                    continue

                # Leave a safe space around the snake.
                if abs(x - head_x) <= CELL * 2 and abs(y - head_y) <= CELL * 2:
                    continue

                free_cells.append(point)

        random.shuffle(free_cells)
        self.obstacles = free_cells[:3 + self.level]

    def change_direction(self, key):
        directions = {
            pygame.K_UP: "UP",
            pygame.K_DOWN: "DOWN",
            pygame.K_LEFT: "LEFT",
            pygame.K_RIGHT: "RIGHT"
        }

        if key not in directions:
            return

        new_direction = directions[key]
        opposite = {
            "UP": "DOWN",
            "DOWN": "UP",
            "LEFT": "RIGHT",
            "RIGHT": "LEFT"
        }

        if new_direction != opposite[self.direction]:
            self.next_direction = new_direction

    def move(self):
        if self.game_over:
            return

        self.direction = self.next_direction
        x, y = self.snake[0]

        if self.direction == "UP":
            y -= CELL
        elif self.direction == "DOWN":
            y += CELL
        elif self.direction == "LEFT":
            x -= CELL
        else:
            x += CELL

        new_head = (x, y)
        eating = new_head == self.food["position"]
        body = self.snake if eating else self.snake[:-1]

        hit_wall = x < 0 or x >= WIDTH or y < TOP or y >= HEIGHT
        hit_body = new_head in body
        hit_obstacle = new_head in self.obstacles

        if hit_wall or hit_body or hit_obstacle:
            if self.shield:
                self.shield = False
                return
            self.game_over = True
            return

        self.snake.insert(0, new_head)

        if eating:
            self.score += self.food["points"]
            self.food_eaten += 1
            self.food = self.make_item()

            if self.food_eaten % 4 == 0:
                self.level += 1
                self.speed += 2

                if self.level >= 3:
                    self.make_obstacles()
        else:
            self.snake.pop()

        if self.poison and new_head == self.poison:
            self.snake = self.snake[:-2]
            self.poison = None

            if len(self.snake) <= 1:
                self.game_over = True

        if self.powerup and new_head == self.powerup["position"]:
            kind = self.powerup["kind"]
            now = pygame.time.get_ticks()

            if kind == "Shield":
                self.shield = True
            elif kind == "Speed" or kind == "Slow":
                self.powerup_kind = kind
                self.powerup_start = now
                self.powerup_end = now + 5000

            self.powerup = None

    def update_timers(self):
        now = pygame.time.get_ticks()

        if now - self.food["time"] >= 5000:
            self.food = self.make_item()

        if self.poison is None and now - self.poison_timer >= 7000:
            self.poison = self.random_empty()
            self.poison_timer = now

        if self.powerup is None and now - self.power_timer >= 10000:
            self.powerup = {
                "position": self.random_empty(),
                "kind": random.choice(["Speed", "Slow", "Shield"]),
                "time": now
            }
            self.power_timer = now

        if self.powerup and now - self.powerup["time"] >= 8000:
            self.powerup = None

    def current_speed(self):
        now = pygame.time.get_ticks()

        if now < self.powerup_end:
            if self.powerup_kind == "Speed":
                return self.speed + 5
            if self.powerup_kind == "Slow":
                return max(5, self.speed - 5)

        self.powerup_kind = None
        return self.speed

    def draw(self, screen, font, show_grid):
        screen.fill(BLACK)

        if show_grid:
            for x in range(0, WIDTH, CELL):
                pygame.draw.line(screen, (35, 35, 42), (x, TOP), (x, HEIGHT))
            for y in range(TOP, HEIGHT, CELL):
                pygame.draw.line(screen, (35, 35, 42), (0, y), (WIDTH, y))

        pygame.draw.rect(screen, WHITE, (0, TOP - 2, WIDTH, 2))

        for block in self.obstacles:
            pygame.draw.rect(screen, GRAY, (block[0], block[1], CELL, CELL))

        pygame.draw.rect(
            screen, self.food["color"],
            (self.food["position"][0], self.food["position"][1], CELL, CELL)
        )

        if self.poison:
            pygame.draw.rect(screen, DARK_RED, (self.poison[0], self.poison[1], CELL, CELL))

        if self.powerup:
            colors = {"Speed": PURPLE, "Slow": BLUE, "Shield": WHITE}
            pos = self.powerup["position"]
            pygame.draw.rect(screen, colors[self.powerup["kind"]], (pos[0], pos[1], CELL, CELL))

        for part in self.snake:
            pygame.draw.rect(screen, self.snake_color, (part[0], part[1], CELL, CELL))

        info = (
            f"Score: {self.score}   Level: {self.level}   "
            f"Best: {self.personal_best}   Power: "
            f"{'Shield' if self.shield else self.powerup_kind if pygame.time.get_ticks() < self.powerup_end else 'None'}"
        )
        screen.blit(font.render(info, True, WHITE), (10, 8))
