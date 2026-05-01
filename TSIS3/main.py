import pygame
import sys
from persistence import load_settings, save_settings
from ui import main_menu, name_screen, settings_screen, leaderboard_screen
from racer import run_game

pygame.init()

WIDTH = 500
HEIGHT = 700

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("TSIS 3 Racer Game")
clock = pygame.time.Clock()

settings = load_settings()
player_name = "Player"

while True:
    action = main_menu(screen, clock)

    if action == "play":
        player_name = name_screen(screen, clock)
        run_game(screen, clock, player_name, settings)

    elif action == "leaderboard":
        leaderboard_screen(screen, clock)

    elif action == "settings":
        settings = settings_screen(screen, clock, settings)
        save_settings(settings)

    elif action == "quit":
        pygame.quit()
        sys.exit()