import pygame
import random
import math
from persistence import save_score

pygame.init()

WIDTH = 500
HEIGHT = 700

GREEN = (35, 130, 55)
DARK_GREEN = (20, 95, 35)
ROAD = (42, 42, 42)
ROAD_DARK = (32, 32, 32)
WHITE = (240, 240, 240)
YELLOW = (255, 215, 0)
BLACK = (10, 10, 10)
BLUE = (20, 100, 240)
RED = (220, 40, 40)
ORANGE = (240, 130, 30)
PURPLE = (150, 70, 220)
GRAY = (120, 120, 120)
CYAN = (50, 220, 240)

font = pygame.font.SysFont("Arial", 26, bold=True)
small_font = pygame.font.SysFont("Arial", 18, bold=True)

road_left = 80
road_right = 420
road_width = road_right - road_left

player_width = 58
player_height = 98
enemy_width = 58
enemy_height = 98

line_offset = 0
coin_angle = 0


def get_color(name):
    if name == "red":
        return RED
    if name == "green":
        return GREEN
    if name == "purple":
        return PURPLE
    if name == "orange":
        return ORANGE
    return BLUE


def get_random_road_x(width):
    return random.randint(road_left + 30, road_right - width - 30)


def create_trees():
    trees = []

    for i in range(18):
        side = random.choice(["left", "right"])

        if side == "left":
            x = random.randint(10, road_left - 25)
        else:
            x = random.randint(road_right + 25, WIDTH - 20)

        y = random.randint(0, HEIGHT)
        size = random.randint(13, 24)
        trees.append([x, y, size])

    return trees


def create_coin():
    value = random.choice([1, 2, 3])

    if value == 1:
        radius = 13
        color = YELLOW
    elif value == 2:
        radius = 16
        color = ORANGE
    else:
        radius = 19
        color = PURPLE

    return {
        "value": value,
        "radius": radius,
        "color": color,
        "x": random.randint(road_left + 45, road_right - 45),
        "y": random.randint(-500, -50)
    }


def create_powerup():
    return {
        "type": random.choice(["nitro", "shield", "repair"]),
        "x": random.randint(road_left + 45, road_right - 45),
        "y": random.randint(-1200, -300)
    }


def draw_background(screen, trees, speed):
    screen.fill(GREEN)

    for x in range(0, WIDTH, 35):
        pygame.draw.line(screen, DARK_GREEN, (x, 0), (x - 80, HEIGHT), 2)

    for tree in trees:
        x, y, size = tree

        pygame.draw.rect(screen, (80, 55, 25), (x - 3, y + 5, 6, size + 10))
        pygame.draw.circle(screen, DARK_GREEN, (x, y), size)
        pygame.draw.circle(screen, (25, 115, 40), (x - size // 2, y + 5), size // 2)
        pygame.draw.circle(screen, (45, 150, 55), (x + size // 2, y + 4), size // 2)

        tree[1] += speed

        if tree[1] > HEIGHT + 40:
            tree[1] = random.randint(-120, -30)

            if x < road_left:
                tree[0] = random.randint(10, road_left - 25)
            else:
                tree[0] = random.randint(road_right + 25, WIDTH - 20)


def draw_road(screen, offset):
    pygame.draw.rect(screen, ROAD, (road_left, 0, road_width, HEIGHT))
    pygame.draw.rect(screen, ROAD_DARK, (road_left + 18, 0, road_width - 36, HEIGHT))

    for i in range(0, HEIGHT, 40):
        pygame.draw.line(screen, (55, 55, 55), (road_left + 20, i), (road_right - 20, i + 20), 1)

    pygame.draw.rect(screen, (180, 180, 180), (road_left - 8, 0, 8, HEIGHT))
    pygame.draw.rect(screen, (180, 180, 180), (road_right, 0, 8, HEIGHT))

    for y in range(-40, HEIGHT, 60):
        color = RED if (y // 60) % 2 == 0 else WHITE
        pygame.draw.rect(screen, color, (road_left - 22, y + offset, 14, 35))
        pygame.draw.rect(screen, color, (road_right + 8, y + offset, 14, 35))

    pygame.draw.line(screen, YELLOW, (road_left + 15, 0), (road_left + 15, HEIGHT), 4)
    pygame.draw.line(screen, YELLOW, (road_right - 15, 0), (road_right - 15, HEIGHT), 4)

    lane1 = road_left + road_width // 3
    lane2 = road_left + road_width * 2 // 3

    for y in range(-100, HEIGHT, 100):
        pygame.draw.rect(screen, WHITE, (lane1 - 4, y + offset, 8, 55), border_radius=3)
        pygame.draw.rect(screen, WHITE, (lane2 - 4, y + offset, 8, 55), border_radius=3)


def draw_car(screen, x, y, color):
    shadow = pygame.Surface((player_width + 14, player_height + 14), pygame.SRCALPHA)
    pygame.draw.ellipse(shadow, (0, 0, 0, 90), (0, 0, player_width + 14, player_height + 14))
    screen.blit(shadow, (x - 5, y + 8))

    pygame.draw.rect(screen, color, (x + 4, y + 12, player_width - 8, player_height - 18), border_radius=16)
    pygame.draw.rect(screen, color, (x, y + 30, player_width, player_height - 45), border_radius=12)

    pygame.draw.rect(screen, (15, 20, 30), (x + 12, y + 22, player_width - 24, 18), border_radius=5)
    pygame.draw.rect(screen, (15, 20, 30), (x + 12, y + 63, player_width - 24, 22), border_radius=5)

    pygame.draw.rect(screen, (230, 230, 230), (x + 24, y + 10, 5, player_height - 18), border_radius=2)
    pygame.draw.rect(screen, (230, 230, 230), (x + 32, y + 10, 5, player_height - 18), border_radius=2)

    pygame.draw.circle(screen, BLACK, (x + 5, y + 34), 7)
    pygame.draw.circle(screen, BLACK, (x + player_width - 5, y + 34), 7)
    pygame.draw.circle(screen, BLACK, (x + 5, y + 75), 7)
    pygame.draw.circle(screen, BLACK, (x + player_width - 5, y + 75), 7)

    pygame.draw.circle(screen, (255, 245, 150), (x + 14, y + 13), 4)
    pygame.draw.circle(screen, (255, 245, 150), (x + player_width - 14, y + 13), 4)

    pygame.draw.circle(screen, (255, 50, 50), (x + 14, y + player_height - 10), 4)
    pygame.draw.circle(screen, (255, 50, 50), (x + player_width - 14, y + player_height - 10), 4)


def draw_coin(screen, coin, angle):
    x = coin["x"]
    y = coin["y"]
    radius = coin["radius"]
    color = coin["color"]
    value = coin["value"]

    glow = pygame.Surface((70, 70), pygame.SRCALPHA)
    pygame.draw.circle(glow, (255, 220, 0, 60), (35, 35), radius + 10)
    screen.blit(glow, (x - 35, y - 35))

    width = int(radius + math.sin(angle) * 5)

    pygame.draw.ellipse(screen, (210, 130, 0), (x - width, y - radius, width * 2, radius * 2))
    pygame.draw.ellipse(screen, color, (x - width + 3, y - radius + 3, width * 2 - 6, radius * 2 - 6))

    text = small_font.render(str(value), True, BLACK)
    screen.blit(text, (x - text.get_width() // 2, y - text.get_height() // 2))


def draw_powerup(screen, powerup):
    color = CYAN

    if powerup["type"] == "shield":
        color = GREEN
    elif powerup["type"] == "repair":
        color = ORANGE

    pygame.draw.circle(screen, color, (powerup["x"], powerup["y"]), 19)
    pygame.draw.circle(screen, WHITE, (powerup["x"], powerup["y"]), 19, 3)

    letter = powerup["type"][0].upper()
    text = small_font.render(letter, True, BLACK)
    screen.blit(text, (powerup["x"] - text.get_width() // 2, powerup["y"] - text.get_height() // 2))


def draw_obstacle(screen, obstacle):
    x = obstacle["x"]
    y = obstacle["y"]

    if obstacle["kind"] == "oil":
        pygame.draw.ellipse(screen, BLACK, (x, y, 58, 32))
        pygame.draw.ellipse(screen, (50, 50, 50), (x + 8, y + 5, 35, 18))
    elif obstacle["kind"] == "pothole":
        pygame.draw.ellipse(screen, (20, 20, 20), (x, y, 55, 35))
        pygame.draw.ellipse(screen, (80, 80, 80), (x + 8, y + 6, 38, 20), 2)
    else:
        pygame.draw.rect(screen, ORANGE, (x, y, 58, 36), border_radius=6)
        pygame.draw.rect(screen, WHITE, (x + 8, y + 8, 12, 8))
        pygame.draw.rect(screen, WHITE, (x + 38, y + 8, 12, 8))


def draw_hud(screen, score, distance, speed, shield_active, nitro_active):
    box = pygame.Surface((210, 120), pygame.SRCALPHA)
    pygame.draw.rect(box, (0, 0, 0, 140), (0, 0, 210, 120), border_radius=12)
    screen.blit(box, (15, 15))

    score_text = small_font.render(f"Score: {score}", True, WHITE)
    distance_text = small_font.render(f"Distance: {int(distance)}", True, WHITE)
    speed_text = small_font.render(f"Speed: {speed}", True, WHITE)

    screen.blit(score_text, (30, 28))
    screen.blit(distance_text, (30, 58))
    screen.blit(speed_text, (30, 88))

    if shield_active:
        shield_text = small_font.render("Shield ON", True, CYAN)
        screen.blit(shield_text, (300, 25))

    if nitro_active:
        nitro_text = small_font.render("Nitro ON", True, YELLOW)
        screen.blit(nitro_text, (300, 55))


def run_game(screen, clock, player_name, settings):
    global line_offset, coin_angle

    player_x = WIDTH // 2 - player_width // 2
    player_y = HEIGHT - 130
    player_speed = 7

    base_speed = 6

    if settings["difficulty"] == "easy":
        base_speed = 5
    elif settings["difficulty"] == "hard":
        base_speed = 8

    enemy_speed = base_speed
    score = 0
    distance = 0

    player_color = get_color(settings["car_color"])

    trees = create_trees()
    coin = create_coin()
    powerup = create_powerup()

    traffic = []
    traffic_count = 3

    if settings["difficulty"] == "hard":
        traffic_count = 4

    for i in range(traffic_count):
        traffic.append({
            "x": get_random_road_x(enemy_width),
            "y": random.randint(-900, -100),
            "color": random.choice([RED, ORANGE, PURPLE, GRAY])
        })

    obstacles = []

    for i in range(4):
        obstacles.append({
            "x": get_random_road_x(58),
            "y": random.randint(-1200, -100),
            "kind": random.choice(["barrier", "oil", "pothole"])
        })

    shield_active = False
    nitro_active = False
    nitro_start = 0

    while True:
        if nitro_active:
            enemy_speed = base_speed + 4
        else:
            enemy_speed = base_speed + int(distance // 500)

        line_offset += enemy_speed
        coin_angle += 0.15

        if line_offset >= 100:
            line_offset = 0

        draw_background(screen, trees, enemy_speed)
        draw_road(screen, line_offset)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return

        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player_x -= player_speed

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player_x += player_speed

        if player_x < road_left + 25:
            player_x = road_left + 25

        if player_x + player_width > road_right - 25:
            player_x = road_right - 25 - player_width

        player_rect = pygame.Rect(player_x, player_y, player_width, player_height)

        coin["y"] += enemy_speed

        if coin["y"] > HEIGHT:
            coin = create_coin()

        coin_rect = pygame.Rect(
            coin["x"] - coin["radius"],
            coin["y"] - coin["radius"],
            coin["radius"] * 2,
            coin["radius"] * 2
        )

        if player_rect.colliderect(coin_rect):
            score += coin["value"] * 10
            coin = create_coin()

        powerup["y"] += enemy_speed

        if powerup["y"] > HEIGHT:
            powerup = create_powerup()

        power_rect = pygame.Rect(powerup["x"] - 19, powerup["y"] - 19, 38, 38)

        if player_rect.colliderect(power_rect):
            if powerup["type"] == "shield":
                shield_active = True

            elif powerup["type"] == "nitro":
                nitro_active = True
                nitro_start = pygame.time.get_ticks()

            elif powerup["type"] == "repair":
                if len(obstacles) > 0:
                    obstacles[0]["y"] = -700
                score += 15

            powerup = create_powerup()

        if nitro_active and pygame.time.get_ticks() - nitro_start > 4000:
            nitro_active = False

        for car in traffic:
            car["y"] += enemy_speed

            if car["y"] > HEIGHT:
                car["y"] = random.randint(-900, -100)
                car["x"] = get_random_road_x(enemy_width)
                car["color"] = random.choice([RED, ORANGE, PURPLE, GRAY])

            draw_car(screen, car["x"], car["y"], car["color"])

            traffic_rect = pygame.Rect(car["x"], car["y"], enemy_width, enemy_height)

            if player_rect.colliderect(traffic_rect):
                if shield_active:
                    shield_active = False
                    car["y"] = -500
                else:
                    save_score(player_name, score, int(distance))
                    return

        for obstacle in obstacles:
            obstacle["y"] += enemy_speed

            if obstacle["y"] > HEIGHT:
                obstacle["y"] = random.randint(-1100, -100)
                obstacle["x"] = get_random_road_x(58)
                obstacle["kind"] = random.choice(["barrier", "oil", "pothole"])

            draw_obstacle(screen, obstacle)

            obstacle_rect = pygame.Rect(obstacle["x"], obstacle["y"], 58, 36)

            if player_rect.colliderect(obstacle_rect):
                if shield_active:
                    shield_active = False
                    obstacle["y"] = -500
                else:
                    save_score(player_name, score, int(distance))
                    return

        distance += enemy_speed * 0.1

        draw_coin(screen, coin, coin_angle)
        draw_powerup(screen, powerup)

        if shield_active:
            pygame.draw.circle(
                screen,
                CYAN,
                (player_x + player_width // 2, player_y + player_height // 2),
                64,
                4
            )

        draw_car(screen, player_x, player_y, player_color)
        draw_hud(screen, score, distance, enemy_speed, shield_active, nitro_active)

        pygame.display.flip()
        clock.tick(60)