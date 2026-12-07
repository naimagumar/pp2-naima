
import random
import pygame

WIDTH, HEIGHT = 600, 700
WHITE = (255, 255, 255)
ROAD_LEFT, ROAD_RIGHT = 100, 500
LANES = [165, 265, 365, 465]
CAR_COLORS = {
    "blue": (0, 125, 255), "red": (225, 65, 60),
    "green": (45, 190, 100), "yellow": (245, 205, 55)
}
COIN_TYPES = [
    {"color": (255, 220, 0), "points": 1},
    {"color": (245, 245, 245), "points": 3},
    {"color": (255, 145, 0), "points": 5}
]

class RacerGame:
    def __init__(self, settings):
        self.settings = settings
        self.reset()

    def reset(self):
        self.player = pygame.Rect(275, 555, 50, 80)
        self.coins = []
        self.traffic = []
        self.obstacles = []
        self.powerups = []
        self.events = []
        self.coins_collected = 0
        self.coin_points = 0
        self.distance = 0.0
        self.score = 0
        self.crashes = 0
        self.invulnerable_until = 0
        self.shield = False
        self.repair_until = 0
        self.nitro_until = 0
        self.active_power = "None"
        self.road_offset = 0
        self.coin_timer = 0
        self.traffic_timer = 0
        self.obstacle_timer = 0
        self.power_timer = 0
        self.event_timer = 0
        self.finished = False
        self.base_speed = {"easy": 3.8, "normal": 4.8, "hard": 5.8}.get(
            self.settings["difficulty"], 4.8
        )
        self.enemy_speed = self.base_speed
        self.spawn_coin()

    def safe_x(self, y=-100, width=48):
        for _ in range(20):
            lane = random.choice(LANES)
            candidate = pygame.Rect(lane - width // 2, y, width, 82)
            occupied = self.traffic + self.obstacles
            if all(not candidate.inflate(18, 100).colliderect(obj["rect"])
                   for obj in occupied):
                if not candidate.inflate(20, 90).colliderect(self.player):
                    return lane - width // 2
        return random.choice(LANES) - width // 2

    def spawn_coin(self):
        kind = random.choice(COIN_TYPES)
        x = random.randint(125, 450)
        self.coins.append({"rect": pygame.Rect(x, -30, 25, 25),
                           "color": kind["color"], "points": kind["points"]})

    def spawn_traffic(self):
        x = self.safe_x(-110)
        self.traffic.append({"rect": pygame.Rect(x, -110, 48, 82),
                             "color": random.choice([(210, 55, 55), (180, 80, 210),
                                                     (235, 130, 45)])})

    def spawn_obstacle(self):
        kind = random.choice(["barrier", "oil", "pothole", "bump"])
        width = 72 if kind == "barrier" else 54
        x = self.safe_x(-55, width)
        self.obstacles.append({"rect": pygame.Rect(x, -55, width, 35),
                               "kind": kind})

    def spawn_powerup(self):
        kind = random.choice(["NITRO", "SHIELD", "REPAIR"])
        self.powerups.append({"rect": pygame.Rect(random.randint(130, 445), -35, 30, 30),
                              "kind": kind, "expires": pygame.time.get_ticks() + 9000})

    def update(self, dt):
        if self.finished:
            return
        now = pygame.time.get_ticks()
        keys = pygame.key.get_pressed()
        move_speed = 340 * dt
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.player.x -= int(move_speed)
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.player.x += int(move_speed)
        self.player.left = max(ROAD_LEFT + 8, self.player.left)
        self.player.right = min(ROAD_RIGHT - 8, self.player.right)

        progress_level = int(self.distance // 180)
        difficulty_factor = 1 + min(progress_level, 12) * 0.055
        nitro = now < self.nitro_until
        road_speed = self.base_speed * difficulty_factor * (1.75 if nitro else 1)
        self.enemy_speed = self.base_speed * difficulty_factor
        self.distance += road_speed * dt * 2.2
        self.road_offset = (self.road_offset + road_speed * 60 * dt) % 100

        self.coin_timer += dt
        self.traffic_timer += dt
        self.obstacle_timer += dt
        self.power_timer += dt
        self.event_timer += dt

        if self.coin_timer >= 1.0:
            self.spawn_coin()
            self.coin_timer = 0
        if self.traffic_timer >= max(0.65, 2.2 - progress_level * 0.09):
            self.spawn_traffic()
            self.traffic_timer = 0
        if self.obstacle_timer >= max(0.9, 2.8 - progress_level * 0.10):
            self.spawn_obstacle()
            self.obstacle_timer = 0
        if self.power_timer >= 7.5:
            if len(self.powerups) < 2:
                self.spawn_powerup()
            self.power_timer = 0
        if self.event_timer >= 9:
            self.events.append({"kind": random.choice(["NITRO STRIP", "SPEED BUMP"]),
                                "y": -25, "lane": random.choice(LANES),
                                "kind_id": random.choice(["strip", "bump"])})
            self.event_timer = 0

        for item in self.coins[:]:
            item["rect"].y += int(road_speed * 60 * dt)
            if self.player.colliderect(item["rect"]):
                self.coins_collected += 1
                self.coin_points += item["points"]
                self.coins.remove(item)
            elif item["rect"].top > HEIGHT:
                self.coins.remove(item)

        for car in self.traffic[:]:
            car["rect"].y += int((road_speed + self.enemy_speed * .45) * 60 * dt)
            if self.player.colliderect(car["rect"]):
                self.hit()
                self.traffic.remove(car)
            elif car["rect"].top > HEIGHT:
                self.traffic.remove(car)

        for obj in self.obstacles[:]:
            obj["rect"].y += int(road_speed * 60 * dt)
            if self.player.colliderect(obj["rect"]):
                if obj["kind"] == "oil":
                    self.player.x += random.choice([-45, 45])
                    self.player.x = max(ROAD_LEFT + 8, min(self.player.x, ROAD_RIGHT - 58))
                elif obj["kind"] == "bump":
                    self.distance = max(0, self.distance - 12)
                else:
                    self.hit()
                self.obstacles.remove(obj)
            elif obj["rect"].top > HEIGHT:
                self.obstacles.remove(obj)

        for power in self.powerups[:]:
            power["rect"].y += int(road_speed * 60 * dt)
            if now > power["expires"] or power["rect"].top > HEIGHT:
                self.powerups.remove(power)
            elif self.player.colliderect(power["rect"]):
                self.collect_powerup(power["kind"], now)
                self.powerups.remove(power)

        for event in self.events[:]:
            event["y"] += int(road_speed * 60 * dt)
            if event["kind_id"] == "strip":
                strip = pygame.Rect(event["lane"] - 35, event["y"], 70, 26)
                if self.player.colliderect(strip):
                    self.nitro_until = now + 4000
                    self.active_power = "Nitro"
                    self.events.remove(event)
                    continue
            elif event["kind_id"] == "bump":
                bump = pygame.Rect(event["lane"] - 35, event["y"], 70, 25)
                if self.player.colliderect(bump):
                    self.distance = max(0, self.distance - 8)
                    self.events.remove(event)
                    continue
            if event["y"] > HEIGHT:
                self.events.remove(event)

        if self.active_power == "Nitro" and now >= self.nitro_until:
            self.active_power = "None"
        if self.active_power == "Repair" and now >= self.repair_until:
            self.active_power = "None"
        self.score = int(self.coin_points * 10 + self.distance * 0.35)
        if self.distance >= 1000:
            self.finished = True

    def hit(self):
        now = pygame.time.get_ticks()
        if now < self.invulnerable_until:
            return
        if self.shield:
            self.shield = False
            self.active_power = "None"
            self.invulnerable_until = now + 900
        elif self.crashes < 1:
            # First crash damages the car; a Repair pickup can restore it.
            self.crashes = 1
            self.invulnerable_until = now + 1200
        else:
            self.finished = True

    def collect_powerup(self, kind, now):
        if self.active_power != "None":
            return
        if kind == "NITRO":
            self.nitro_until = now + 4000
            self.active_power = "Nitro"
        elif kind == "SHIELD":
            self.shield = True
            self.active_power = "Shield"
        elif kind == "REPAIR":
            if self.crashes:
                self.crashes = 0
            elif self.obstacles:
                self.obstacles.pop(0)
            self.active_power = "Repair"
            self.repair_until = now + 1800

    def draw_car(self, surface, rect, color):
        pygame.draw.rect(surface, color, rect, border_radius=8)
        pygame.draw.rect(surface, (25, 30, 38), (rect.x + 7, rect.y + 12, rect.w - 14, 22),
                         border_radius=5)
        pygame.draw.rect(surface, (25, 25, 25), (rect.x - 3, rect.y + 12, 7, 18))
        pygame.draw.rect(surface, (25, 25, 25), (rect.right - 4, rect.y + 12, 7, 18))
        pygame.draw.rect(surface, (25, 25, 25), (rect.x - 3, rect.bottom - 28, 7, 18))
        pygame.draw.rect(surface, (25, 25, 25), (rect.right - 4, rect.bottom - 28, 7, 18))

    def draw(self, screen, font, small_font):
        screen.fill((35, 125, 55))
        pygame.draw.rect(screen, (45, 47, 52), (ROAD_LEFT, 0, ROAD_RIGHT-ROAD_LEFT, HEIGHT))
        pygame.draw.rect(screen, (235, 235, 235), (ROAD_LEFT, 0, 5, HEIGHT))
        pygame.draw.rect(screen, (235, 235, 235), (ROAD_RIGHT-5, 0, 5, HEIGHT))
        for y in range(-100, HEIGHT, 100):
            yy = int((y + self.road_offset) % (HEIGHT + 100)) - 50
            pygame.draw.rect(screen, (220, 220, 220), (297, yy, 6, 48))
            pygame.draw.rect(screen, (130, 130, 130), (200, yy, 3, 35))
            pygame.draw.rect(screen, (130, 130, 130), (397, yy, 3, 35))

        for item in self.coins:
            pygame.draw.ellipse(screen, item["color"], item["rect"])
        for car in self.traffic:
            self.draw_car(screen, car["rect"], car["color"])
        for obj in self.obstacles:
            colors = {"barrier": (240, 75, 55), "oil": (15, 15, 20),
                      "pothole": (20, 20, 25), "bump": (230, 190, 50)}
            pygame.draw.rect(screen, colors[obj["kind"]], obj["rect"], border_radius=5)
            if obj["kind"] == "barrier":
                for x in range(obj["rect"].left, obj["rect"].right, 18):
                    pygame.draw.line(screen, WHITE, (x, obj["rect"].top),
                                     (x+12, obj["rect"].bottom), 4)
        for power in self.powerups:
            color = {"NITRO": (40, 190, 255), "SHIELD": (70, 230, 150),
                     "REPAIR": (245, 220, 70)}[power["kind"]]
            pygame.draw.circle(screen, color, power["rect"].center, 16)
            label = small_font.render(power["kind"][0], True, (20, 25, 30))
            screen.blit(label, label.get_rect(center=power["rect"].center))
        for event in self.events:
            rect = pygame.Rect(event["lane"] - 35, event["y"], 70, 26)
            color = (30, 190, 245) if event["kind_id"] == "strip" else (230, 190, 50)
            pygame.draw.rect(screen, color, rect, border_radius=5)
            label = small_font.render("NITRO" if event["kind_id"] == "strip" else "BUMP",
                                      True, (20, 20, 20))
            screen.blit(label, label.get_rect(center=rect.center))

        self.draw_car(screen, self.player, CAR_COLORS[self.settings["car_color"]])
        hud = [
            f"Score: {self.score}   Coins: {self.coins_collected}",
            f"Distance: {int(self.distance)} / 1000 m",
            f"Traffic speed: {self.enemy_speed:.1f}   Crashes: {self.crashes}/1"
        ]
        for i, line in enumerate(hud):
            screen.blit(font.render(line, True, WHITE), (12, 10 + i*32))
        remaining = max(0, 1000 - self.distance)
        pygame.draw.rect(screen, (25, 25, 25), (12, 112, 180, 18), border_radius=6)
        pygame.draw.rect(screen, (60, 205, 125), (12, 112, int(180*self.distance/1000), 18),
                         border_radius=6)
        power_text = self.active_power
        if self.active_power == "Nitro":
            power_text += f" ({max(0, self.nitro_until-pygame.time.get_ticks())/1000:.1f}s)"
        elif self.active_power == "Shield":
            power_text += " (until hit)"
        screen.blit(small_font.render(f"Power-up: {power_text}", True, WHITE), (12, 140))
        screen.blit(small_font.render(f"Finish in: {remaining:.0f} m", True, WHITE), (410, 140))
