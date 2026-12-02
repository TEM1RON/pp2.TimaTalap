import math
import sys
import pygame

pygame.init()
WIDTH, HEIGHT = 800, 600
PANEL_H = 60
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Paint - Practice 10")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 16, bold=True)

BG = (255, 255, 255)
PANEL_BG = (225, 228, 232)
COLORS = [
    (0, 0, 0),
    (220, 50, 50),
    (40, 165, 75),
    (45, 110, 225),
    (240, 180, 20),
]

canvas = pygame.Surface((WIDTH, HEIGHT - PANEL_H))
canvas.fill(BG)

current_color = COLORS[0]
tool = "rect"  # "rect", "circle", "eraser"
brush_size = 4
drawing = False
start_pos = None

# Кнопки инструментов и палитры
tool_rects = {
    "rect": pygame.Rect(10, 12, 85, 36),
    "circle": pygame.Rect(105, 12, 85, 36),
    "eraser": pygame.Rect(200, 12, 85, 36),
}
color_rects = [
    (pygame.Rect(310 + i * 42, 14, 32, 32), col) for i, col in enumerate(COLORS)
]

while True:
    mouse_pos = pygame.mouse.get_pos()
    canvas_pos = (mouse_pos[0], mouse_pos[1] - PANEL_H)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Выбор инструмента
            for name, rect in tool_rects.items():
                if rect.collidepoint(mouse_pos):
                    tool = name

            # Выбор цвета
            for rect, col in color_rects:
                if rect.collidepoint(mouse_pos):
                    current_color = col
                    if tool == "eraser":
                        tool = "rect"

            # Начало рисования на холсте
            if mouse_pos[1] > PANEL_H:
                drawing = True
                start_pos = canvas_pos
                if tool == "eraser":
                    pygame.draw.circle(canvas, BG, canvas_pos, brush_size * 3)

        elif event.type == pygame.MOUSEMOTION and drawing:
            if tool == "eraser" and mouse_pos[1] > PANEL_H:
                pygame.draw.circle(canvas, BG, canvas_pos, brush_size * 3)

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and drawing:
            drawing = False
            end_pos = (mouse_pos[0], max(0, mouse_pos[1] - PANEL_H))
            if tool == "rect":
                x = min(start_pos[0], end_pos[0])
                y = min(start_pos[1], end_pos[1])
                w = abs(end_pos[0] - start_pos[0])
                h = abs(end_pos[1] - start_pos[1])
                pygame.draw.rect(canvas, current_color, (x, y, w, h), brush_size)
            elif tool == "circle":
                radius = int(math.hypot(end_pos[0] - start_pos[0], end_pos[1] - start_pos[1]))
                if radius > 0:
                    pygame.draw.circle(canvas, current_color, start_pos, radius, brush_size)

    screen.blit(canvas, (0, PANEL_H))

    # Предпросмотр фигуры во время перетаскивания
    if drawing and tool in ("rect", "circle") and mouse_pos[1] > PANEL_H:
        if tool == "rect":
            x = min(start_pos[0], canvas_pos[0])
            y = min(start_pos[1], canvas_pos[1])
            w = abs(canvas_pos[0] - start_pos[0])
            h = abs(canvas_pos[1] - start_pos[1])
            pygame.draw.rect(screen, current_color, (x, PANEL_H + y, w, h), brush_size)
        elif tool == "circle":
            radius = int(math.hypot(canvas_pos[0] - start_pos[0], canvas_pos[1] - start_pos[1]))
            if radius > 0:
                pygame.draw.circle(
                    screen, current_color, (start_pos[0], PANEL_H + start_pos[1]), radius, brush_size
                )

    # Верхняя панель управления
    pygame.draw.rect(screen, PANEL_BG, (0, 0, WIDTH, PANEL_H))
    labels = {"rect": "Rect", "circle": "Circle", "eraser": "Eraser"}
    for name, rect in tool_rects.items():
        border = (20, 20, 20) if tool == name else (150, 150, 150)
        pygame.draw.rect(screen, (245, 245, 245), rect)
        pygame.draw.rect(screen, border, rect, 2)
        txt = font.render(labels[name], True, (0, 0, 0))
        screen.blit(txt, txt.get_rect(center=rect.center))

    for rect, col in color_rects:
        pygame.draw.rect(screen, col, rect)
        if col == current_color and tool != "eraser":
            pygame.draw.rect(screen, (0, 0, 0), rect.inflate(6, 6), 2)

    pygame.display.flip()
    clock.tick(60)