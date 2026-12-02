import sys
import pygame
from persistence import (
    CAR_COLORS,
    add_score_entry,
    load_leaderboard,
    load_settings,
    save_settings,
)
from racer import RacerGame
from ui import (
    run_game_over_screen,
    run_leaderboard_screen,
    run_main_menu,
    run_settings_screen,
    run_username_screen,
)

WIDTH, HEIGHT = 460, 640


def play_session(screen, clock, fonts, username, settings):
    game = RacerGame(screen, clock, fonts, username, settings)
    while True:
        dt = clock.tick(60) / 1000.0
        now_ms = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            game.handle_event(event)

        outcome = game.update(dt, now_ms)
        game.draw(now_ms)
        pygame.display.flip()

        if outcome in ("gameover", "finished"):
            add_score_entry(username, game.score, game.distance, game.coins)
            stats = {
                "name": username,
                "score": game.score,
                "distance": game.distance,
                "coins": game.coins,
            }
            return run_game_over_screen(screen, clock, fonts, stats, finished=(outcome == "finished"))


def main():
    pygame.init()
    try:
        pygame.mixer.init()
    except Exception:
        pass

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("TSIS 3 — Racer")
    clock = pygame.time.Clock()

    fonts = (
        pygame.font.SysFont("Arial", 32, bold=True),
        pygame.font.SysFont("Arial", 22, bold=True),
        pygame.font.SysFont("Arial", 16, bold=True),
    )

    settings = load_settings()
    last_username = "Player"

    while True:
        choice = run_main_menu(screen, clock, fonts)
        if choice == "quit":
            break
        elif choice == "settings":
            run_settings_screen(screen, clock, fonts, settings, CAR_COLORS, save_settings)
        elif choice == "leaderboard":
            run_leaderboard_screen(screen, clock, fonts, load_leaderboard())
        elif choice == "play":
            username = run_username_screen(screen, clock, fonts, initial_name=last_username)
            if not username:
                continue
            last_username = username
            while True:
                next_step = play_session(screen, clock, fonts, username, settings)
                if next_step == "retry":
                    continue
                break

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()