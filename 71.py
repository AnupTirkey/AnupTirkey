print("hello world")


import pygame
import random

pygame.init()

# Window settings
WIDTH = 500
HEIGHT = 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("2D Car Racing Game")

clock = pygame.time.Clock()
FPS = 60

# Colors
GREEN = (30, 140, 55)
GRAY = (55, 55, 55)
WHITE = (255, 255, 255)
YELLOW = (255, 220, 0)
BLUE = (0, 120, 255)
RED = (230, 45, 45)
BLACK = (0, 0, 0)

# Fonts
font = pygame.font.SysFont("Arial", 30, bold=True)
big_font = pygame.font.SysFont("Arial", 48, bold=True)

# Road settings
ROAD_LEFT = 80
ROAD_RIGHT = 420
LANES = [110, 210, 310]
CAR_WIDTH = 60
CAR_HEIGHT = 100

# Player car
player = pygame.Rect(220, 560, CAR_WIDTH, CAR_HEIGHT)
player_speed = 7

# Enemies
enemies = []
enemy_speed = 5
spawn_timer = 0

score = 0
game_over = False
road_offset = 0


def draw_car(rect, color):
    # Main body
    pygame.draw.rect(screen, color, rect, border_radius=10)

    # Windows
    pygame.draw.rect(
        screen, (160, 220, 255),
        (rect.x + 10, rect.y + 15, 40, 22),
        border_radius=4
    )

    pygame.draw.rect(
        screen, (30, 45, 75),
        (rect.x + 10, rect.y + 65, 40, 20),
        border_radius=4
    )

    # Wheels
    pygame.draw.rect(
        screen, BLACK,
        (rect.x - 7, rect.y + 20, 8, 22)
    )
    pygame.draw.rect(
        screen, BLACK,
        (rect.right - 1, rect.y + 20, 8, 22)
    )
    pygame.draw.rect(
        screen, BLACK,
        (rect.x - 7, rect.y + 65, 8, 22)
    )
    pygame.draw.rect(
        screen, BLACK,
        (rect.right - 1, rect.y + 65, 8, 22)
    )


def draw_road():
    screen.fill(GREEN)

    pygame.draw.rect(
        screen, GRAY,
        (ROAD_LEFT, 0, ROAD_RIGHT - ROAD_LEFT, HEIGHT)
    )

    # Road edges
    pygame.draw.line(
        screen, WHITE,
        (ROAD_LEFT, 0), (ROAD_LEFT, HEIGHT), 6
    )
    pygame.draw.line(
        screen, WHITE,
        (ROAD_RIGHT, 0), (ROAD_RIGHT, HEIGHT), 6
    )

    # Moving lane markings
    for y in range(-100, HEIGHT, 100):
        for x in [193, 306]:
            pygame.draw.rect(
                screen, WHITE,
                (x, y + road_offset, 6, 50)
            )


def reset_game():
    global score, enemy_speed, spawn_timer
    global game_over, road_offset

    score = 0
    enemy_speed = 5
    spawn_timer = 0
    road_offset = 0
    game_over = False

    player.x = 220
    player.y = 560
    enemies.clear()


running = True

while running:
    clock.tick(FPS)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and game_over:
                reset_game()

    if not game_over:

        # Player controls
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player.x -= player_speed

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player.x += player_speed

        if keys[pygame.K_UP] or keys[pygame.K_w]:
            player.y -= player_speed

        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            player.y += player_speed

        # Keep player on the road
        player.x = max(
            ROAD_LEFT + 10,
            min(player.x, ROAD_RIGHT - CAR_WIDTH - 10)
        )

        player.y = max(
            0,
            min(player.y, HEIGHT - CAR_HEIGHT)
        )

        # Road animation
        road_offset = (road_offset + enemy_speed) % 100

        # Spawn enemy cars
        spawn_timer += 1

        if spawn_timer >= max(20, 55 - score // 5):
            spawn_timer = 0

            lane = random.choice(LANES)
            enemy = pygame.Rect(
                lane, -CAR_HEIGHT, CAR_WIDTH, CAR_HEIGHT
            )

            # Avoid spawning on top of another enemy
            if not any(enemy.colliderect(e) for e in enemies):
                enemies.append(enemy)

        # Move enemies
        for enemy in enemies[:]:
            enemy.y += enemy_speed

            if enemy.top > HEIGHT:
                enemies.remove(enemy)
                score += 1

            elif player.colliderect(enemy):
                game_over = True

        # Increase difficulty
        enemy_speed = 5 + score // 10

    # Draw everything
    draw_road()

    draw_car(player, BLUE)

    for enemy in enemies:
        draw_car(enemy, RED)

    score_text = font.render(
        f"Score: {score}", True, WHITE
    )
    screen.blit(score_text, (15, 15))

    speed_text = font.render(
        f"Speed: {enemy_speed}", True, YELLOW
    )
    screen.blit(speed_text, (15, 50))

    if game_over:
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))

        title = big_font.render("GAME OVER", True, RED)
        final_score = font.render(
            f"Final Score: {score}", True, WHITE
        )
        restart = font.render(
            "Press R to Restart", True, YELLOW
        )

        screen.blit(
            title, title.get_rect(center=(250, 280))
        )
        screen.blit(
            final_score,
            final_score.get_rect(center=(250, 345))
        )
        screen.blit(
            restart,
            restart.get_rect(center=(250, 400))
        )

    pygame.display.flip()

pygame.quit()
