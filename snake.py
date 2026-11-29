
import pygame
import random

pygame.init()


WIDTH = 600
HEIGHT = 600
CELL = 20

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game")

clock = pygame.time.Clock()


BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
WHITE = (255, 255, 255)


snake = [(300, 300), (280, 300), (260, 300)]


direction = (CELL, 0)


def create_food():
    while True:
        x = random.randrange(0, WIDTH, CELL)
        y = random.randrange(40, HEIGHT, CELL)

      
        if (x, y) not in snake:
            return (x, y)

food = create_food()


score = 0
level = 1
speed = 10


font = pygame.font.SysFont(None, 30)

running = True
game_over = False

while running:

    # Check events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # Control snake with arrow keys
        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_UP and direction != (0, CELL):
                direction = (0, -CELL)

            elif event.key == pygame.K_DOWN and direction != (0, -CELL):
                direction = (0, CELL)

            elif event.key == pygame.K_LEFT and direction != (CELL, 0):
                direction = (-CELL, 0)

            elif event.key == pygame.K_RIGHT and direction != (-CELL, 0):
                direction = (CELL, 0)

    if not game_over:

        # Calculate new snake head position
        head_x = snake[0][0] + direction[0]
        head_y = snake[0][1] + direction[1]

        new_head = (head_x, head_y)

        # Check wall collision
        if (head_x < 0 or head_x >= WIDTH or
                head_y < 40 or head_y >= HEIGHT):
            game_over = True

        # Check collision with snake body
        elif new_head in snake[:-1]:
            game_over = True

        else:

            # Add new head
            snake.insert(0, new_head)

            # Check if snake eats food
            if new_head == food:

                score += 1

                # Increase level every 4 foods
                if score % 4 == 0:
                    level += 1
                    speed += 3

                # Generate new food
                food = create_food()

            else:
                # Remove last part of snake
                snake.pop()

    # Draw background
    screen.fill(BLACK)

    # Draw score and level
    score_text = font.render(
        "Score: " + str(score), True, WHITE
    )

    level_text = font.render(
        "Level: " + str(level), True, WHITE
    )

    screen.blit(score_text, (20, 10))
    screen.blit(level_text, (450, 10))

    if not game_over:

        # Draw snake
        for part in snake:
            pygame.draw.rect(
                screen, GREEN,
                (part[0], part[1], CELL, CELL)
            )

        # Draw food
        pygame.draw.rect(
            screen, RED,
            (food[0], food[1], CELL, CELL)
        )

    else:

        # Show game over message
        text = font.render("GAME OVER", True, RED)
        screen.blit(text, (220, 280))

        final_score = font.render(
            "Final Score: " + str(score), True, WHITE
        )
        screen.blit(final_score, (210, 320))

    pygame.display.update()

    # Control game speed
    clock.tick(speed)

pygame.quit()
