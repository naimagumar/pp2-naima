
import pygame

pygame.init()

# Window settings
WIDTH = 900
HEIGHT = 600
TOOLBAR_HEIGHT = 80

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Paint Application")

clock = pygame.time.Clock()

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 200, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (160, 32, 240)
ORANGE = (255, 140, 0)
PINK = (255, 105, 180)

# Create drawing canvas
canvas = pygame.Surface((WIDTH, HEIGHT - TOOLBAR_HEIGHT))
canvas.fill(WHITE)

# Available tools
tool = "pencil"

# Selected color
color = BLACK

# Drawing settings
drawing = False
start_pos = None
last_pos = None
current_pos = None

# Brush size
brush_size = 5

# Font
font = pygame.font.SysFont(None, 25)

# Color buttons
colors = [
    (BLACK, 10),
    (RED, 55),
    (GREEN, 100),
    (BLUE, 145),
    (YELLOW, 190),
    (PURPLE, 235),
    (ORANGE, 280),
    (PINK, 325)
]

running = True

while running:

    # Mouse position
    mouse_pos = pygame.mouse.get_pos()

    for event in pygame.event.get():

        # Close application
        if event.type == pygame.QUIT:
            running = False

        # Mouse button pressed
        if event.type == pygame.MOUSEBUTTONDOWN:

            x, y = event.pos

            # Check toolbar buttons
            if y < TOOLBAR_HEIGHT:

                # Select colors
                for c, button_x in colors:
                    if button_x <= x <= button_x + 35:
                        if 10 <= y <= 45:
                            color = c

                # Select tools
                if 400 <= x <= 470:
                    tool = "pencil"

                elif 480 <= x <= 550:
                    tool = "rectangle"

                elif 560 <= x <= 630:
                    tool = "circle"

                elif 640 <= x <= 710:
                    tool = "eraser"

            else:
                # Start drawing
                drawing = True
                start_pos = (x, y - TOOLBAR_HEIGHT)
                last_pos = start_pos
                current_pos = start_pos

        # Mouse button released
        if event.type == pygame.MOUSEBUTTONUP:

            if drawing:

                x, y = event.pos
                end_pos = (x, y - TOOLBAR_HEIGHT)

                # Draw rectangle
                if tool == "rectangle":
                    rect = pygame.Rect(
                        start_pos[0],
                        start_pos[1],
                        end_pos[0] - start_pos[0],
                        end_pos[1] - start_pos[1]
                    )

                    rect.normalize()
                    pygame.draw.rect(canvas, color, rect, 3)

                # Draw circle
                elif tool == "circle":
                    dx = end_pos[0] - start_pos[0]
                    dy = end_pos[1] - start_pos[1]

                    radius = int((dx ** 2 + dy ** 2) ** 0.5)

                    pygame.draw.circle(
                        canvas, color, start_pos, radius, 3
                    )

            drawing = False
            last_pos = None

        # Mouse movement
        if event.type == pygame.MOUSEMOTION and drawing:

            x, y = event.pos

            if y >= TOOLBAR_HEIGHT:

                current_pos = (x, y - TOOLBAR_HEIGHT)

                # Pencil drawing
                if tool == "pencil":
                    pygame.draw.line(
                        canvas, color, last_pos,
                        current_pos, brush_size
                    )

                # Eraser
                elif tool == "eraser":
                    pygame.draw.line(
                        canvas, WHITE, last_pos,
                        current_pos, 20
                    )

                last_pos = current_pos

    # Draw background
    screen.fill((200, 200, 200))

    # Draw toolbar
    pygame.draw.rect(
        screen, (220, 220, 220),
        (0, 0, WIDTH, TOOLBAR_HEIGHT)
    )

    # Draw color buttons
    for c, button_x in colors:
        pygame.draw.rect(
            screen, c,
            (button_x, 10, 35, 35)
        )

    # Draw tool buttons
    tools = [
        ("Pencil", 400),
        ("Rect", 480),
        ("Circle", 560),
        ("Eraser", 640)
    ]

    for name, x in tools:
        pygame.draw.rect(
            screen, WHITE,
            (x, 10, 70, 35)
        )

        text = font.render(name, True, BLACK)
        screen.blit(text, (x + 5, 20))

    # Show selected tool
    tool_text = font.render(
        "Tool: " + tool, True, BLACK
    )
    screen.blit(tool_text, (740, 20))

    # Display canvas
    screen.blit(canvas, (0, TOOLBAR_HEIGHT))

    pygame.display.update()

    clock.tick(60)

pygame.quit()
