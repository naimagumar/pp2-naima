
import pygame
import sys
import math

pygame.init()

# Window settings
WIDTH = 900
HEIGHT = 650
TOOLBAR_HEIGHT = 100

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Paint Application")

clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 25)

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 200, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)

# Selected settings
selected_shape = "square"
selected_color = BLACK

# Mouse settings
drawing = False
start_pos = None
end_pos = None

# Store drawn shapes
shapes = []

running = True

while running:

    # Draw background
    screen.fill(WHITE)

    # Draw toolbar
    pygame.draw.rect(
        screen, (200, 200, 200),
        (0, 0, WIDTH, TOOLBAR_HEIGHT)
    )

    # Display instructions
    text = font.render(
        "1: Square  2: Right Triangle  3: Equilateral Triangle  4: Rhombus",
        True, BLACK
    )
    screen.blit(text, (10, 10))

    color_text = font.render(
        "R: Red  G: Green  B: Blue  C: Clear",
        True, BLACK
    )
    screen.blit(color_text, (10, 40))

    # Handle events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # Select shape and color
        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_1:
                selected_shape = "square"

            elif event.key == pygame.K_2:
                selected_shape = "right_triangle"

            elif event.key == pygame.K_3:
                selected_shape = "equilateral_triangle"

            elif event.key == pygame.K_4:
                selected_shape = "rhombus"

            elif event.key == pygame.K_r:
                selected_color = RED

            elif event.key == pygame.K_g:
                selected_color = GREEN

            elif event.key == pygame.K_b:
                selected_color = BLUE

            elif event.key == pygame.K_c:
                shapes.clear()

        # Start drawing
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and event.pos[1] > TOOLBAR_HEIGHT:
                drawing = True
                start_pos = event.pos
                end_pos = event.pos

        # Update drawing position
        if event.type == pygame.MOUSEMOTION and drawing:
            end_pos = event.pos

        # Finish drawing
        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1 and drawing:
                end_pos = event.pos

                if end_pos[1] > TOOLBAR_HEIGHT:
                    shapes.append((
                        selected_shape,
                        selected_color,
                        start_pos,
                        end_pos
                    ))

                drawing = False

    # Draw all saved shapes
    for shape in shapes:

        shape_type, color, start, end = shape

        x1, y1 = start
        x2, y2 = end

        # Calculate width and height
        width = x2 - x1
        height = y2 - y1

        if shape_type == "square":
            # Draw a square
            size = min(abs(width), abs(height))

            rect = pygame.Rect(
                x1, y1, size if width >= 0 else -size,
                size if height >= 0 else -size
            )

            if width < 0:
                rect.x = x1 - size

            if height < 0:
                rect.y = y1 - size

            pygame.draw.rect(screen, color, rect, 3)

        elif shape_type == "right_triangle":
            # Draw a right triangle
            points = [
                (x1, y1),
                (x1, y2),
                (x2, y2)
            ]

            pygame.draw.polygon(screen, color, points, 3)

        elif shape_type == "equilateral_triangle":
            # Draw an equilateral triangle
            size = min(abs(width), abs(height))

            center_x = (x1 + x2) / 2
            top_y = min(y1, y2)

            half_width = size / 2
            triangle_height = size * math.sqrt(3) / 2

            points = [
                (center_x, top_y),
                (center_x - half_width, top_y + triangle_height),
                (center_x + half_width, top_y + triangle_height)
            ]

            pygame.draw.polygon(screen, color, points, 3)

        elif shape_type == "rhombus":
            # Draw a rhombus
            center_x = (x1 + x2) / 2
            center_y = (y1 + y2) / 2

            points = [
                (center_x, y1),
                (x2, center_y),
                (center_x, y2),
                (x1, center_y)
            ]

            pygame.draw.polygon(screen, color, points, 3)

    # Display current shape while drawing
    if drawing and start_pos and end_pos:

        x1, y1 = start_pos
        x2, y2 = end_pos

        if selected_shape == "square":
            # Preview square
            size = min(abs(x2 - x1), abs(y2 - y1))
            rect = pygame.Rect(x1, y1, size, size)

            if x2 < x1:
                rect.x = x1 - size
            if y2 < y1:
                rect.y = y1 - size

            pygame.draw.rect(screen, selected_color, rect, 3)

        elif selected_shape == "right_triangle":
            # Preview right triangle
            points = [
                (x1, y1),
                (x1, y2),
                (x2, y2)
            ]
            pygame.draw.polygon(screen, selected_color, points, 3)

        elif selected_shape == "equilateral_triangle":
            # Preview equilateral triangle
            size = min(abs(x2 - x1), abs(y2 - y1))
            center_x = (x1 + x2) / 2
            top_y = min(y1, y2)

            points = [
                (center_x, top_y),
                (center_x - size / 2,
                 top_y + size * math.sqrt(3) / 2),
                (center_x + size / 2,
                 top_y + size * math.sqrt(3) / 2)
            ]

            pygame.draw.polygon(screen, selected_color, points, 3)

        elif selected_shape == "rhombus":
            # Preview rhombus
            center_x = (x1 + x2) / 2
            center_y = (y1 + y2) / 2

            points = [
                (center_x, y1),
                (x2, center_y),
                (center_x, y2),
                (x1, center_y)
            ]

            pygame.draw.polygon(screen, selected_color, points, 3)

    pygame.display.update()
    clock.tick(60)

pygame.quit()
sys.exit()
