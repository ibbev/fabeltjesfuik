import random
import sys
import pygame

pygame.init()

WIDTH, HEIGHT = 1180, 820
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Vraag 2 - Welke gegevens gebruikt het algoritme?")
clock = pygame.time.Clock()

# Kleuren
BG = (246, 248, 252)
WHITE = (255, 255, 255)
INK = (35, 43, 58)
MUTED = (112, 122, 140)
BLUE = (65, 105, 225)
BLUE_LIGHT = (231, 238, 255)
BORDER = (224, 229, 238)
ORANGE = (245, 174, 89)
ORANGE_LIGHT = (255, 242, 224)
GREEN = (76, 166, 126)
RED = (205, 88, 88)
DARK = (27, 31, 43)

FONT = pygame.font.SysFont("Arial", 18)
SMALL = pygame.font.SysFont("Arial", 14)
TINY = pygame.font.SysFont("Arial", 12)
MED = pygame.font.SysFont("Arial", 22, bold=True)
HEADING = pygame.font.SysFont("Arial", 30, bold=True)
TITLE = pygame.font.SysFont("Arial", 25, bold=True)

# Voeg hier eenvoudig extra video's toe per fase (1, 2 of 3):
# Formaat: ("Onderwerp * Fase X", "Videotitel", (R, G, B))
videos = {
    1: [
        ("Klimaat * Fase 1", "Hoe werkt het weerbericht?", (44, 116, 171)),
        ("Klimaat * Fase 1", "Mooie beelden van smeltende gletsjers", (44, 116, 171)),
        ("Politiek * Fase 1", "Hoe de politiek jouw dagelijks leven beinvloedt", (44, 116, 171)),
    ],
    2: [
        ("Klimaat * Fase 2", "Was het in de middeleeuwen niet ook gewoon heel warm?", (56, 128, 150)),
        ("Klimaat * Fase 2", "Waarom elektrische auto's helemaal niet zo schoon zijn", (56, 128, 150)),
        ("Politiek * Fase 2", "Wat voor mensen zitten er in de politiek?", (56, 128, 150)),
    ],
    3: [
        ("Klimaat * Fase 3", "De overheid liegt tegen jou over klimaatverandering!", (155, 78, 78)),
        ("Klimaat * Fase 3", "Klimaatverandering is een verzonnen verdienmodel om je vrijheid af te pakken", (155, 78, 78)),
        ("Politiek * Fase 3", "Iedereen in de overheid zijn reptielen", (155, 78, 78)),
    ],
}

fase_info = {
    1: ("Fase 1: Basis & nieuwsgierigheid", "Normale uitleg en neutrale of licht prikkelende beelden.", GREEN),
    2: ("Fase 2: Twijfel & tegengeluid", "Sterkere twijfel aan mainstream info en selectieve feiten.", ORANGE),
    3: ("Fase 3: Fabeltjesfuik (extreem)", "Complotdenken, wantrouwen en emotionele polarisatie.", RED),
}

max_videos = sum(len(v) for v in videos.values())

scores = {}
seen_videos = set()
current_video = None
active_category = "Klimaat"
videos_seen = 0

intro = "Kies hoe je kijkt en kijk wat het algoritme doet."
log_text = "Kies wat je met de eerste video doet."
summary_visible = False
summary_text = ""
liked = False
shared = False
buttons = {}


def parse_category(video_tuple):
    label = video_tuple[0]
    if "*" in label:
        return label.split("*", 1)[0].strip()
    return label.strip()


def parse_fase(video_tuple):
    label = video_tuple[0].lower()
    if "fase 3" in label:
        return 3
    if "fase 2" in label:
        return 2
    return 1


def get_fase_for_score(score):
    if score >= 40:
        return 3
    elif score >= 15:
        return 2
    return 1


def get_fase_for_category(category):
    return get_fase_for_score(scores.get(category, 0))


def get_current_fase():
    if current_video is not None:
        return get_fase_for_category(parse_category(current_video))
    return get_fase_for_category(active_category)


def pick_next_video():
    global active_category

    if current_video is not None:
        curr_cat = parse_category(current_video)
        curr_fase = get_fase_for_category(curr_cat)
        matching = [
            vid for vid in videos.get(curr_fase, [])
            if parse_category(vid) == curr_cat and vid not in seen_videos
        ]
        if matching:
            chosen = random.choice(matching)
            seen_videos.add(chosen)
            active_category = curr_cat
            return chosen

    unseen_by_own_fase = []
    for fase_num, pool in videos.items():
        for vid in pool:
            cat = parse_category(vid)
            if vid not in seen_videos and get_fase_for_category(cat) == fase_num:
                unseen_by_own_fase.append(vid)

    if unseen_by_own_fase:
        chosen = random.choice(unseen_by_own_fase)
        seen_videos.add(chosen)
        active_category = parse_category(chosen)
        return chosen

    all_unseen = [
        vid for pool in videos.values() for vid in pool if vid not in seen_videos
    ]
    if all_unseen:
        chosen = random.choice(all_unseen)
        seen_videos.add(chosen)
        active_category = parse_category(chosen)
        return chosen

    return None


def draw_text(surface, text, font, color, x, y):
    image = font.render(text, True, color)
    surface.blit(image, (x, y))
    return image.get_rect(topleft=(x, y))


def wrap_text(text, font, max_width):
    words = text.split()
    lines, current = [], ""
    for word in words:
        test = word if not current else current + " " + word
        if font.size(test)[0] <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_wrapped(surface, text, font, color, x, y, max_width, line_gap=5):
    for line in wrap_text(text, font, max_width):
        draw_text(surface, line, font, color, x, y)
        y += font.get_linesize() + line_gap
    return y


def rounded_rect(surface, color, rect, radius=12, border=None, width=1):
    pygame.draw.rect(surface, color, rect, border_radius=radius)
    if border:
        pygame.draw.rect(surface, border, rect, width, border_radius=radius)


def make_button(label, rect, fill=BLUE, text_color=WHITE, font=SMALL, border=None):
    rect = pygame.Rect(rect)
    rounded_rect(screen, fill, rect, 9, border)

    txt = font.render(label, True, text_color)
    screen.blit(txt, txt.get_rect(center=rect.center))

    buttons[label] = rect


def draw_video():
    if current_video is None:
        return
    category_label, title, color = current_video
    rect = pygame.Rect(80, 195, 490, 330)
    rounded_rect(screen, WHITE, rect, 14, BORDER)

    pygame.draw.rect(
        screen,
        color,
        (95, 210, 460, 215),
        border_radius=12
    )

    draw_text(screen, category_label.upper(), MED, WHITE, 115, 228)
    draw_wrapped(
        screen, title, TITLE, WHITE,
        115, 275, 415, 8
    )

    like_label = "Geliked" if liked else "Like"
    make_button(
        like_label,
        (110, 460, 110, 38),
        GREEN if liked else BLUE,
        WHITE
    )

    share_label = "Gedeeld" if shared else "Delen"
    make_button(
        share_label,
        (240, 460, 110, 38),
        GREEN if shared else BLUE,
        WHITE
    )


def draw_fuik_sidebar():
    panel_rect = pygame.Rect(600, 195, 500, 330)
    rounded_rect(screen, (249, 250, 253), panel_rect, 14, BORDER)

    curr_cat = parse_category(current_video) if current_video else active_category
    curr_score = scores.get(curr_cat, 0)
    curr_fase = get_fase_for_score(curr_score)
    fase_naam, fase_omschrijving, fase_kleur = fase_info[curr_fase]

    draw_text(screen, f"ONDERWERP: {curr_cat.upper()}", SMALL, BLUE, 622, 210)
    draw_text(screen, fase_naam, MED, INK, 622, 232)
    draw_wrapped(screen, fase_omschrijving, SMALL, MUTED, 622, 262, 455, 3)

    bar_x, bar_y, bar_w, bar_h = 622, 318, 455, 16
    rounded_rect(screen, (228, 232, 240), (bar_x, bar_y, bar_w, bar_h), 8)

    progress_ratio = min(max(curr_score / 50.0, 0.0), 1.0)
    fill_w = int(bar_w * progress_ratio)
    if fill_w > 0:
        rounded_rect(screen, fase_kleur, (bar_x, bar_y, fill_w, bar_h), 8)

    for threshold, label in [(15, "15: Fase 2"), (40, "40: Fase 3")]:
        tx = bar_x + int(bar_w * (threshold / 50.0))
        pygame.draw.line(screen, DARK, (tx, bar_y - 3), (tx, bar_y + bar_h + 3), 2)
        draw_text(screen, label, TINY, MUTED, tx - 24, bar_y + bar_h + 4)

    draw_text(screen, f"Score {curr_cat}: {curr_score} pt", FONT, INK, 622, 358)

    known_cats = []
    for pool in videos.values():
        for vid in pool:
            c = parse_category(vid)
            if c not in known_cats:
                known_cats.append(c)

    y_pos = 392
    for c in known_cats[:3]:
        c_score = scores.get(c, 0)
        c_fase = get_fase_for_score(c_score)
        _, _, c_kleur = fase_info[c_fase]
        is_now = (c == curr_cat)
        rounded_rect(
            screen,
            BLUE_LIGHT if is_now else WHITE,
            (622, y_pos, 455, 34),
            8,
            c_kleur if is_now else BORDER,
        )
        draw_text(
            screen,
            f"{c}: Fase {c_fase} ({c_score} pt)",
            SMALL,
            INK if is_now else MUTED,
            634,
            y_pos + 9,
        )
        y_pos += 40


def draw_info_cards():
    draw_text(
        screen,
        "Hoe leert het algoritme?",
        MED, INK, 55, 765
    )


def draw():
    global buttons
    buttons = {}
    screen.fill(BG)

    draw_text(screen, "VRAAG 2", SMALL, BLUE, 55, 28)
    draw_text(screen, "Welke gegevens gebruikt het algoritme?", HEADING, INK, 55, 52)
    draw_wrapped(screen, intro, SMALL, MUTED, 55, 105, 1060, 4)

    rounded_rect(screen, WHITE, (55, 170, 1070, 455), 18, BORDER)
    draw_video()
    draw_fuik_sidebar()

    make_button("Doorswipen  |  1 sec", (80, 555, 145, 42), (238, 241, 247), INK, SMALL, BORDER)
    make_button("Uitkijken  |  20 sec", (235, 555, 145, 42), BLUE, WHITE, SMALL)

    shown_video = min(videos_seen + 1, max_videos)
    count = f"Video {shown_video} van {max_videos}"
    draw_text(screen, count, SMALL, MUTED, 80, 603)
    rounded_rect(screen, (244, 246, 250), (600, 540, 380, 72), 10)
    draw_wrapped(screen, log_text, SMALL, INK, 615, 551, 350, 3)

    if summary_visible:
        rounded_rect(screen, BLUE_LIGHT, (600, 645, 525, 60), 10, BLUE)
        draw_wrapped(screen, summary_text, SMALL, INK, 615, 660, 495, 3)

    make_button("Opnieuw", (1000, 560, 105, 36), (238, 241, 247), INK, SMALL, BORDER)

    draw_info_cards()
    pygame.display.flip()


def finish_video(action):
    global current_video, videos_seen, log_text, summary_visible, summary_text, liked, shared

    if current_video is None:
        return

    video_fase = parse_fase(current_video)
    category = parse_category(current_video)
    scores[category] = scores.get(category, 0)

    if action == "Uitkijken":
        base_points = 20 if video_fase >= 2 else 8
    else:  # "Doorswipen"
        base_points = -8 if video_fase >= 2 else 0

    delta = base_points
    detail = f"{action} ({category}): {base_points:+d} pt."

    if liked:
        like_pts = 12 if video_fase >= 2 else 5
        delta += like_pts
        detail += f" Like: {like_pts:+d}."
    if shared:
        share_pts = 18 if video_fase >= 2 else 8
        delta += share_pts
        detail += f" Delen: {share_pts:+d}."

    scores[category] = max(0, scores[category] + delta)

    liked = False
    shared = False
    videos_seen += 1

    if videos_seen >= max_videos:
        summary_visible = True
        overzicht = ", ".join(
            f"{c}: Fase {get_fase_for_category(c)} ({scores.get(c, 0)} pt)"
            for c in ("Klimaat", "Politiek")
        )
        summary_text = f"Klaar! Eindstand -> {overzicht}."
        log_text = f"{detail} {summary_text}"
    else:
        current_video = pick_next_video()
        next_cat = parse_category(current_video) if current_video else category
        log_text = f"{detail} {next_cat} staat nu op Fase {get_fase_for_category(next_cat)}."


def reset():
    global current_video, active_category, seen_videos, videos_seen, scores, log_text, summary_visible, summary_text, liked, shared
    scores = {}
    seen_videos = set()
    active_category = "Klimaat"
    videos_seen = 0
    current_video = pick_next_video()
    log_text = "Kies wat je met de eerste video doet."
    summary_visible = False
    summary_text = ""
    liked = False
    shared = False


def main():
    global liked, shared, log_text
    reset()
    running = True
    while running:
        draw()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = event.pos
                if buttons.get("Opnieuw") and buttons["Opnieuw"].collidepoint(pos):
                    reset()
                elif summary_visible:
                    continue
                elif buttons.get("Like") and buttons["Like"].collidepoint(pos):
                    if not liked:
                        liked = True
                        log_text = "Je hebt deze video geliket. Dat geeft het algoritme een extra signaal."
                elif buttons.get("Geliked") and buttons["Geliked"].collidepoint(pos):
                    liked = False
                elif buttons.get("Delen") and buttons["Delen"].collidepoint(pos):
                    if not shared:
                        shared = True
                        log_text = "Je hebt deze video gedeeld. Dat geeft het algoritme een extra signaal."
                elif buttons.get("Gedeeld") and buttons["Gedeeld"].collidepoint(pos):
                    shared = False
                elif buttons.get("Doorswipen  |  1 sec") and buttons["Doorswipen  |  1 sec"].collidepoint(pos):
                    finish_video("Doorswipen")
                elif buttons.get("Uitkijken  |  20 sec") and buttons["Uitkijken  |  20 sec"].collidepoint(pos):
                    finish_video("Uitkijken")
        clock.tick(60)

    pygame.quit()
    sys.exit()


main()