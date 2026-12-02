import math
import random
import struct
import pygame
from config import (
    WIDTH, HEIGHT, CELL_SIZE, TOP_BAR_HEIGHT,
    BLACK, WHITE, GRAY, RED, DARK_RED, GOLD,
    CYAN, ORANGE, PURPLE, OBSTACLE_COLOR
)


def make_beep(freq=440, duration_ms=90, volume=0.2) -> pygame.mixer.Sound | None:
    try:
        sample_rate = 22050
        n_samples = int(sample_rate * duration_ms / 1000)
        buf = bytearray()
        for i in range(n_samples):
            val = int(volume * 32767 * math.sin(2 * math.pi * freq * i / sample_rate))
            buf.extend(struct.pack("<h", val))
        return pygame.mixer.Sound(buffer=bytes(buf))
    except Exception:
        return None


class SnakeGame:
    def __init__(self, settings: dict, personal_best: int = 0):
        self.settings = settings
        self.personal_best = personal_best

        self.eat_sound = make_beep(580, 70)
        self.power_sound = make_beep(820, 110)
        self.poison_sound = make_beep(190, 140)
        self.crash_sound = make_beep(120, 250)

        self.reset()

    def play_sound(self, snd):
        if self.settings.get("sound", True) and snd:
            snd.play()

    def reset(self):
        start_x = (WIDTH // 2 // CELL_SIZE) * CELL_SIZE
        start_y = ((HEIGHT + TOP_BAR_HEIGHT) // 2 // CELL_SIZE) * CELL_SIZE
        self.snake = [
            (start_x, start_y),
            (start_x - CELL_SIZE, start_y),
            (start_x - 2 * CELL_SIZE, start_y),
        ]
        self.direction = (CELL_SIZE, 0)
        self.next_direction = (CELL_SIZE, 0)

        self.score = 0
        self.foods_eaten = 0
        self.level = 1
        self.base_fps = 10
        self.game_over = False

        # Сначала инициализируем поля, затем вызываем spawn_*
        self.obstacles: set[tuple[int, int]] = set()
        self.food = None
        self.poison = None
        self.poison_spawn_time = 0
        self.powerup = None
        self.active_effect = None
        self.effect_end_time = 0
        self.has_shield = False
        self.next_powerup_spawn = pygame.time.get_ticks() + 4000

        self.spawn_food()
        self.spawn_poison()

    def all_valid_cells(self) -> list[tuple[int, int]]:
        cells = []
        for x in range(0, WIDTH, CELL_SIZE):
            for y in range(TOP_BAR_HEIGHT, HEIGHT, CELL_SIZE):
                cells.append((x, y))
        return cells

    def occupied_cells(self) -> set[tuple[int, int]]:
        occ = set(self.snake) | self.obstacles
        if self.food:
            occ.add(self.food["pos"])
        if self.poison:
            occ.add(self.poison)
        if self.powerup:
            occ.add(self.powerup["pos"])
        return occ

    def get_free_cell(self) -> tuple[int, int] | None:
        free = list(set(self.all_valid_cells()) - self.occupied_cells())
        return random.choice(free) if free else None

    def spawn_food(self):
        pos = self.get_free_cell()
        if not pos:
            return
        is_bonus = random.random() < 0.25
        self.food = {
            "pos": pos,
            "points": 3 if is_bonus else 1,
            "color": GOLD if is_bonus else RED,
            "expires_at": pygame.time.get_ticks() + 6000 if is_bonus else None,
        }

    def spawn_poison(self):
        pos = self.get_free_cell()
        if pos:
            self.poison = pos
            self.poison_spawn_time = pygame.time.get_ticks()

    def spawn_powerup(self):
        pos = self.get_free_cell()
        if not pos:
            return
        p_type = random.choice(["speed", "slow", "shield"])
        self.powerup = {
            "pos": pos,
            "type": p_type,
            "spawn_time": pygame.time.get_ticks(),
        }

    def generate_obstacles(self):
        self.obstacles.clear()
        if self.level < 3:
            return

        count = min(4 + (self.level - 3) * 2, 20)
        head_x, head_y = self.snake[0]
        dx, dy = self.direction

        safe_zone = set(self.snake)
        for step in range(1, 5):
            safe_zone.add((head_x + dx * step, head_y + dy * step))

        candidates = list(set(self.all_valid_cells()) - safe_zone - self.occupied_cells())
        random.shuffle(candidates)

        for cell in candidates:
            if len(self.obstacles) >= count:
                break
            self.obstacles.add(cell)
            neighbors = [
                (head_x + CELL_SIZE, head_y),
                (head_x - CELL_SIZE, head_y),
                (head_x, head_y + CELL_SIZE),
                (head_x, head_y - CELL_SIZE),
            ]
            free_exits = sum(
                1 for nx, ny in neighbors
                if 0 <= nx < WIDTH and TOP_BAR_HEIGHT <= ny < HEIGHT
                and (nx, ny) not in self.obstacles
                and (nx, ny) not in self.snake
            )
            if free_exits < 2:
                self.obstacles.remove(cell)

    def handle_key(self, key: int):
        dx, dy = self.direction
        if key in (pygame.K_UP, pygame.K_w) and dy == 0:
            self.next_direction = (0, -CELL_SIZE)
        elif key in (pygame.K_DOWN, pygame.K_s) and dy == 0:
            self.next_direction = (0, CELL_SIZE)
        elif key in (pygame.K_LEFT, pygame.K_a) and dx == 0:
            self.next_direction = (-CELL_SIZE, 0)
        elif key in (pygame.K_RIGHT, pygame.K_d) and dx == 0:
            self.next_direction = (CELL_SIZE, 0)

    def current_fps(self) -> int:
        fps = self.base_fps + (self.level - 1) * 2
        if self.active_effect == "speed":
            return int(fps * 1.5)
        if self.active_effect == "slow":
            return max(5, int(fps * 0.6))
        return fps

    def update(self):
        if self.game_over:
            return

        now = pygame.time.get_ticks()

        if self.food and self.food["expires_at"] and now >= self.food["expires_at"]:
            self.spawn_food()

        if now - self.poison_spawn_time >= 10000:
            self.spawn_poison()

        if self.powerup:
            if now - self.powerup["spawn_time"] >= 8000:
                self.powerup = None
                self.next_powerup_spawn = now + 5000
        elif now >= self.next_powerup_spawn:
            self.spawn_powerup()

        if self.active_effect and now >= self.effect_end_time:
            self.active_effect = None

        self.direction = self.next_direction
        head_x, head_y = self.snake[0]
        new_head = (head_x + self.direction[0], head_y + self.direction[1])

        hit_wall = (
            new_head[0] < 0 or new_head[0] >= WIDTH
            or new_head[1] < TOP_BAR_HEIGHT or new_head[1] >= HEIGHT
        )
        hit_obstacle = new_head in self.obstacles
        hit_self = new_head in self.snake[:-1]

        if hit_wall or hit_obstacle or hit_self:
            if self.has_shield:
                self.has_shield = False
                self.play_sound(self.power_sound)
                if hit_wall:
                    new_head = (
                        new_head[0] % WIDTH,
                        TOP_BAR_HEIGHT + ((new_head[1] - TOP_BAR_HEIGHT) % (HEIGHT - TOP_BAR_HEIGHT))
                    )
                    if new_head in self.obstacles:
                        self.obstacles.remove(new_head)
                elif hit_obstacle:
                    self.obstacles.remove(new_head)
            else:
                self.play_sound(self.crash_sound)
                self.game_over = True
                return

        self.snake.insert(0, new_head)

        if self.food and new_head == self.food["pos"]:
            self.play_sound(self.eat_sound)
            self.score += self.food["points"]
            self.foods_eaten += 1
            if self.score > self.personal_best:
                self.personal_best = self.score

            new_level = 1 + self.foods_eaten // 4
            if new_level > self.level:
                self.level = new_level
                self.generate_obstacles()

            self.spawn_food()
        else:
            self.snake.pop()

        if self.poison and new_head == self.poison:
            self.play_sound(self.poison_sound)
            for _ in range(2):
                if self.snake:
                    self.snake.pop()
            if len(self.snake) <= 1:
                self.game_over = True
                return
            self.spawn_poison()

        if self.powerup and new_head == self.powerup["pos"]:
            self.play_sound(self.power_sound)
            p_type = self.powerup["type"]
            if p_type == "shield":
                self.has_shield = True
            else:
                self.active_effect = p_type
                self.effect_end_time = now + 5000
            self.powerup = None
            self.next_powerup_spawn = now + 6000

    def draw(self, screen: pygame.Surface, font: pygame.font.Font, small_font: pygame.font.Font):
        screen.fill(BLACK)

        if self.settings.get("grid_overlay", True):
            for x in range(0, WIDTH, CELL_SIZE):
                pygame.draw.line(screen, GRAY, (x, TOP_BAR_HEIGHT), (x, HEIGHT), 1)
            for y in range(TOP_BAR_HEIGHT, HEIGHT, CELL_SIZE):
                pygame.draw.line(screen, GRAY, (0, y), (WIDTH, y), 1)

        pygame.draw.rect(screen, (30, 30, 42), (0, 0, WIDTH, TOP_BAR_HEIGHT))
        hud_text = (
            f"Score: {self.score}   Best: {self.personal_best}   "
            f"Level: {self.level}   Len: {len(self.snake)}"
        )
        screen.blit(font.render(hud_text, True, WHITE), (15, 8))

        status_items = []
        if self.has_shield:
            status_items.append(("SHIELD", CYAN))
        if self.active_effect == "speed":
            rem = max(0.0, (self.effect_end_time - pygame.time.get_ticks()) / 1000)
            status_items.append((f"SPEED {rem:.1f}s", ORANGE))
        elif self.active_effect == "slow":
            rem = max(0.0, (self.effect_end_time - pygame.time.get_ticks()) / 1000)
            status_items.append((f"SLOW {rem:.1f}s", PURPLE))

        x_offset = WIDTH - 15
        for label, col in reversed(status_items):
            surf = small_font.render(label, True, col)
            x_offset -= surf.get_width()
            screen.blit(surf, (x_offset, 11))
            x_offset -= 15

        for ox, oy in self.obstacles:
            pygame.draw.rect(screen, OBSTACLE_COLOR, (ox + 1, oy + 1, CELL_SIZE - 2, CELL_SIZE - 2), border_radius=3)

        if self.food:
            fx, fy = self.food["pos"]
            pygame.draw.rect(screen, self.food["color"], (fx + 2, fy + 2, CELL_SIZE - 4, CELL_SIZE - 4), border_radius=6)

        if self.poison:
            px, py = self.poison
            pygame.draw.rect(screen, DARK_RED, (px + 2, py + 2, CELL_SIZE - 4, CELL_SIZE - 4), border_radius=4)
            pygame.draw.line(screen, WHITE, (px + 5, py + 5), (px + CELL_SIZE - 5, py + CELL_SIZE - 5), 2)
            pygame.draw.line(screen, WHITE, (px + CELL_SIZE - 5, py + 5), (px + 5, py + CELL_SIZE - 5), 2)

        if self.powerup:
            ux, uy = self.powerup["pos"]
            p_type = self.powerup["type"]
            color_map = {"speed": ORANGE, "slow": PURPLE, "shield": CYAN}
            letter_map = {"speed": "F", "slow": "S", "shield": "D"}
            pygame.draw.circle(screen, color_map[p_type], (ux + CELL_SIZE // 2, uy + CELL_SIZE // 2), CELL_SIZE // 2 - 2)
            lbl = small_font.render(letter_map[p_type], True, BLACK)
            screen.blit(lbl, (ux + 5, uy + 2))

        snake_color = tuple(self.settings.get("snake_color", [46, 204, 113]))
        for idx, (sx, sy) in enumerate(self.snake):
            rect = (sx + 1, sy + 1, CELL_SIZE - 2, CELL_SIZE - 2)
            pygame.draw.rect(screen, snake_color, rect, border_radius=5)
            if idx == 0 and self.has_shield:
                pygame.draw.rect(screen, CYAN, rect, width=2, border_radius=5)