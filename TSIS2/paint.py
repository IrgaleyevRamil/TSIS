import pygame
import sys
import math
import os
from datetime import datetime
from tools import flood_fill

pygame.init()

WIDTH = 1000
HEIGHT = 700
TOOLBAR_HEIGHT = 90

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Paint Extended - Lab 11")

clock = pygame.time.Clock()

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (210, 210, 210)
DARK_GRAY = (80, 80, 80)
RED = (230, 40, 40)
GREEN = (40, 180, 80)
BLUE = (40, 100, 230)
YELLOW = (240, 210, 40)
PURPLE = (150, 70, 220)
ORANGE = (240, 130, 30)

font = pygame.font.SysFont("Arial", 16, bold=True)

canvas = pygame.Surface((WIDTH, HEIGHT - TOOLBAR_HEIGHT))
canvas.fill(WHITE)

current_color = BLACK
current_tool = "brush"
brush_size = 5

drawing = False
start_pos = None
last_pos = None

text_mode = False
text_input = ""
text_position = None

colors = [
    (BLACK, pygame.Rect(15, 20, 32, 32)),
    (RED, pygame.Rect(55, 20, 32, 32)),
    (GREEN, pygame.Rect(95, 20, 32, 32)),
    (BLUE, pygame.Rect(135, 20, 32, 32)),
    (YELLOW, pygame.Rect(175, 20, 32, 32)),
    (PURPLE, pygame.Rect(215, 20, 32, 32)),
    (ORANGE, pygame.Rect(255, 20, 32, 32)),
]

tools = {
    "brush": pygame.Rect(310, 15, 75, 35),
    "eraser": pygame.Rect(390, 15, 75, 35),
    "line": pygame.Rect(470, 15, 75, 35),
    "fill": pygame.Rect(550, 15, 75, 35),
    "text": pygame.Rect(630, 15, 75, 35),
    "rect": pygame.Rect(710, 15, 75, 35),
    "circle": pygame.Rect(790, 15, 75, 35),
    "square": pygame.Rect(870, 15, 75, 35),
    "r_triangle": pygame.Rect(310, 52, 95, 30),
    "e_triangle": pygame.Rect(410, 52, 95, 30),
    "rhombus": pygame.Rect(510, 52, 95, 30),
    "clear": pygame.Rect(610, 52, 95, 30),
}

tool_names = {
    "brush": "Brush",
    "eraser": "Eraser",
    "line": "Line",
    "fill": "Fill",
    "text": "Text",
    "rect": "Rect",
    "circle": "Circle",
    "square": "Square",
    "r_triangle": "Right T",
    "e_triangle": "Equal T",
    "rhombus": "Rhombus",
    "clear": "Clear",
}


def draw_toolbar():
    pygame.draw.rect(screen, GRAY, (0, 0, WIDTH, TOOLBAR_HEIGHT))
    pygame.draw.line(screen, DARK_GRAY, (0, TOOLBAR_HEIGHT), (WIDTH, TOOLBAR_HEIGHT), 3)

    for color, rect in colors:
        pygame.draw.rect(screen, color, rect, border_radius=5)

        if color == current_color:
            pygame.draw.rect(screen, BLACK, rect, 3, border_radius=5)
        else:
            pygame.draw.rect(screen, DARK_GRAY, rect, 1, border_radius=5)

    for tool_name, rect in tools.items():
        if tool_name == current_tool:
            pygame.draw.rect(screen, DARK_GRAY, rect, border_radius=8)
            text_color = WHITE
        else:
            pygame.draw.rect(screen, WHITE, rect, border_radius=8)
            text_color = BLACK

        pygame.draw.rect(screen, BLACK, rect, 2, border_radius=8)
        text = font.render(tool_names[tool_name], True, text_color)
        screen.blit(text, (rect.centerx - text.get_width() // 2, rect.centery - text.get_height() // 2))

    size_text = font.render(f"1=2px  2=5px  3=10px | Size: {brush_size}", True, BLACK)
    screen.blit(size_text, (720, 60))


def get_shape_points(tool, start, end):
    x1, y1 = start
    x2, y2 = end

    left = min(x1, x2)
    right = max(x1, x2)
    top = min(y1, y2)
    bottom = max(y1, y2)

    if tool == "square":
        side = min(abs(x2 - x1), abs(y2 - y1))

        if x2 < x1:
            left = x1 - side
            right = x1
        else:
            left = x1
            right = x1 + side

        if y2 < y1:
            top = y1 - side
            bottom = y1
        else:
            top = y1
            bottom = y1 + side

        return [(left, top), (right, top), (right, bottom), (left, bottom)]

    if tool == "r_triangle":
        return [(left, bottom), (left, top), (right, bottom)]

    if tool == "e_triangle":
        return [(left, bottom), ((left + right) // 2, top), (right, bottom)]

    if tool == "rhombus":
        cx = (left + right) // 2
        cy = (top + bottom) // 2
        return [(cx, top), (right, cy), (cx, bottom), (left, cy)]

    return []


def draw_final_shape(surface, tool, start, end):
    x1, y1 = start
    x2, y2 = end

    if tool == "line":
        pygame.draw.line(surface, current_color, start, end, brush_size)

    elif tool == "rect":
        rect = pygame.Rect(min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1))
        pygame.draw.rect(surface, current_color, rect, brush_size)

    elif tool == "circle":
        radius = int(math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2))
        pygame.draw.circle(surface, current_color, (x1, y1), radius, brush_size)

    elif tool in ["square", "r_triangle", "e_triangle", "rhombus"]:
        points = get_shape_points(tool, start, end)
        if len(points) > 1:
            pygame.draw.polygon(surface, current_color, points, brush_size)


def draw_preview(mouse_pos):
    if not drawing or start_pos is None:
        return

    if current_tool not in ["line", "rect", "circle", "square", "r_triangle", "e_triangle", "rhombus"]:
        return

    preview = canvas.copy()
    end_pos = (mouse_pos[0], mouse_pos[1] - TOOLBAR_HEIGHT)
    draw_final_shape(preview, current_tool, start_pos, end_pos)
    screen.blit(preview, (0, TOOLBAR_HEIGHT))


running = True

while running:
    screen.fill(WHITE)
    screen.blit(canvas, (0, TOOLBAR_HEIGHT))
    draw_toolbar()

    mouse_pos = pygame.mouse.get_pos()
    draw_preview(mouse_pos)

    if text_mode and text_position:
        preview_text = font.render(text_input, True, current_color)
        screen.blit(preview_text, (text_position[0], text_position[1] + TOOLBAR_HEIGHT))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                brush_size = 2

            if event.key == pygame.K_2:
                brush_size = 5

            if event.key == pygame.K_3:
                brush_size = 10

            if event.key == pygame.K_s and pygame.key.get_mods() & pygame.KMOD_CTRL:
                os.makedirs("assets", exist_ok=True)

                filename = datetime.now().strftime("paint_%Y%m%d_%H%M%S.png")
                filepath = os.path.join("assets", filename)

                pygame.image.save(canvas, filepath)
                print("Saved:", filepath)

            if text_mode:
                if event.key == pygame.K_RETURN:
                    txt_surface = font.render(text_input, True, current_color)
                    canvas.blit(txt_surface, text_position)
                    text_input = ""
                    text_mode = False

                elif event.key == pygame.K_BACKSPACE:
                    text_input = text_input[:-1]

                elif event.key == pygame.K_ESCAPE:
                    text_mode = False
                    text_input = ""

                else:
                    text_input += event.unicode

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if mouse_pos[1] < TOOLBAR_HEIGHT:
                    for color, rect in colors:
                        if rect.collidepoint(mouse_pos):
                            current_color = color

                    for tool_name, rect in tools.items():
                        if rect.collidepoint(mouse_pos):
                            if tool_name == "clear":
                                canvas.fill(WHITE)
                            else:
                                current_tool = tool_name
                else:
                    canvas_x = mouse_pos[0]
                    canvas_y = mouse_pos[1] - TOOLBAR_HEIGHT

                    if current_tool == "fill":
                        flood_fill(canvas, canvas_x, canvas_y, current_color)

                    elif current_tool == "text":
                        text_mode = True
                        text_input = ""
                        text_position = (canvas_x, canvas_y)

                    else:
                        drawing = True
                        start_pos = (canvas_x, canvas_y)
                        last_pos = (canvas_x, canvas_y)

        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1 and drawing:
                end_pos = (mouse_pos[0], mouse_pos[1] - TOOLBAR_HEIGHT)

                if current_tool in ["line", "rect", "circle", "square", "r_triangle", "e_triangle", "rhombus"]:
                    draw_final_shape(canvas, current_tool, start_pos, end_pos)

                drawing = False
                start_pos = None
                last_pos = None

        if event.type == pygame.MOUSEMOTION:
            if drawing and mouse_pos[1] >= TOOLBAR_HEIGHT:
                x = mouse_pos[0]
                y = mouse_pos[1] - TOOLBAR_HEIGHT

                if current_tool == "brush":
                    pygame.draw.line(canvas, current_color, last_pos, (x, y), brush_size)
                    last_pos = (x, y)

                elif current_tool == "eraser":
                    pygame.draw.circle(canvas, WHITE, (x, y), brush_size + 6)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()