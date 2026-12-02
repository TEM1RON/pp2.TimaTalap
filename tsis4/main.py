import sys
import pygame
from config import (
    WIDTH, HEIGHT, BLACK, WHITE, GRAY, LIGHT_GRAY,
    GREEN, RED, GOLD, CYAN, SNAKE_COLORS,
    load_settings, save_settings
)
from db import Database
from game import SnakeGame


class Button:
    def __init__(self, rect: tuple[int, int, int, int], text: str, color=GRAY, hover_color=CYAN):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.color = color
        self.hover_color = hover_color

    def draw(self, screen: pygame.Surface, font: pygame.font.Font):
        mouse_pos = pygame.mouse.get_pos()
        is_hover = self.rect.collidepoint(mouse_pos)
        pygame.draw.rect(screen, self.hover_color if is_hover else self.color, self.rect, border_radius=8)
        pygame.draw.rect(screen, WHITE, self.rect, width=2, border_radius=8)
        txt_surf = font.render(self.text, True, WHITE)
        screen.blit(txt_surf, txt_surf.get_rect(center=self.rect.center))

    def is_clicked(self, event: pygame.event.Event) -> bool:
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos)


def main():
    pygame.mixer.pre_init(22050, -16, 1, 512)
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("TSIS 4: Snake Game - PostgreSQL & Advanced Gameplay")
    clock = pygame.time.Clock()

    title_font = pygame.font.SysFont("arial", 42, bold=True)
    font = pygame.font.SysFont("arial", 22)
    small_font = pygame.font.SysFont("arial", 16)

    db = Database()
    settings = load_settings()

    state = "MENU"
    username = "Player1"
    input_active = True
    game: SnakeGame | None = None
    personal_best = 0
    leaderboard_rows = []

    btn_play = Button((WIDTH // 2 - 120, 260, 240, 48), "Play", color=(39, 174, 96))
    btn_lb = Button((WIDTH // 2 - 120, 325, 240, 48), "Leaderboard")
    btn_settings = Button((WIDTH // 2 - 120, 390, 240, 48), "Settings")
    btn_quit = Button((WIDTH // 2 - 120, 455, 240, 48), "Quit", color=(192, 57, 43))

    btn_retry = Button((WIDTH // 2 - 120, 340, 240, 48), "Retry", color=(39, 174, 96))
    btn_menu = Button((WIDTH // 2 - 120, 405, 240, 48), "Main Menu")

    btn_back = Button((WIDTH // 2 - 100, 520, 200, 45), "Back")

    btn_grid = Button((WIDTH // 2 - 140, 180, 280, 45), "")
    btn_sound = Button((WIDTH // 2 - 140, 245, 280, 45), "")
    btn_color = Button((WIDTH // 2 - 140, 310, 280, 45), "")
    btn_save_back = Button((WIDTH // 2 - 140, 410, 280, 50), "Save & Back", color=(39, 174, 96))

    color_idx = 0
    for i, (_, rgb) in enumerate(SNAKE_COLORS):
        if rgb == settings["snake_color"]:
            color_idx = i
            break

    def start_new_game():
        nonlocal game, personal_best, state
        clean_name = username.strip() or "Player"
        personal_best = db.get_personal_best(clean_name)
        game = SnakeGame(settings, personal_best=personal_best)
        state = "PLAYING"

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if state == "MENU":
                input_box = pygame.Rect(WIDTH // 2 - 150, 185, 300, 45)
                if event.type == pygame.MOUSEBUTTONDOWN:
                    input_active = input_box.collidepoint(event.pos)

                if event.type == pygame.KEYDOWN and input_active:
                    if event.key == pygame.K_BACKSPACE:
                        username = username[:-1]
                    elif event.key == pygame.K_RETURN:
                        start_new_game()
                    elif len(username) < 20 and event.unicode.isprintable():
                        username += event.unicode

                if btn_play.is_clicked(event):
                    start_new_game()
                elif btn_lb.is_clicked(event):
                    leaderboard_rows = db.get_top_10()
                    state = "LEADERBOARD"
                elif btn_settings.is_clicked(event):
                    state = "SETTINGS"
                elif btn_quit.is_clicked(event):
                    pygame.quit()
                    sys.exit()

            elif state == "PLAYING" and game:
                if event.type == pygame.KEYDOWN:
                    game.handle_key(event.key)

            elif state == "GAME_OVER":
                if btn_retry.is_clicked(event):
                    start_new_game()
                elif btn_menu.is_clicked(event):
                    state = "MENU"

            elif state == "LEADERBOARD":
                if btn_back.is_clicked(event):
                    state = "MENU"

            elif state == "SETTINGS":
                if btn_grid.is_clicked(event):
                    settings["grid_overlay"] = not settings["grid_overlay"]
                elif btn_sound.is_clicked(event):
                    settings["sound"] = not settings["sound"]
                elif btn_color.is_clicked(event):
                    color_idx = (color_idx + 1) % len(SNAKE_COLORS)
                    settings["snake_color"] = SNAKE_COLORS[color_idx][1]
                elif btn_save_back.is_clicked(event):
                    save_settings(settings)
                    state = "MENU"

        if state == "MENU":
            screen.fill(BLACK)
            title = title_font.render("SNAKE GAME", True, GREEN)
            screen.blit(title, title.get_rect(center=(WIDTH // 2, 95)))

            prompt = small_font.render("Enter Username (click box & type):", True, LIGHT_GRAY)
            screen.blit(prompt, prompt.get_rect(center=(WIDTH // 2, 165)))

            input_box = pygame.Rect(WIDTH // 2 - 150, 185, 300, 45)
            pygame.draw.rect(screen, (35, 35, 50), input_box, border_radius=6)
            pygame.draw.rect(screen, CYAN if input_active else WHITE, input_box, width=2, border_radius=6)
            name_surf = font.render(username + ("|" if input_active else ""), True, WHITE)
            screen.blit(name_surf, name_surf.get_rect(center=input_box.center))

            for btn in (btn_play, btn_lb, btn_settings, btn_quit):
                btn.draw(screen, font)

            db_status = "DB: Connected" if db.conn else "DB: Offline (check config.py)"
            db_surf = small_font.render(db_status, True, GREEN if db.conn else RED)
            screen.blit(db_surf, (15, HEIGHT - 28))

            pygame.display.flip()
            clock.tick(30)

        elif state == "PLAYING" and game:
            game.update()
            game.draw(screen, font, small_font)
            pygame.display.flip()

            if game.game_over:
                clean_name = username.strip() or "Player"
                db.save_session(clean_name, game.score, game.level)
                personal_best = max(personal_best, db.get_personal_best(clean_name), game.score)
                state = "GAME_OVER"

            clock.tick(game.current_fps())

        elif state == "GAME_OVER" and game:
            screen.fill(BLACK)
            over_txt = title_font.render("GAME OVER", True, RED)
            screen.blit(over_txt, over_txt.get_rect(center=(WIDTH // 2, 110)))

            stats = [
                f"Player: {username.strip() or 'Player'}",
                f"Final Score: {game.score}",
                f"Level Reached: {game.level}",
                f"Personal Best: {personal_best}",
            ]
            for idx, line in enumerate(stats):
                surf = font.render(line, True, GOLD if "Best" in line else WHITE)
                screen.blit(surf, surf.get_rect(center=(WIDTH // 2, 185 + idx * 35)))

            btn_retry.draw(screen, font)
            btn_menu.draw(screen, font)
            pygame.display.flip()
            clock.tick(30)

        elif state == "LEADERBOARD":
            screen.fill(BLACK)
            header = title_font.render("TOP 10 LEADERBOARD", True, GOLD)
            screen.blit(header, header.get_rect(center=(WIDTH // 2, 60)))

            cols = ["#", "Username", "Score", "Level", "Date"]
            col_x = [80, 150, 380, 480, 580]
            for cx, c_name in zip(col_x, cols):
                screen.blit(font.render(c_name, True, CYAN), (cx, 115))
            pygame.draw.line(screen, GRAY, (60, 145), (WIDTH - 60, 145), 2)

            if not leaderboard_rows:
                empty_txt = font.render("No records found or DB disconnected.", True, LIGHT_GRAY)
                screen.blit(empty_txt, empty_txt.get_rect(center=(WIDTH // 2, 260)))
            else:
                for idx, (uname, sc, lvl, dt) in enumerate(leaderboard_rows, start=1):
                    y = 158 + (idx - 1) * 33
                    row_vals = [str(idx), str(uname), str(sc), str(lvl), str(dt)]
                    for cx, val in zip(col_x, row_vals):
                        screen.blit(small_font.render(val, True, WHITE), (cx, y))

            btn_back.draw(screen, font)
            pygame.display.flip()
            clock.tick(30)

        elif state == "SETTINGS":
            screen.fill(BLACK)
            header = title_font.render("SETTINGS", True, WHITE)
            screen.blit(header, header.get_rect(center=(WIDTH // 2, 95)))

            btn_grid.text = f"Grid Overlay: {'ON' if settings['grid_overlay'] else 'OFF'}"
            btn_sound.text = f"Sound: {'ON' if settings['sound'] else 'OFF'}"
            color_name = SNAKE_COLORS[color_idx][0]
            btn_color.text = f"Snake Color: {color_name}"

            btn_grid.draw(screen, font)
            btn_sound.draw(screen, font)
            btn_color.draw(screen, font)

            pygame.draw.rect(screen, tuple(settings["snake_color"]), (WIDTH // 2 + 155, 315, 35, 35), border_radius=6)

            btn_save_back.draw(screen, font)
            pygame.display.flip()
            clock.tick(30)


if __name__ == "__main__":
    main()  