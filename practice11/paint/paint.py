import math
import sys
import pygame

pygame.init()
WIDTH, HEIGHT = 920, 620
PANEL_H = 60
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Paint - Practice 11")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 14, bold=True)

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
tool = "square"  # "square", "right_tri", "eq_tri", "rhombus", "eraser"
brush_size = 3
drawing = False
start_pos = None

TOOLS = ["square", "right_tri", "eq_tri", "rhombus", "eraser"]
LABELS = {
    "square": "Square",
    "right_tri": "Right Tri",
    "eq_tri": "Eq Tri",
    "rhombus": "Rhombus",
    "eraser": "Eraser",
}

tool_rects = {
    name: pygame.Rect(10 + idx * 92, 12, 86, 36) for idx, name in enumerate(TOOLS)
}
color_rects = [
    (pygame.Rect(480 + i * 38, 14, 30, 30), col) for i, col in enumerate(COLORS)
]


def get_shape_points(shape, p1, p2):
    """Return polygon vertices for geometric shapes defined by drag start p1 and end p2."""
    x1, y1 = p1
    x2, y2 = p2
    dx = x2 - x1
    dy = y2 - y1

    if shape == "square":
        side = max(abs(dx), abs(dy))
        sx = 1 if dx >= 0 else -1
        sy = 1 if dy >= 0 else -1
        return [
            (x1, y1),
            (x1 + sx * side, y1),
            (x1 + sx * side, y1 + sy * side),
            (x1, y1 + sy * side),
        ]

    if shape == "right_tri":
        # Right angle at bottom-left corner of bounding box
        return [(x1, y1), (x1, y2), (x2, y2)]

    if shape == "eq_tri":
        # Equilateral triangle with side length from drag distance
        side = math.hypot(dx, dy)
        if side == 0:
            return []
        height = side * math.sqrt(3) / 2
        cx = (x1 + x2) / 2
        top = (cx, y1 - height / 2)
        left = (cx - side / 2, y1 + height / 2)
        right = (cx + side / 2, y1 + height / 2)
        return [top, right, left]

    if shape == "rhombus":
        # Diamond centered on bounding box
        mid_x = (x1 + x2) / 2
        mid_y = (y1 + y2) / 2
        return [(mid_x, y1), (x2, mid_y), (mid_x, y2), (x1, mid_y)]

    return []


def draw_shape(surface, shape, p1, p2, color, width):
    if shape == "eraser":
        return
    pts = get_shape_points(shape, p1, p2)
    if len(pts) >= 3:
        pygame.draw.polygon(surface, color, pts, width)


while True:
    mouse_pos = pygame.mouse.get_pos()
    canvas_pos = (mouse_pos[0], mouse_pos[1] - PANEL_H)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for name, rect in tool_rects.items():
                if rect.collidepoint(mouse_pos):
                    tool = name

            for rect, col in color_rects:
                if rect.collidepoint(mouse_pos):
                    current_color = col
                    if tool == "eraser":
                        tool = "square"

            if mouse_pos[1] > PANEL_H:
                drawing = True
                start_pos = canvas_pos
                if tool == "eraser":
                    pygame.draw.circle(canvas, BG, canvas_pos, brush_size * 4)

        elif event.type == pygame.MOUSEMOTION and drawing:
            if tool == "eraser" and mouse_pos[1] > PANEL_H:
                pygame.draw.circle(canvas, BG, canvas_pos, brush_size * 4)

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and drawing:
            drawing = False
            end_pos = (mouse_pos[0], max(0, mouse_pos[1] - PANEL_H))
            if tool != "eraser":
                draw_shape(canvas, tool, start_pos, end_pos, current_color, brush_size)

    # Render saved canvas
    screen.blit(canvas, (0, PANEL_H))

    # Live preview while dragging a shape
    if drawing and tool != "eraser" and mouse_pos[1] > PANEL_H:
        pts = get_shape_points(tool, start_pos, canvas_pos)
        if len(pts) >= 3:
            shifted = [(px, py + PANEL_H) for px, py in pts]
            pygame.draw.polygon(screen, current_color, shifted, brush_size)

    # Top toolbar
    pygame.draw.rect(screen, PANEL_BG, (0, 0, WIDTH, PANEL_H))
    for name, rect in tool_rects.items():
        border = (20, 20, 20) if tool == name else (150, 150, 150)
        pygame.draw.rect(screen, (245, 245, 245), rect)
        pygame.draw.rect(screen, border, rect, 2)
        txt = font.render(LABELS[name], True, (0, 0, 0))
        screen.blit(txt, txt.get_rect(center=rect.center))

    for rect, col in color_rects:
        pygame.draw.rect(screen, col, rect)
        if col == current_color and tool != "eraser":
            pygame.draw.rect(screen, (0, 0, 0), rect.inflate(6, 6), 2)

    pygame.display.flip()
    clock.tick(60)