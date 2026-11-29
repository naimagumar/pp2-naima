
import pygame
import random

pygame.init()


WIDTH = 600
HEIGHT = 700

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Racer Game")

clock = pygame.time.Clock()


WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (90, 90, 90)
GREEN = (30, 130, 30)
RED = (220, 0, 0)
BLUE = (0, 100, 255)
YELLOW = (255, 220, 0)


player_x = 275
player_y = 550
player_width = 50
player_height = 90
player_speed = 6


enemy_x = random.randint(180, 370)
enemy_y = -100
enemy_speed = 5


coin_x = random.randint(180, 400)
coin_y = -300
coin_radius = 12


coins = 0
font = pygame.font.SysFont(None, 36)

running = True
game_over = False

while running:

   
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    if not game_over:

        # Get keyboard buttons
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT] and player_x > 150:
            player_x -= player_speed

        if keys[pygame.K_RIGHT] and player_x < 400:
            player_x += player_speed

        # Move enemy car
        enemy_y += enemy_speed

        # Move coin
        coin_y += 5

        # Create a new enemy when it leaves the screen
        if enemy_y > HEIGHT:
            enemy_y = -100
            enemy_x = random.randint(180, 370)

        # Create a new coin when it leaves the screen
        if coin_y > HEIGHT:
            coin_y = -random.randint(150, 400)
            coin_x = random.randint(170, 410)

        # Draw background
        screen.fill(GREEN)

        # Draw road
        pygame.draw.rect(screen, GRAY, (130, 0, 340, HEIGHT))

        # Draw road lines
        for y in range(0, HEIGHT, 100):
            pygame.draw.rect(screen, WHITE, (295, y, 10, 50))

        # Draw player car
        player_rect = pygame.Rect(
            player_x, player_y, player_width, player_height
        )
        pygame.draw.rect(screen, BLUE, player_rect)

        # Draw enemy car
        enemy_rect = pygame.Rect(
            enemy_x, enemy_y, 50, 90
        )
        pygame.draw.rect(screen, RED, enemy_rect)

        # Draw coin
        pygame.draw.circle(
            screen, YELLOW, (coin_x, coin_y), coin_radius
        )

        # Check coin collision
        coin_rect = pygame.Rect(
            coin_x - coin_radius,
            coin_y - coin_radius,
            coin_radius * 2,
            coin_radius * 2
        )

        if player_rect.colliderect(coin_rect):
            coins += 1
            coin_y = -random.randint(150, 400)
            coin_x = random.randint(170, 410)

        # Check collision with enemy
        if player_rect.colliderect(enemy_rect):
            game_over = True

        # Show coin counter
        score_text = font.render(
            "Coins: " + str(coins), True, WHITE
        )
        screen.blit(score_text, (440, 20))

    else:
        # Game over screen
        text = font.render("GAME OVER", True, WHITE)
        screen.fill(BLACK)
        screen.blit(text, (220, 300))

        score_text = font.render(
            "Coins collected: " + str(coins), True, YELLOW
        )
        screen.blit(score_text, (170, 350))

    pygame.display.update()
    clock.tick(60)

pygame.quit()
