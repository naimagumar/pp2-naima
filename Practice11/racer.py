
import pygame
import random
import sys

pygame.init()

# Window settings
WIDTH = 600
HEIGHT = 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Racer Game")

clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 35)

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (90, 90, 90)
YELLOW = (255, 220, 0)
BLUE = (0, 100, 255)
RED = (220, 0, 0)
GREEN = (0, 200, 0)

# Player settings
player = pygame.Rect(270, 550, 50, 80)
player_speed = 6

# Enemy settings
enemy = pygame.Rect(270, 100, 50, 80)
enemy_speed = 4

# Coin settings
coins = []
coin_types = [
    {"color": YELLOW, "points": 1},
    {"color": WHITE, "points": 3},
    {"color": (255, 150, 0), "points": 5}
]

score = 0
running = True
game_over = False

# Create a new coin
def create_coin():
    coin_type = random.choice(coin_types)
    x = random.randint(50, WIDTH - 70)
    y = -30

    coins.append({
        "rect": pygame.Rect(x, y, 25, 25),
        "color": coin_type["color"],
        "points": coin_type["points"]
    })

coin_timer = 0

while running:
    screen.fill(GRAY)

    # Draw road
    pygame.draw.rect(screen, BLACK, (100, 0, 400, HEIGHT))

    # Draw road lines
    for y in range(0, HEIGHT, 100):
        pygame.draw.rect(screen, WHITE, (295, y, 10, 50))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    if not game_over:
        # Move player
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT] and player.left > 100:
            player.x -= player_speed

        if keys[pygame.K_RIGHT] and player.right < 500:
            player.x += player_speed

        if keys[pygame.K_UP] and player.top > 0:
            player.y -= player_speed

        if keys[pygame.K_DOWN] and player.bottom < HEIGHT:
            player.y += player_speed

        # Move enemy
        enemy.y += enemy_speed

        if enemy.top > HEIGHT:
            enemy.y = -100
            enemy.x = random.randint(120, 430)

        # Generate coins randomly
        coin_timer += 1

        if coin_timer >= 60:
            create_coin()
            coin_timer = 0

        # Move coins and check collisions
        for coin in coins[:]:
            coin["rect"].y += 4

            if player.colliderect(coin["rect"]):
                score += coin["points"]
                coins.remove(coin)

                # Increase enemy speed every 5 points
                enemy_speed = 4 + (score // 5)

            elif coin["rect"].top > HEIGHT:
                coins.remove(coin)

        # Check collision with enemy
        if player.colliderect(enemy):
            game_over = True

        # Draw player and enemy
        pygame.draw.rect(screen, BLUE, player)
        pygame.draw.rect(screen, RED, enemy)

        # Draw coins
        for coin in coins:
            pygame.draw.ellipse(
                screen, coin["color"], coin["rect"]
            )

        # Display score
        score_text = font.render(
            f"Score: {score}", True, WHITE
        )
        screen.blit(score_text, (10, 10))

        speed_text = font.render(
            f"Enemy speed: {enemy_speed}", True, WHITE
        )
        screen.blit(speed_text, (10, 45))

    else:
        # Display game over message
        text = font.render("GAME OVER", True, RED)
        screen.blit(text, (220, 300))

        score_text = font.render(
            f"Final score: {score}", True, WHITE
        )
        screen.blit(score_text, (210, 350))

    pygame.display.update()
    clock.tick(60)

pygame.quit()
sys.exit()
