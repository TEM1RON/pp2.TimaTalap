import random
import pygame
from persistence import CAR_COLORS, DIFFICULTY_CONFIG

ROAD_WIDTH = 360
ROAD_X = 50
LANES = 4
LANE_WIDTH = ROAD_WIDTH // LANES
GOAL_DISTANCE = 1000.0  # Дистанция трассы в метрах до финиша

COIN_TIERS = [
    (1, (255, 210, 0), 9),
    (2, (255, 130, 0), 11),
    (5, (0, 215, 235), 13),
]

POWERUP_TYPES = ["nitro", "shield", "repair"]
POWERUP_COLORS = {
    "nitro": (255, 165, 0),
    "shield": (60, 190, 255),
    "repair": (80, 230, 120),
}


def lane_center_x(lane):
    return ROAD_X + lane * LANE_WIDTH + LANE_WIDTH // 2


class RacerGame:
    def __init__(self, screen, clock, fonts, username, settings):
        self.screen = screen
        self.clock = clock
        self.font_big, self.font_med, self.font_sm = fonts
        self.username = username
        self.settings = settings

        diff = DIFFICULTY_CONFIG[settings["difficulty"]]
        self.base_enemy_speed = diff["enemy_speed"]
        self.spawn_interval = diff["spawn_interval"]
        self.speed_scale = diff["speed_scale"]

        # Игрок
        self.player_color = CAR_COLORS[settings["car_color"]]
        self.player_lane = 1
        self.player_rect = pygame.Rect(0, 0, 38, 68)
        self.player_rect.center = (lane_center_x(self.player_lane), screen.get_height() - 75)

        # Прогресс, очки и скорость врагов
        self.score = 0
        self.coins = 0
        self.distance = 0.0
        self.enemy_speed = self.base_enemy_speed
        self.last_speedup_tier = 0
        self.road_scroll = 0.0

        # Сущности на дороге
        self.traffic = []     # {"lane": int, "rect": Rect, "speed": float}
        self.hazards = []     # {"lane": int, "rect": Rect, "kind": "oil"|"pothole"|"barrier"}
        self.coins_list = []  # {"lane": int, "rect": Rect, "weight": int, "color": tuple, "radius": int}
        self.powerups = []    # {"lane": int, "rect": Rect, "kind": str, "expires_at": int}

        # Динамические события трассы
        self.moving_barrier = {
            "active": False,
            "lane": 0,
            "dir": 1,
            "rect": pygame.Rect(0, -30, LANE_WIDTH - 14, 22),
            "timer": 0.0,
        }
        self.nitro_strip = {
            "active": False,
            "lane": 2,
            "rect": pygame.Rect(0, -90, LANE_WIDTH - 16, 80),
            "cooldown": 4.0,
        }
        self.slow_until = 0.0

        # Активный power-up (только один одновременно)
        self.active_powerup = None  # {"kind": "nitro"|"shield", "end_time": int}

        # Таймеры спавна
        self.traffic_timer = 0.4
        self.hazard_timer = 1.1
        self.coin_timer = 0.9
        self.powerup_timer = 4.5

        # Опциональный простой звук через pygame.mixer
        self.sound_enabled = bool(settings.get("sound", True))
        self.beep = None
        if self.sound_enabled and pygame.mixer.get_init():
            try:
                sample_rate = 22050
                duration = 0.06
                buf = bytearray()
                import math
                for i in range(int(sample_rate * duration)):
                    val = int(120 * math.sin(2 * math.pi * 660 * i / sample_rate))
                    buf.append(val & 0xFF)
                self.beep = pygame.mixer.Sound(buffer=bytes(buf))
            except Exception:
                self.beep = None

    def play_cue(self):
        if self.sound_enabled and self.beep:
            self.beep.play()

    def _difficulty_factor(self):
        # Плавное усложнение по мере прохождения дистанции
        progress = min(1.0, self.distance / GOAL_DISTANCE)
        return self.speed_scale * (1.0 + 0.65 * progress)

    def _is_safe_spawn(self, lane, y_pos, min_gap=110):
        # Не спавним рядом с игроком и поверх других объектов
        if abs(self.player_rect.centery - y_pos) < min_gap:
            return False
        for item in self.traffic + self.hazards:
            if item["lane"] == lane and abs(item["rect"].centery - y_pos) < min_gap:
                return False
        return True

    def spawn_traffic(self):
        lane = random.randint(0, LANES - 1)
        y_pos = -50
        if not self._is_safe_spawn(lane, y_pos, min_gap=125):
            return
        rect = pygame.Rect(0, 0, 38, 68)
        rect.center = (lane_center_x(lane), y_pos)
        speed = self.enemy_speed * random.uniform(0.9, 1.12)
        self.traffic.append({"lane": lane, "rect": rect, "speed": speed})

    def spawn_hazard(self):
        lane = random.randint(0, LANES - 1)
        # Оставляем хотя бы одну свободную от опасностей полосу, чтобы оставался безопасный путь
        busy_lanes = {h["lane"] for h in self.hazards if h["rect"].y < 240}
        if len(busy_lanes) >= LANES - 1 and lane in busy_lanes:
            return
        y_pos = -35
        if not self._is_safe_spawn(lane, y_pos, min_gap=115):
            return
        kind = random.choice(["oil", "pothole", "barrier"])
        rect = pygame.Rect(0, 0, LANE_WIDTH - 16, 26)
        rect.center = (lane_center_x(lane), y_pos)
        self.hazards.append({"lane": lane, "rect": rect, "kind": kind})

    def spawn_coin(self):
        lane = random.randint(0, LANES - 1)
        weight, color, radius = random.choice(COIN_TIERS)
        rect = pygame.Rect(0, 0, radius * 2, radius * 2)
        rect.center = (lane_center_x(lane), -25)
        self.coins_list.append(
            {"lane": lane, "rect": rect, "weight": weight, "color": color, "radius": radius}
        )

    def spawn_powerup(self, now_ms):
        if len(self.powerups) >= 2:
            return
        lane = random.randint(0, LANES - 1)
        kind = random.choice(POWERUP_TYPES)
        rect = pygame.Rect(0, 0, 28, 28)
        rect.center = (lane_center_x(lane), -25)
        self.powerups.append(
            {
                "lane": lane,
                "rect": rect,
                "kind": kind,
                "expires_at": now_ms + 7000,  # Исчезает через 7 сек, если не подобрали
            }
        )

    def apply_powerup(self, kind, now_ms):
        self.play_cue()
        if kind == "repair":
            # Мгновенный эффект: убирает ближайшие опасности/трафик рядом с игроком и даёт бонус
            self.hazards = [h for h in self.hazards if abs(h["rect"].centery - self.player_rect.centery) > 150]
            self.traffic = [t for t in self.traffic if abs(t["rect"].centery - self.player_rect.centery) > 140]
            self.score += 50
            return

        # Правило: только один активный power-up одновременно
        duration = 4000 if kind == "nitro" else 6000
        self.active_powerup = {"kind": kind, "end_time": now_ms + duration}
        self.score += 25

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_LEFT, pygame.K_a):
                self.player_lane = max(0, self.player_lane - 1)
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                self.player_lane = min(LANES - 1, self.player_lane + 1)

    def update(self, dt, now_ms):
        # Плавное подтягивание машины игрока к центру выбранной полосы
        target_x = lane_center_x(self.player_lane)
        diff_x = target_x - self.player_rect.centerx
        self.player_rect.centerx += int(diff_x * min(1.0, dt * 18))

        if self.active_powerup and now_ms >= self.active_powerup["end_time"]:
            self.active_powerup = None

        nitro_active = self.active_powerup is not None and self.active_powerup["kind"] == "nitro"
        shield_active = self.active_powerup is not None and self.active_powerup["kind"] == "shield"
        slowed = now_ms < self.slow_until

        speed_mult = 1.65 if nitro_active else (0.62 if slowed else 1.0)
        scroll_speed = (self.base_enemy_speed * 0.9 + self.enemy_speed * 0.35) * speed_mult

        # Дистанция и базовый счёт за пройденный путь
        step_meters = scroll_speed * dt * 12
        self.distance += step_meters
        self.score += int(step_meters * 0.5)

        if self.distance >= GOAL_DISTANCE:
            self.score += 250
            return "finished"

        # Прокрутка разметки дороги
        self.road_scroll = (self.road_scroll + scroll_speed * dt * 60) % 48

        # Таймеры спавна с учётом сложности
        diff_factor = self._difficulty_factor()
        self.traffic_timer -= dt * diff_factor
        self.hazard_timer -= dt * diff_factor
        self.coin_timer -= dt
        self.powerup_timer -= dt

        if self.traffic_timer <= 0:
            self.spawn_traffic()
            self.traffic_timer = max(0.32, self.spawn_interval * random.uniform(0.75, 1.25))

        if self.hazard_timer <= 0:
            self.spawn_hazard()
            self.hazard_timer = max(0.65, 1.55 * random.uniform(0.8, 1.3) / diff_factor)

        if self.coin_timer <= 0:
            self.spawn_coin()
            self.coin_timer = random.uniform(0.8, 1.45)

        if self.powerup_timer <= 0:
            self.spawn_powerup(now_ms)
            self.powerup_timer = random.uniform(4.5, 7.5)

        # Динамическое событие 1: движущийся барьер между полосами
        mb = self.moving_barrier
        if not mb["active"]:
            mb["timer"] -= dt
            if mb["timer"] <= 0:
                mb["active"] = True
                mb["lane"] = random.choice([0, 2])
                mb["dir"] = 1 if mb["lane"] < 2 else -1
                mb["rect"].topleft = (lane_center_x(mb["lane"]) - mb["rect"].width // 2, -30)
        else:
            mb["rect"].y += int(scroll_speed * 0.85 * dt * 60)
            mb["rect"].x += int(mb["dir"] * 95 * dt)
            if mb["rect"].left <= ROAD_X + 4:
                mb["rect"].left = ROAD_X + 4
                mb["dir"] = 1
            elif mb["rect"].right >= ROAD_X + ROAD_WIDTH - 4:
                mb["rect"].right = ROAD_X + ROAD_WIDTH - 4
                mb["dir"] = -1
            if mb["rect"].top > self.screen.get_height():
                mb["active"] = False
                mb["timer"] = random.uniform(4.0, 7.0)

        # Динамическое событие 2: нитро-полоса на дороге
        ns = self.nitro_strip
        if not ns["active"]:
            ns["cooldown"] -= dt
            if ns["cooldown"] <= 0:
                ns["active"] = True
                ns["lane"] = random.randint(0, LANES - 1)
                ns["rect"].topleft = (lane_center_x(ns["lane"]) - ns["rect"].width // 2, -90)
        else:
            ns["rect"].y += int(scroll_speed * dt * 60)
            if self.player_rect.colliderect(ns["rect"]):
                self.apply_powerup("nitro", now_ms)
                ns["active"] = False
                ns["cooldown"] = 6.0
            elif ns["rect"].top > self.screen.get_height():
                ns["active"] = False
                ns["cooldown"] = random.uniform(5.0, 8.0)

        # Движение трафика и проверка столкновений
        remaining_traffic = []
        for t in self.traffic:
            t["rect"].y += int((t["speed"] + scroll_speed * 0.35) * dt * 60)
            if self.player_rect.colliderect(t["rect"]):
                if shield_active:
                    self.active_powerup = None
                    self.play_cue()
                    continue
                return "gameover"
            if t["rect"].top <= self.screen.get_height():
                remaining_traffic.append(t)
        self.traffic = remaining_traffic

        # Движение опасностей и их эффекты
        remaining_hazards = []
        for h in self.hazards:
            h["rect"].y += int(scroll_speed * dt * 60)
            if self.player_rect.colliderect(h["rect"]):
                if h["kind"] in ("oil", "pothole"):
                    self.slow_until = now_ms + 1800
                    self.score = max(0, self.score - 10)
                    continue
                elif h["kind"] == "barrier":
                    if shield_active:
                        self.active_powerup = None
                        self.play_cue()
                        continue
                    return "gameover"
            if h["rect"].top <= self.screen.get_height():
                remaining_hazards.append(h)
        self.hazards = remaining_hazards

        if mb["active"] and self.player_rect.colliderect(mb["rect"]):
            if shield_active:
                self.active_powerup = None
                mb["active"] = False
                mb["timer"] = 4.0
                self.play_cue()
            else:
                return "gameover"

        # Сбор монет и рост скорости врага каждые 5 очков монет (из Practice 11)
        remaining_coins = []
        for c in self.coins_list:
            c["rect"].y += int(scroll_speed * dt * 60)
            if self.player_rect.colliderect(c["rect"]):
                self.coins += c["weight"]
                self.score += c["weight"] * 10
                self.play_cue()
                tier = self.coins // 5
                if tier > self.last_speedup_tier:
                    self.enemy_speed += (tier - self.last_speedup_tier) * 0.6
                    self.last_speedup_tier = tier
                continue
            if c["rect"].top <= self.screen.get_height():
                remaining_coins.append(c)
        self.coins_list = remaining_coins

        # Подбор power-up'ов и удаление просроченных
        remaining_powerups = []
        for p in self.powerups:
            p["rect"].y += int(scroll_speed * dt * 60)
            if now_ms >= p["expires_at"]:
                continue
            if self.player_rect.colliderect(p["rect"]):
                self.apply_powerup(p["kind"], now_ms)
                continue
            if p["rect"].top <= self.screen.get_height():
                remaining_powerups.append(p)
        self.powerups = remaining_powerups

        return None

    def draw(self, now_ms):
        h = self.screen.get_height()
        self.screen.fill((34, 95, 48))  # Обочина

        # Дорога
        pygame.draw.rect(self.screen, (72, 76, 84), (ROAD_X, 0, ROAD_WIDTH, h))
        pygame.draw.line(self.screen, (235, 235, 235), (ROAD_X, 0), (ROAD_X, h), 4)
        pygame.draw.line(self.screen, (235, 235, 235), (ROAD_X + ROAD_WIDTH, 0), (ROAD_X + ROAD_WIDTH, h), 4)

        # Разметка полос
        for lane in range(1, LANES):
            lx = ROAD_X + lane * LANE_WIDTH
            y = -48 + int(self.road_scroll)
            while y < h:
                pygame.draw.rect(self.screen, (220, 220, 220), (lx - 2, y, 4, 26))
                y += 48

        # Нитро-полоса на дороге
        if self.nitro_strip["active"]:
            pygame.draw.rect(self.screen, (255, 150, 20), self.nitro_strip["rect"], border_radius=6)
            lbl = self.font_sm.render("NITRO", True, (25, 25, 25))
            self.screen.blit(lbl, lbl.get_rect(center=self.nitro_strip["rect"].center))

        # Опасности на дороге
        hazard_colors = {"oil": (35, 35, 45), "pothole": (110, 75, 45), "barrier": (215, 55, 55)}
        for hz in self.hazards:
            pygame.draw.rect(self.screen, hazard_colors[hz["kind"]], hz["rect"], border_radius=5)
            tag = self.font_sm.render(hz["kind"][0].upper(), True, (255, 255, 255))
            self.screen.blit(tag, tag.get_rect(center=hz["rect"].center))

        # Движущийся барьер
        if self.moving_barrier["active"]:
            pygame.draw.rect(self.screen, (240, 80, 40), self.moving_barrier["rect"], border_radius=5)

        # Монеты
        for c in self.coins_list:
            pygame.draw.circle(self.screen, c["color"], c["rect"].center, c["radius"])
            w_txt = self.font_sm.render(str(c["weight"]), True, (20, 20, 20))
            self.screen.blit(w_txt, w_txt.get_rect(center=c["rect"].center))

        # Power-up'ы
        for p in self.powerups:
            col = POWERUP_COLORS[p["kind"]]
            pygame.draw.rect(self.screen, col, p["rect"], border_radius=6)
            pygame.draw.rect(self.screen, (255, 255, 255), p["rect"], 2, border_radius=6)
            letter = p["kind"][0].upper()
            ptxt = self.font_sm.render(letter, True, (15, 15, 15))
            self.screen.blit(ptxt, ptxt.get_rect(center=p["rect"].center))

        # Трафик
        for t in self.traffic:
            pygame.draw.rect(self.screen, (210, 50, 50), t["rect"], border_radius=6)
            pygame.draw.rect(self.screen, (255, 230, 230), t["rect"], 2, border_radius=6)

        # Машина игрока + визуал щита
        pygame.draw.rect(self.screen, self.player_color, self.player_rect, border_radius=6)
        pygame.draw.rect(self.screen, (255, 255, 255), self.player_rect, 2, border_radius=6)
        if self.active_powerup and self.active_powerup["kind"] == "shield":
            pygame.draw.rect(self.screen, (70, 205, 255), self.player_rect.inflate(10, 10), 3, border_radius=10)

        # HUD сверху: счёт, монеты, дистанция и активный power-up
        hud_bg = pygame.Rect(0, 0, self.screen.get_width(), 64)
        pygame.draw.rect(self.screen, (15, 18, 24), hud_bg)

        rem_dist = max(0.0, GOAL_DISTANCE - self.distance)
        top_line = self.font_sm.render(
            f"Score: {self.score}  |  Coins: {self.coins}  |  {self.distance:.0f}m / {rem_dist:.0f}m left",
            True,
            (245, 248, 252),
        )
        self.screen.blit(top_line, (12, 8))

        if self.active_powerup:
            rem_sec = max(0.0, (self.active_powerup["end_time"] - now_ms) / 1000.0)
            p_line = self.font_sm.render(
                f"Active: {self.active_powerup['kind'].upper()} ({rem_sec:.1f}s)",
                True,
                POWERUP_COLORS[self.active_powerup["kind"]],
            )
        elif now_ms < self.slow_until:
            p_line = self.font_sm.render("HAZARD SLOWDOWN!", True, (255, 120, 120))
        else:
            p_line = self.font_sm.render("A/D or Left/Right to steer", True, (155, 165, 180))
        self.screen.blit(p_line, (12, 34))