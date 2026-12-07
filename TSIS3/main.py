import pygame
import sys

from persistence import load_settings, save_settings, load_leaderboard, add_result
from racer import RacerGame, WIDTH, HEIGHT
from ui import UI

pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Racer Game")
clock = pygame.time.Clock()

font = pygame.font.SysFont("arial", 25)
small_font = pygame.font.SysFont("arial", 18)

ui = UI(screen)

settings = load_settings()
state = "menu"
player_name = ""
game = None
saved_result = False
running = True


def start_game():
    global game, state, saved_result
    game = RacerGame(settings)
    saved_result = False
    state = "game"
    pygame.key.stop_text_input()


while running:
    dt = clock.tick(60) / 1000
    mouse = pygame.mouse.get_pos()
    clicked = False

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif state == "name":
            if event.type == pygame.TEXTINPUT:
                if len(player_name) < 16:
                    player_name += event.text

            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    if player_name.strip():
                        start_game()

                elif event.key == pygame.K_BACKSPACE:
                    player_name = player_name[:-1]

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                clicked = True

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            clicked = True

    if state == "menu":
        buttons = ui.menu(mouse)

        if clicked:
            if buttons[0].collidepoint(mouse):
                player_name = ""
                state = "name"
                pygame.key.start_text_input()

            elif buttons[1].collidepoint(mouse):
                state = "leaderboard"

            elif buttons[2].collidepoint(mouse):
                state = "settings"

            elif buttons[3].collidepoint(mouse):
                running = False

    elif state == "name":
        start_button = ui.name_entry(mouse, player_name)

        if clicked and start_button.collidepoint(mouse):
            if player_name.strip():
                start_game()

    elif state == "settings":
        rows = ui.settings(mouse, settings)

        if clicked:
            for rect, key in rows:
                if rect.collidepoint(mouse):
                    if key == "sound":
                        settings["sound"] = not settings["sound"]

                    elif key == "color":
                        colors = ["blue", "red", "green", "yellow"]
                        current = colors.index(settings["car_color"])
                        settings["car_color"] = colors[(current + 1) % 4]

                    elif key == "difficulty":
                        levels = ["easy", "normal", "hard"]
                        current = levels.index(settings["difficulty"])
                        settings["difficulty"] = levels[(current + 1) % 3]

                    elif key == "back":
                        state = "menu"

                    save_settings(settings)

    elif state == "leaderboard":
        back_button = ui.leaderboard(mouse, load_leaderboard())

        if clicked and back_button.collidepoint(mouse):
            state = "menu"

    elif state == "game":
        game.update(dt)
        game.draw(screen, font, small_font)

        if game.finished:
            if not saved_result:
                bonus = 100 if game.distance >= 1000 else 0
                final_score = game.score + bonus

                add_result(
                    player_name,
                    final_score,
                    game.distance,
                    game.coins_collected
                )

                game.score = final_score
                saved_result = True

            state = "over"

    elif state == "over":
        retry_button, menu_button = ui.game_over(
            mouse,
            game.score,
            game.distance,
            game.coins_collected
        )

        if clicked:
            if retry_button.collidepoint(mouse):
                start_game()

            elif menu_button.collidepoint(mouse):
                state = "menu"

    pygame.display.flip()

pygame.quit()
sys.exit()
