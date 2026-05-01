import pygame
import sys
from persistence import load_leaderboard

pygame.init()

WIDTH = 500
HEIGHT = 700

WHITE = (255, 255, 255)
BLACK = (15, 15, 15)
GRAY = (70, 70, 70)

font = pygame.font.SysFont("Arial", 28, bold=True)
big_font = pygame.font.SysFont("Arial", 50, bold=True)

def draw_button(screen, rect, text):
    pygame.draw.rect(screen, GRAY, rect, border_radius=10)
    pygame.draw.rect(screen, WHITE, rect, 2, border_radius=10)
    label = font.render(text, True, WHITE)
    screen.blit(label, (rect.centerx - label.get_width() // 2, rect.centery - label.get_height() // 2))

def main_menu(screen, clock):
    play_button = pygame.Rect(150, 220, 200, 60)
    leaderboard_button = pygame.Rect(150, 310, 200, 60)
    settings_button = pygame.Rect(150, 400, 200, 60)
    quit_button = pygame.Rect(150, 490, 200, 60)

    while True:
        screen.fill(BLACK)
        title = big_font.render("Racer Game", True, WHITE)
        screen.blit(title, (110, 100))

        draw_button(screen, play_button, "Play")
        draw_button(screen, leaderboard_button, "Leaderboard")
        draw_button(screen, settings_button, "Settings")
        draw_button(screen, quit_button, "Quit")

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"

            if event.type == pygame.MOUSEBUTTONDOWN:
                if play_button.collidepoint(event.pos):
                    return "play"
                if leaderboard_button.collidepoint(event.pos):
                    return "leaderboard"
                if settings_button.collidepoint(event.pos):
                    return "settings"
                if quit_button.collidepoint(event.pos):
                    return "quit"

        clock.tick(60)

def name_screen(screen, clock):
    input_text = ""

    while True:
        screen.fill(BLACK)

        title = font.render("Enter Name:", True, WHITE)
        screen.blit(title, (170, 220))

        box = pygame.Rect(100, 300, 300, 60)
        pygame.draw.rect(screen, GRAY, box, border_radius=10)
        pygame.draw.rect(screen, WHITE, box, 2, border_radius=10)

        text_surface = font.render(input_text, True, WHITE)
        screen.blit(text_surface, (box.x + 15, box.y + 15))

        hint = pygame.font.SysFont("Arial", 18).render("Press Enter to Continue", True, WHITE)
        screen.blit(hint, (145, 390))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    if input_text.strip() == "":
                        return "Player"
                    return input_text

                elif event.key == pygame.K_BACKSPACE:
                    input_text = input_text[:-1]

                else:
                    if len(input_text) < 12:
                        input_text += event.unicode

        clock.tick(60)

def leaderboard_screen(screen, clock):
    while True:
        leaderboard = load_leaderboard()

        screen.fill(BLACK)

        title = big_font.render("Leaderboard", True, WHITE)
        screen.blit(title, (110, 50))

        y = 150

        if len(leaderboard) == 0:
            empty_text = font.render("No Scores Yet", True, WHITE)
            screen.blit(empty_text, (150, 300))
        else:
            for i, entry in enumerate(leaderboard):
                text = pygame.font.SysFont("Arial", 20).render(
                    f"{i + 1}. {entry['name']} | {entry['score']} | {entry['distance']}",
                    True,
                    WHITE
                )
                screen.blit(text, (50, y))
                y += 40

        back_button = pygame.Rect(150, 600, 200, 55)
        draw_button(screen, back_button, "Back")

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                if back_button.collidepoint(event.pos):
                    return

        clock.tick(60)

def settings_screen(screen, clock, settings):
    while True:
        screen.fill(BLACK)

        title = big_font.render("Settings", True, WHITE)
        screen.blit(title, (135, 80))

        sound_button = pygame.Rect(100, 220, 300, 60)
        color_button = pygame.Rect(100, 320, 300, 60)
        difficulty_button = pygame.Rect(100, 420, 300, 60)
        back_button = pygame.Rect(100, 540, 300, 60)

        draw_button(screen, sound_button, f"Sound: {settings['sound']}")
        draw_button(screen, color_button, f"Color: {settings['car_color']}")
        draw_button(screen, difficulty_button, f"Difficulty: {settings['difficulty']}")
        draw_button(screen, back_button, "Back")

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                if sound_button.collidepoint(event.pos):
                    settings["sound"] = not settings["sound"]

                if color_button.collidepoint(event.pos):
                    colors = ["blue", "red", "green", "orange", "purple"]
                    index = colors.index(settings["car_color"])
                    settings["car_color"] = colors[(index + 1) % len(colors)]

                if difficulty_button.collidepoint(event.pos):
                    difficulties = ["easy", "normal", "hard"]
                    index = difficulties.index(settings["difficulty"])
                    settings["difficulty"] = difficulties[(index + 1) % len(difficulties)]

                if back_button.collidepoint(event.pos):
                    return settings

        clock.tick(60)