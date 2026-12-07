
import pygame

WHITE = (245, 245, 245)
DARK = (18, 22, 30)
PANEL = (35, 43, 55)
ACCENT = (55, 170, 220)
MUTED = (175, 185, 195)

class UI:
    def __init__(self, screen):
        self.screen = screen
        self.title_font = pygame.font.SysFont("arial", 54, bold=True)
        self.font = pygame.font.SysFont("arial", 28)
        self.small = pygame.font.SysFont("arial", 21)

    def text(self, value, x, y, color=WHITE, font=None, center=False):
        image = (font or self.font).render(str(value), True, color)
        rect = image.get_rect()
        if center:
            rect.center = (x, y)
        else:
            rect.topleft = (x, y)
        self.screen.blit(image, rect)

    def button(self, label, rect, mouse_pos, selected=False):
        color = ACCENT if rect.collidepoint(mouse_pos) or selected else PANEL
        pygame.draw.rect(self.screen, color, rect, border_radius=9)
        pygame.draw.rect(self.screen, (105, 125, 145), rect, 2, border_radius=9)
        self.text(label, rect.centerx, rect.centery, WHITE, self.font, True)
        return rect

    def background(self):
        self.screen.fill(DARK)
        pygame.draw.circle(self.screen, (25, 34, 47), (80, 90), 150)
        pygame.draw.circle(self.screen, (25, 34, 47), (540, 600), 190)

    def menu(self, mouse_pos):
        self.background()
        self.text("RACER", 300, 115, ACCENT, self.title_font, True)
        self.text("Arcade road challenge", 300, 165, MUTED, self.small, True)
        labels = ["Play", "Leaderboard", "Settings", "Quit"]
        rects = []
        for i, label in enumerate(labels):
            rect = pygame.Rect(175, 225 + i * 70, 250, 52)
            self.button(label, rect, mouse_pos)
            rects.append(rect)
        return rects

    def settings(self, mouse_pos, settings):
        self.background()
        self.text("SETTINGS", 300, 85, ACCENT, self.title_font, True)
        rows = [
            ("Sound: " + ("ON" if settings["sound"] else "OFF"), "sound"),
            ("Car color: " + settings["car_color"].upper(), "color"),
            ("Difficulty: " + settings["difficulty"].upper(), "difficulty"),
            ("Back", "back")
        ]
        rects = []
        for i, (label, key) in enumerate(rows):
            rect = pygame.Rect(110, 190 + i * 78, 380, 58)
            self.button(label, rect, mouse_pos)
            rects.append((rect, key))
        self.text("Click each option to change it", 300, 535, MUTED, self.small, True)
        return rects

    def leaderboard(self, mouse_pos, entries):
        self.background()
        self.text("TOP 10", 300, 65, ACCENT, self.title_font, True)
        self.text("RANK       NAME                 SCORE       DISTANCE", 55, 135, MUTED, self.small)
        if not entries:
            self.text("No scores yet — play a race!", 300, 260, WHITE, self.font, True)
        for i, row in enumerate(entries[:10]):
            y = 175 + i * 32
            self.text(f"{i+1:>2}.", 60, y, ACCENT, self.small)
            self.text(row.get("name", "Player")[:16], 115, y, WHITE, self.small)
            self.text(row.get("score", 0), 335, y, WHITE, self.small)
            self.text(f'{row.get("distance", 0)} m', 430, y, WHITE, self.small)
        rect = pygame.Rect(205, 555, 190, 48)
        self.button("Back", rect, mouse_pos)
        return rect

    def game_over(self, mouse_pos, score, distance, coins):
        self.background()
        self.text("RACE OVER", 300, 150, (255, 105, 95), self.title_font, True)
        self.text(f"Score: {score}", 300, 245, WHITE, self.font, True)
        self.text(f"Distance: {distance:.1f} m", 300, 290, WHITE, self.font, True)
        self.text(f"Coins: {coins}", 300, 335, WHITE, self.font, True)
        retry = pygame.Rect(75, 430, 205, 55)
        menu = pygame.Rect(320, 430, 205, 55)
        self.button("Retry", retry, mouse_pos)
        self.button("Main Menu", menu, mouse_pos)
        return retry, menu

    def name_entry(self, mouse_pos, name):
        self.background()
        self.text("ENTER YOUR NAME", 300, 190, ACCENT, self.title_font, True)
        self.text(name + ("|" if pygame.time.get_ticks() // 450 % 2 == 0 else ""),
                  300, 300, WHITE, self.font, True)
        start = pygame.Rect(190, 390, 220, 55)
        self.button("Start race", start, mouse_pos)
        self.text("Type your name and press ENTER", 300, 475, MUTED, self.small, True)
        self.text("Or click Start race", 300, 505, MUTED, self.small, True)
        return start
