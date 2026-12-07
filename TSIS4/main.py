import json
import pygame
import sys

import db
from game import SnakeGame, WIDTH, HEIGHT, WHITE, BLACK, GREEN, RED, YELLOW, BLUE

pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("TSIS 4 - Snake Game")
clock = pygame.time.Clock()

font = pygame.font.SysFont("arial", 25)
small = pygame.font.SysFont("arial", 19)
title = pygame.font.SysFont("arial", 48, bold=True)

settings_file = "settings.json"

def load_settings():
    try:
        with open(settings_file, "r") as file:
            return json.load(file)
    except:
        return {"snake_color": [0, 200, 0], "grid": True, "sound": False}


def save_settings():
    with open(settings_file, "w") as file:
        json.dump(settings, file, indent=4)


def text(message, x, y, color=WHITE, font_size=None, center=False):
    use_font = font_size or font
    image = use_font.render(str(message), True, color)
    rect = image.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    screen.blit(image, rect)


def button(message, y):
    rect = pygame.Rect(190, y, 220, 48)
    pygame.draw.rect(screen, (55, 75, 95), rect, border_radius=8)
    text(message, rect.centerx, rect.centery, WHITE, font, True)
    return rect


def show_menu():
    screen.fill(BLACK)
    text("SNAKE GAME", WIDTH // 2, 100, GREEN, title, True)
    text("Enter your username:", WIDTH // 2, 190, WHITE, small, True)
    pygame.draw.rect(screen, (60, 60, 70), (150, 220, 300, 45), 2)
    text(username + ("|" if pygame.time.get_ticks() // 500 % 2 == 0 else ""),
         WIDTH // 2, 242, WHITE, font, True)

    return [
        button("Play", 300),
        button("Leaderboard", 360),
        button("Settings", 420),
        button("Quit", 480)
    ]


def show_leaderboard():
    screen.fill(BLACK)
    text("TOP 10", WIDTH // 2, 35, GREEN, title, True)
    text("RANK   USERNAME       SCORE   LEVEL   DATE", 25, 105, YELLOW, small)

    try:
        rows = db.get_leaderboard()
        if not rows:
            text("No scores yet", WIDTH // 2, 180, WHITE, font, True)

        for i, row in enumerate(rows):
            name, score, level, played = row
            date = played.strftime("%Y-%m-%d")
            text(f"{i+1}.  {name[:12]:12}  {score:5}    {level:2}    {date}",
                 25, 145 + i * 35, WHITE, small)
    except Exception as error:
        text("Database connection error", WIDTH // 2, 220, RED, font, True)
        print("Database error:", error)

    return button("Back", 565)


def show_settings():
    screen.fill(BLACK)
    text("SETTINGS", WIDTH // 2, 70, GREEN, title, True)
    grid_label = "Grid: ON" if settings["grid"] else "Grid: OFF"
    sound_label = "Sound: ON" if settings["sound"] else "Sound: OFF"
    color_label = "Snake color: " + str(settings["snake_color"])
    return [
        button(grid_label, 210),
        button(sound_label, 280),
        button(color_label, 350),
        button("Save & Back", 450)
    ]


def start_game():
    global game, state, personal_best
    try:
        personal_best = db.get_personal_best(username)
    except Exception as error:
        print("Database error:", error)
        personal_best = 0

    game = SnakeGame(settings["snake_color"], personal_best)
    state = "game"


settings = load_settings()
username = ""
personal_best = 0
game = None
state = "menu"
saved = False
running = True
db_message = ""

try:
    db.create_tables()
except Exception as error:
    print("Database connection error:", error)

while running:
    dt = clock.tick(60)
    mouse = pygame.mouse.get_pos()
    clicked = False

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif state == "menu" and event.type == pygame.TEXTINPUT:
            if len(username) < 50:
                username += event.text

        elif event.type == pygame.KEYDOWN:
            if state == "menu":
                if event.key == pygame.K_BACKSPACE:
                    username = username[:-1]
                elif event.key == pygame.K_RETURN and username.strip():
                    start_game()

            elif state == "game":
                game.change_direction(event.key)

            elif state == "over" and event.key == pygame.K_RETURN:
                start_game()

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            clicked = True

    if state == "menu":
        buttons = show_menu()

        if clicked:
            if buttons[0].collidepoint(mouse) and username.strip():
                start_game()
            elif buttons[1].collidepoint(mouse):
                state = "leaderboard"
            elif buttons[2].collidepoint(mouse):
                state = "settings"
            elif buttons[3].collidepoint(mouse):
                running = False

    elif state == "settings":
        buttons = show_settings()

        if clicked:
            if buttons[0].collidepoint(mouse):
                settings["grid"] = not settings["grid"]
            elif buttons[1].collidepoint(mouse):
                settings["sound"] = not settings["sound"]
            elif buttons[2].collidepoint(mouse):
                colors = [[0, 200, 0], [0, 120, 255], [255, 180, 0], [220, 50, 50]]
                current = colors.index(settings["snake_color"])
                settings["snake_color"] = colors[(current + 1) % len(colors)]
            elif buttons[3].collidepoint(mouse):
                save_settings()
                state = "menu"

    elif state == "leaderboard":
        back = show_leaderboard()
        if clicked and back.collidepoint(mouse):
            state = "menu"

    elif state == "game":
        game.move_timer += dt
        game.update_timers()

        step_time = 1000 // game.current_speed()
        if game.move_timer >= step_time:
            game.move()
            game.move_timer = 0

        game.draw(screen, font, settings["grid"])

        if game.game_over:
            state = "over"
            if not saved:
                try:
                    db.save_result(username, game.score, game.level)
                    personal_best = max(personal_best, game.score)
                except Exception as error:
                    print("Could not save result:", error)
                saved = True

    elif state == "over":
        screen.fill(BLACK)
        text("GAME OVER", WIDTH // 2, 100, RED, title, True)
        text("Player: " + username, WIDTH // 2, 200, WHITE, font, True)
        text("Score: " + str(game.score), WIDTH // 2, 245, WHITE, font, True)
        text("Level: " + str(game.level), WIDTH // 2, 290, WHITE, font, True)
        text("Personal best: " + str(max(personal_best, game.score)),
             WIDTH // 2, 335, YELLOW, font, True)
        retry = button("Retry", 420)
        menu = button("Main Menu", 480)

        if clicked:
            if retry.collidepoint(mouse):
                saved = False
                start_game()
            elif menu.collidepoint(mouse):
                saved = False
                state = "menu"

    pygame.display.flip()

pygame.quit()
sys.exit()
