import random
import sys
import pygame

pygame.init()
WIDTH, HEIGHT = 400, 600
FPS = 60
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Racer - Practice 11")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 22, bold=True)

# Colors
WHITE = (255, 255, 255)
GRAY = (95, 95, 100)
RED = (220, 45, 45)
BLUE = (45, 115, 235)
GOLD = (255, 210, 0)
ORANGE = (255, 130, 0)
CYAN = (0, 215, 235)

# Coin tiers: (weight, color, radius)
COIN_TYPES = [
    (1, GOLD, 10),
    (2, ORANGE, 12),
    (5, CYAN, 14),
]

N_COINS_FOR_SPEEDUP = 5  # Increase enemy speed every 5 earned coin points


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((40, 70))
        self.image.fill(BLUE)
        self.rect = self.image.get_rect(center=(WIDTH // 2, HEIGHT - 60))
        self.speed = 6

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.move_ip(-self.speed, 0)
        if keys[pygame.K_RIGHT] and self.rect.right < WIDTH:
            self.rect.move_ip(self.speed, 0)


class Enemy(pygame.sprite.Sprite):
    def __init__(self, speed=5):
        super().__init__()
        self.image = pygame.Surface((40, 70))
        self.image.fill(RED)
        self.rect = self.image.get_rect(center=(random.randint(40, WIDTH - 40), -40))
        self.speed = speed

    def update(self):
        self.rect.move_ip(0, self.speed)
        if self.rect.top > HEIGHT:
            self.rect.top = -70
            self.rect.centerx = random.randint(40, WIDTH - 40)


class Coin(pygame.sprite.Sprite):
    def __init__(self, speed=5):
        super().__init__()
        # Pick a random coin weight and matching visual style
        self.weight, color, radius = random.choice(COIN_TYPES)
        size = radius * 2
        self.image = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(self.image, color, (radius, radius), radius)
        self.rect = self.image.get_rect(center=(random.randint(30, WIDTH - 30), -size))
        self.speed = speed

    def update(self):
        self.rect.move_ip(0, self.speed)
        if self.rect.top > HEIGHT:
            self.kill()


player = Player()
enemy = Enemy(speed=5)
enemies = pygame.sprite.Group(enemy)
coins = pygame.sprite.Group()
all_sprites = pygame.sprite.Group(player, enemy)

SPAWN_COIN = pygame.USEREVENT + 1
pygame.time.set_timer(SPAWN_COIN, 1400)

coins_total = 0
last_speedup_tier = 0
road_y = 0

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == SPAWN_COIN:
            coin = Coin(speed=enemy.speed)
            coins.add(coin)
            all_sprites.add(coin)

    # Scroll road lane markings
    road_y = (road_y + enemy.speed) % 40
    screen.fill(GRAY)
    for y in range(-40, HEIGHT, 40):
        pygame.draw.rect(screen, WHITE, (WIDTH // 2 - 5, y + road_y, 10, 20))

    all_sprites.update()
    all_sprites.draw(screen)

    # Collect weighted coins and add their weight to total points
    collected = pygame.sprite.spritecollide(player, coins, dokill=True)
    if collected:
        coins_total += sum(c.weight for c in collected)

        # Increase enemy speed whenever player crosses another N-coin threshold
        speedup_tier = coins_total // N_COINS_FOR_SPEEDUP
        if speedup_tier > last_speedup_tier:
            enemy.speed += speedup_tier - last_speedup_tier
            last_speedup_tier = speedup_tier

    # End game on enemy collision
    if pygame.sprite.spritecollideany(player, enemies):
        pygame.quit()
        sys.exit()

    # HUD in top-right corner
    hud = font.render(f"Coins: {coins_total} | Speed: {enemy.speed}", True, GOLD)
    screen.blit(hud, (WIDTH - hud.get_width() - 12, 12))

    pygame.display.flip()
    clock.tick(FPS)