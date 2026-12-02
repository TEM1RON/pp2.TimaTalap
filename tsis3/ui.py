import pygame


class Button:
    def __init__(self, rect, text, font, bg=(55, 65, 80), hover=(85, 100, 125), fg=(245, 245, 245)):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.font = font
        self.bg = bg
        self.hover = hover
        self.fg = fg

    def is_hovered(self, mouse_pos):
        return self.rect.collidepoint(mouse_pos)

    def draw(self, surface, mouse_pos):
        color = self.hover if self.is_hovered(mouse_pos) else self.bg
        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        pygame.draw.rect(surface, (200, 210, 225), self.rect, 2, border_radius=8)
        label = self.font.render(self.text, True, self.fg)
        surface.blit(label, label.get_rect(center=self.rect.center))


def draw_title(surface, font_big, font_sub, title, subtitle="", y=55):
    t = font_big.render(title, True, (255, 215, 40))
    surface.blit(t, t.get_rect(center=(surface.get_width() // 2, y)))
    if subtitle:
        s = font_sub.render(subtitle, True, (195, 205, 220))
        surface.blit(s, s.get_rect(center=(surface.get_width() // 2, y + 36)))


def run_username_screen(screen, clock, fonts, initial_name="Player"):
    """Экран ввода имени игрока перед стартом заезда."""
    font_big, font_med, font_sm = fonts
    username = initial_name
    confirm_btn = Button((110, 340, 240, 48), "Start Race", font_med, bg=(35, 145, 85), hover=(50, 175, 105))
    back_btn = Button((110, 402, 240, 44), "Back to Menu", font_sm)

    while True:
        mouse_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return None
                elif event.key == pygame.K_RETURN:
                    return username.strip() or "Player"
                elif event.key == pygame.K_BACKSPACE:
                    username = username[:-1]
                else:
                    if len(username) < 16 and event.unicode.isprintable():
                        username += event.unicode
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if confirm_btn.is_hovered(mouse_pos):
                    return username.strip() or "Player"
                if back_btn.is_hovered(mouse_pos):
                    return None

        screen.fill((22, 26, 34))
        draw_title(screen, font_big, font_sm, "DRIVER NAME", "Enter your name for leaderboard", y=70)

        box = pygame.Rect(60, 220, 340, 54)
        pygame.draw.rect(screen, (36, 42, 54), box, border_radius=8)
        pygame.draw.rect(screen, (95, 165, 250), box, 2, border_radius=8)

        shown = username if username else "Player"
        txt = font_med.render(shown, True, (255, 255, 255))
        screen.blit(txt, txt.get_rect(center=box.center))

        hint = font_sm.render("Type name & press ENTER", True, (150, 160, 175))
        screen.blit(hint, hint.get_rect(center=(230, 298)))

        confirm_btn.draw(screen, mouse_pos)
        back_btn.draw(screen, mouse_pos)

        pygame.display.flip()
        clock.tick(60)


def run_main_menu(screen, clock, fonts):
    """Главное меню: Play, Leaderboard, Settings, Quit."""
    font_big, font_med, font_sm = fonts
    buttons = {
        "play": Button((100, 195, 260, 52), "Play", font_med, bg=(35, 145, 85), hover=(50, 175, 105)),
        "leaderboard": Button((100, 262, 260, 52), "Leaderboard", font_med),
        "settings": Button((100, 329, 260, 52), "Settings", font_med),
        "quit": Button((100, 396, 260, 52), "Quit", font_med, bg=(145, 45, 50), hover=(180, 60, 65)),
    }

    while True:
        mouse_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for action, btn in buttons.items():
                    if btn.is_hovered(mouse_pos):
                        return action

        screen.fill((20, 24, 32))
        draw_title(screen, font_big, font_sm, "RACER TSIS 3", "Hazards, Power-Ups & Top 10", y=75)
        for btn in buttons.values():
            btn.draw(screen, mouse_pos)

        pygame.display.flip()
        clock.tick(60)


def run_settings_screen(screen, clock, fonts, settings, car_colors, save_callback):
    """Экран настроек: звук, цвет машины, сложность."""
    font_big, font_med, font_sm = fonts
    colors_list = list(car_colors.keys())
    diffs_list = ["easy", "normal", "hard"]

    sound_btn = Button((90, 175, 280, 46), "", font_sm)
    color_btn = Button((90, 240, 280, 46), "", font_sm)
    diff_btn = Button((90, 305, 280, 46), "", font_sm)
    back_btn = Button((120, 415, 220, 48), "Save & Back", font_med, bg=(45, 110, 200), hover=(65, 135, 230))

    while True:
        mouse_pos = pygame.mouse.get_pos()
        sound_btn.text = f"Sound: {'ON' if settings['sound'] else 'OFF'}"
        color_btn.text = f"Car Color: {settings['car_color'].upper()}"
        diff_btn.text = f"Difficulty: {settings['difficulty'].upper()}"

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                save_callback(settings)
                return
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if sound_btn.is_hovered(mouse_pos):
                    settings["sound"] = not settings["sound"]
                    save_callback(settings)
                elif color_btn.is_hovered(mouse_pos):
                    idx = (colors_list.index(settings["car_color"]) + 1) % len(colors_list)
                    settings["car_color"] = colors_list[idx]
                    save_callback(settings)
                elif diff_btn.is_hovered(mouse_pos):
                    idx = (diffs_list.index(settings["difficulty"]) + 1) % len(diffs_list)
                    settings["difficulty"] = diffs_list[idx]
                    save_callback(settings)
                elif back_btn.is_hovered(mouse_pos):
                    save_callback(settings)
                    return

        screen.fill((22, 26, 34))
        draw_title(screen, font_big, font_sm, "SETTINGS", "Changes apply immediately", y=65)

        sound_btn.draw(screen, mouse_pos)
        color_btn.draw(screen, mouse_pos)
        diff_btn.draw(screen, mouse_pos)

        # Превью выбранного цвета машины
        preview_rect = pygame.Rect(210, 362, 40, 22)
        pygame.draw.rect(screen, car_colors[settings["car_color"]], preview_rect, border_radius=4)
        pygame.draw.rect(screen, (255, 255, 255), preview_rect, 1, border_radius=4)

        back_btn.draw(screen, mouse_pos)
        pygame.display.flip()
        clock.tick(60)


def run_leaderboard_screen(screen, clock, fonts, entries):
    """Экран таблицы рекордов (Top 10)."""
    font_big, font_med, font_sm = fonts
    back_btn = Button((120, 560, 220, 46), "Back", font_med)

    while True:
        mouse_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_RETURN):
                return
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if back_btn.is_hovered(mouse_pos):
                    return

        screen.fill((20, 24, 32))
        draw_title(screen, font_big, font_sm, "TOP 10", "Rank | Name | Score | Dist", y=45)

        header = font_sm.render("#   Name            Score      Dist", True, (140, 195, 255))
        screen.blit(header, (42, 115))
        pygame.draw.line(screen, (70, 80, 95), (40, 142), (420, 142), 1)

        if not entries:
            empty = font_sm.render("No runs recorded yet.", True, (170, 175, 185))
            screen.blit(empty, empty.get_rect(center=(230, 260)))
        else:
            for idx, item in enumerate(entries[:10], start=1):
                y = 152 + (idx - 1) * 38
                row_text = (
                    f"{idx:<2}  {str(item.get('name', 'Player')):<14}  "
                    f"{int(item.get('score', 0)):<7}  {float(item.get('distance', 0)):.0f}m"
                )
                row = font_sm.render(row_text, True, (235, 240, 248))
                screen.blit(row, (42, y))

        back_btn.draw(screen, mouse_pos)
        pygame.display.flip()
        clock.tick(60)


def run_game_over_screen(screen, clock, fonts, stats, finished=False):
    """Экран завершения заезда с итогами и кнопками Retry / Main Menu."""
    font_big, font_med, font_sm = fonts
    retry_btn = Button((95, 380, 270, 50), "Retry", font_med, bg=(35, 145, 85), hover=(50, 175, 105))
    menu_btn = Button((95, 445, 270, 50), "Main Menu", font_med)

    headline = "COURSE COMPLETE!" if finished else "GAME OVER"

    while True:
        mouse_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "menu"
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if retry_btn.is_hovered(mouse_pos):
                    return "retry"
                if menu_btn.is_hovered(mouse_pos):
                    return "menu"

        screen.fill((24, 20, 26))
        draw_title(screen, font_big, font_sm, headline, f"Driver: {stats['name']}", y=65)

        lines = [
            f"Final Score: {stats['score']}",
            f"Distance Driven: {stats['distance']:.0f} m",
            f"Coins Collected: {stats['coins']}",
        ]
        for i, line in enumerate(lines):
            lbl = font_med.render(line, True, (240, 242, 248))
            screen.blit(lbl, lbl.get_rect(center=(230, 185 + i * 48)))

        retry_btn.draw(screen, mouse_pos)
        menu_btn.draw(screen, mouse_pos)
        pygame.display.flip()
        clock.tick(60)