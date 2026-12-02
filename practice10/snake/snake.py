import random
import sys
import pygame

pygame.init()
CELL = 20
COLS, ROWS = 30, 25
WIDTH, HEIGHT = COLS * CELL, ROWS * CELL
HUD_HEIGHT = 40  # Верхняя панель для счета и уровня

screen = pygame.display.set_mode((WIDTH, HEIGHT + HUD_HEIGHT))
pygame.display.set_caption("Snake - Practice 10")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 20, bold=True)

BG_COLOR = (20, 24, 28)
GRID_COLOR = (35, 40, 46)
WALL_COLOR = (200, 50, 50)
SNAKE_COLOR = (50, 215, 90)
FOOD_COLOR = (245, 185, 35)
TEXT_COLOR = (240, 240, 240)

snake = [(COLS // 2, ROWS // 2), (COLS // 2 - 1, ROWS // 2), (COLS // 2 - 2, ROWS // 2)]
direction = (1, 0)
score = 0
level = 1
base_fps = 8
FOODS_PER_LEVEL = 3  # Каждые 3 съеденные еды повышают уровень


def spawn_food(snake_body):
    # Генерируем позицию, пока она не окажется на змейке или стене (стена по внешнему краю)
    while True:
        pos = (random.randint(1, COLS - 2), random.randint(1, ROWS - 2))
        if pos not in snake_body:
            return pos


food = spawn_food(snake)

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and direction != (0, 1):
                direction = (0, -1)
            elif event.key == pygame.K_DOWN and direction != (0, -1):
                direction = (0, 1)
            elif event.key == pygame.K_LEFT and direction != (1, 0):
                direction = (-1, 0)
            elif event.key == pygame.K_RIGHT and direction != (-1, 0):
                direction = (1, 0)

    new_head = (snake[0][0] + direction[0], snake[0][1] + direction[1])

    # Проверка столкновения со стеной/границей игрового поля и самопересечения
    hit_wall = (
        new_head[0] <= 0
        or new_head[0] >= COLS - 1
        or new_head[1] <= 0
        or new_head[1] >= ROWS - 1
    )
    if hit_wall or new_head in snake:
        pygame.quit()
        sys.exit()

    snake.insert(0, new_head)

    if new_head == food:
        score += 1
        # Повышение уровня и скорости каждые FOODS_PER_LEVEL очков
        new_level = score // FOODS_PER_LEVEL + 1
        if new_level > level:
            level = new_level
        food = spawn_food(snake)
    else:
        snake.pop()

    # Отрисовка
    screen.fill(BG_COLOR)
    pygame.draw.rect(screen, (15, 17, 20), (0, 0, WIDTH, HUD_HEIGHT))
    hud = font.render(f"Score: {score}   |   Level: {level}", True, TEXT_COLOR)
    screen.blit(hud, (15, 9))

    # Игровое поле со смещением на HUD_HEIGHT
    for x in range(COLS):
        for y in range(ROWS):
            rect = pygame.Rect(x * CELL, HUD_HEIGHT + y * CELL, CELL, CELL)
            if x == 0 or x == COLS - 1 or y == 0 or y == ROWS - 1:
                pygame.draw.rect(screen, WALL_COLOR, rect)
            else:
                pygame.draw.rect(screen, GRID_COLOR, rect, 1)

    # Еда
    pygame.draw.rect(
        screen, FOOD_COLOR, (food[0] * CELL, HUD_HEIGHT + food[1] * CELL, CELL, CELL)
    )

    # Змейка
    for segment in snake:
        pygame.draw.rect(
            screen,
            SNAKE_COLOR,
            (segment[0] * CELL + 1, HUD_HEIGHT + segment[1] * CELL + 1, CELL - 2, CELL - 2),
        )

    pygame.display.flip()
    # Увеличение скорости с ростом уровня
    clock.tick(base_fps + (level - 1) * 2)