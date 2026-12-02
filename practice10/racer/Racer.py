import random
import sys
import pygame

pygame.init()
WIDTH, HEIGHT = 400, 600
FPS = 60
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Racer - Practice 10")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 24, bold=True)

# Цвета
WHITE = (255, 255, 255)
GRAY = (100, 100, 100)
RED = (220, 40, 40)
BLUE = (40, 110, 230)
GOLD = (255, 210, 0)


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
        self.image = pygame.Surface((24, 24), pygame.SRCALPHA)
        pygame.draw.circle(self.image, GOLD, (12, 12), 12)
        self.rect = self.image.get_rect(center=(random.randint(30, WIDTH - 30), -20))
        self.speed = speed

    def update(self):
        self.rect.move_ip(0, self.speed)
        # Удаляем монету, если она ушла за нижний край экрана
        if self.rect.top > HEIGHT:
            self.kill()


player = Player()
enemy = Enemy(speed=5)
enemies = pygame.sprite.Group(enemy)
coins = pygame.sprite.Group()
all_sprites = pygame.sprite.Group(player, enemy)

SPAWN_COIN = pygame.USEREVENT + 1
pygame.time.set_timer(SPAWN_COIN, 1500)  # Новая монета каждые 1.5 сек

coins_collected = 0
road_y = 0

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        # Случайное появление монеты на дороге
        if event.type == SPAWN_COIN:
            coin = Coin(speed=enemy.speed)
            coins.add(coin)
            all_sprites.add(coin)

    # Анимация разметки дороги
    road_y = (road_y + enemy.speed) % 40
    screen.fill(GRAY)
    for y in range(-40, HEIGHT, 40):
        pygame.draw.rect(screen, WHITE, (WIDTH // 2 - 5, y + road_y, 10, 20))

    all_sprites.update()
    all_sprites.draw(screen)

    # Проверка сбора монет
    collected = pygame.sprite.spritecollide(player, coins, dokill=True)
    if collected:
        coins_collected += len(collected)

    # Столкновение с врагом
    if pygame.sprite.spritecollideany(player, enemies):
        pygame.quit()
        sys.exit()

    # Счетчик собранных монет в правом верхнем углу
    coin_text = font.render(f"Coins: {coins_collected}", True, GOLD)
    screen.blit(coin_text, (WIDTH - coin_text.get_width() - 15, 15))

    pygame.display.flip()
    clock.tick(FPS)