
import pygame
import random
import sys

pygame.init()

# Window settings
WIDTH = 600
HEIGHT = 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game")

clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 35)

# Colors
BLACK = (0, 0, 0)
GREEN = (0, 200, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
BLUE = (0, 100, 255)

# Snake settings
snake = [(300, 300), (280, 300), (260, 300)]
direction = "RIGHT"
new_direction = "RIGHT"

block_size = 20
score = 0

# Different food types and their points
food_types = [
    {"color": RED, "points": 1},
    {"color": YELLOW, "points": 2},
    {"color": BLUE, "points": 5}
]

# Create random food
def create_food():
    x = random.randrange(0, WIDTH, block_size)
    y = random.randrange(0, HEIGHT, block_size)

    food_type = random.choice(food_types)

    return {
        "position": (x, y),
        "color": food_type["color"],
        "points": food_type["points"],
        "time": pygame.time.get_ticks()
    }

food = create_food()

running = True
game_over = False

while running:
    screen.fill(BLACK)

    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and direction != "DOWN":
                new_direction = "UP"

            elif event.key == pygame.K_DOWN and direction != "UP":
                new_direction = "DOWN"

            elif event.key == pygame.K_LEFT and direction != "RIGHT":
                new_direction = "LEFT"

            elif event.key == pygame.K_RIGHT and direction != "LEFT":
                new_direction = "RIGHT"

    if not game_over:
        # Update snake direction
        direction = new_direction

        # Calculate new head position
        head_x, head_y = snake[0]

        if direction == "UP":
            head_y -= block_size
        elif direction == "DOWN":
            head_y += block_size
        elif direction == "LEFT":
            head_x -= block_size
        elif direction == "RIGHT":
            head_x += block_size

        new_head = (head_x, head_y)

        # Check if snake eats food
        eating = new_head == food["position"]

        # Check collision with walls
        if (head_x < 0 or head_x >= WIDTH or
                head_y < 0 or head_y >= HEIGHT):
            game_over = True

        # Check collision with snake body
        body_to_check = snake if eating else snake[:-1]

        if new_head in body_to_check:
            game_over = True

        if not game_over:
            snake.insert(0, new_head)

            if eating:
                score += food["points"]
                food = create_food()
            else:
                snake.pop()

        # Food disappears after 5 seconds
        current_time = pygame.time.get_ticks()

        if current_time - food["time"] >= 5000:
            food = create_food()

        # Draw food
        pygame.draw.rect(
            screen,
            food["color"],
            (food["position"][0], food["position"][1],
             block_size, block_size)
        )

        # Draw snake
        for segment in snake:
            pygame.draw.rect(
                screen, GREEN,
                (segment[0], segment[1],
                 block_size, block_size)
            )

        # Display score
        score_text = font.render(
            f"Score: {score}", True, WHITE
        )
        screen.blit(score_text, (10, 10))

        # Display food timer
        remaining_time = max(
            0, 5 - (current_time - food["time"]) // 1000
        )

        timer_text = font.render(
            f"Food time: {remaining_time}", True, WHITE
        )
        screen.blit(timer_text, (10, 45))

    else:
        # Display game over
        text = font.render("GAME OVER", True, RED)
        screen.blit(text, (220, 270))

        score_text = font.render(
            f"Final score: {score}", True, WHITE
        )
        screen.blit(score_text, (220, 320))

    pygame.display.update()
    clock.tick(10)

pygame.quit()
sys.exit()
