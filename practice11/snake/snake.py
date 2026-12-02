import random
import sys
import pygame

pygame.init()
CELL = 20
COLS, ROWS = 30, 25
WIDTH, HEIGHT = COLS * CELL, ROWS * CELL
HUD_HEIGHT = 40

screen = pygame.display.set_mode((WIDTH, HEIGHT + HUD_HEIGHT))
pygame.display.set_caption("Snake - Practice 11")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 19, bold=True)

BG_COLOR = (20, 24, 28)
GRID_COLOR = (35, 40, 46)
WALL_COLOR = (200, 50, 50)
SNAKE_COLOR = (50, 215, 90)
TEXT_COLOR = (240, 240, 240)
WHITE = (255, 255, 255)

# Food variants: (weight, color, lifetime_ms)
FOOD_VARIANTS = [
    (1, (245, 185, 35), 9000),  # Standard food: +1 pt, 9s timer
    (2, (255, 120, 35), 7000),  # Medium food: +2 pts, 7s timer
    (5, (235, 70, 140), 5000),  # Bonus food: +5 pts, 5s timer
]

snake = [
    (COLS // 2, ROWS // 2),
    (COLS // 2 - 1, ROWS // 2),
    (COLS // 2 - 2, ROWS // 2),
]
direction = (1, 0)
score = 0
level = 1
base_fps = 8


def create_food(snake_body):
  """Spawn weighted food inside playable bounds away from snake and outer walls."""
  while True:
    pos = (random.randint(1, COLS - 2), random.randint(1, ROWS - 2))
    if pos not in snake_body:
      weight, color, lifetime_ms = random.choice(FOOD_VARIANTS)
      expires_at = pygame.time.get_ticks() + lifetime_ms
      return {
          "pos": pos,
          "weight": weight,
          "color": color,
          "lifetime_ms": lifetime_ms,
          "expires_at": expires_at,
      }


food = create_food(snake)

while True:
  now = pygame.time.get_ticks()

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

  # Respawn food if its timer expires before being eaten
  if now >= food["expires_at"]:
    food = create_food(snake)

  new_head = (snake[0][0] + direction[0], snake[0][1] + direction[1])

  # Check outer wall collision and self-collision
  hit_wall = (
      new_head[0] <= 0
      or new_head[0] >= COLS - 1
      or new_head[1] <= 0
      or new_head[1] >= ROWS - 1
  )
  if hit_wall or new_head in snake:
    pygame.quit()
    sys.exit()

  snake