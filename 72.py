
import pygame
import math
import random
from array import array

# --------------------------------
# INITIALIZE PYGAME AND AUDIO
# --------------------------------
pygame.mixer.pre_init(22050, -16, 1, 512)
pygame.init()

WIDTH, HEIGHT = 1000, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Basketball Game With Music")

clock = pygame.time.Clock()

font = pygame.font.SysFont("arial", 24, bold=True)
small_font = pygame.font.SysFont("arial", 18)
big_font = pygame.font.SysFont("arial", 48, bold=True)

WHITE = (255, 255, 255)
BLACK = (20, 20, 25)
ORANGE = (235, 125, 35)
BLUE = (25, 55, 110)
RED = (195, 40, 50)
GREEN = (50, 180, 85)
YELLOW = (255, 220, 60)

# --------------------------------
# GENERATE SOUND EFFECTS
# No external audio files needed!
# --------------------------------
SAMPLE_RATE = 22050
audio_available = pygame.mixer.get_init() is not None


def create_tone(frequency, duration, volume=0.3,
                sound_type="sine"):

    if not audio_available:
        return None

    samples = array("h")
    count = int(SAMPLE_RATE * duration)

    for i in range(count):
        t = i / SAMPLE_RATE
        phase = 2 * math.pi * frequency * t

        if sound_type == "square":
            wave = 1 if math.sin(phase) >= 0 else -1
        else:
            wave = math.sin(phase)

        # Fade out to prevent clicking
        envelope = max(0, 1 - t / duration)

        value = int(
            32767 * volume * wave * envelope
        )

        samples.append(value)

    return pygame.mixer.Sound(buffer=samples.tobytes())


def create_background_music():
    """Generate a repeating electronic basketball beat."""

    if not audio_available:
        return None

    duration = 4.0
    count = int(SAMPLE_RATE * duration)
    samples = array("h")

    # Original melody
    notes = [
        220, 262, 330, 392,
        330, 294, 262, 196
    ]

    for i in range(count):
        t = i / SAMPLE_RATE

        # Melody changes every half second
        note_index = int(t * 2) % len(notes)
        frequency = notes[note_index]
        note_progress = (t * 2) % 1

        melody = (
            math.sin(2 * math.pi * frequency * t)
            * 0.12
            * (1 - note_progress)
        )

        # Bass drum every half-second
        beat_time = t % 0.5
        kick = 0

        if beat_time < 0.15:
            kick = (
                math.sin(
                    2 * math.pi *
                    (65 - 25 * beat_time) * beat_time
                )
                * 0.25
                * (1 - beat_time / 0.15)
            )

        # Bass line
        bass_frequency = (
            110 if int(t) % 2 == 0 else 98
        )

        bass = (
            math.sin(
                2 * math.pi * bass_frequency * t
            ) * 0.10
        )

        # Hi-hat percussion
        hat_time = t % 0.25
        hat = 0

        if hat_time < 0.035:
            noise = random.uniform(-1, 1)
            hat = noise * 0.06 * (
                1 - hat_time / 0.035
            )

        combined = melody + kick + bass + hat
        combined = max(-1, min(1, combined))

        samples.append(int(32767 * combined))

    return pygame.mixer.Sound(
        buffer=samples.tobytes()
    )


# Automatically create sounds
bounce_sound = create_tone(
    110, 0.12, 0.35
)

shoot_sound = create_tone(
    350, 0.25, 0.30
)

score_sound = create_tone(
    750, 0.45, 0.35
)

background_music = create_background_music()

music_enabled = True
music_channel = None

if background_music is not None:
    music_channel = pygame.mixer.Channel(0)
    music_channel.set_volume(0.35)
    music_channel.play(background_music, loops=-1)


def play_sound(sound):
    if sound is not None:
        sound.play()


# --------------------------------
# GAME VARIABLES
# --------------------------------
court = pygame.Rect(55, 80, 890, 520)
hoop = pygame.Vector2(500, 125)

player = pygame.Vector2(500, 510)
defender = pygame.Vector2(610, 370)
ball = player.copy()

score = 0
time_left = 60
court_mode = 0

shooting = False
charging = False
charge = 0

shot_time = 0
shot_duration = 0.7
shot_start = pygame.Vector2()
shot_target = pygame.Vector2()
shot_success = False
shot_distance = 0

bounce_timer = 0
game_over = False

message = "Move with WASD. Hold SPACE to shoot!"
message_time = 4


# --------------------------------
# DRAW TEXT
# --------------------------------
def draw_text(text, x, y, color=WHITE,
              use_font=font):

    image = use_font.render(text, True, color)
    screen.blit(image, (x, y))


# --------------------------------
# DRAW THE COURT
# --------------------------------
def draw_court():

    if court_mode == 0:
        # Outdoor court
        screen.fill((55, 105, 75))

        # Fence
        for x in range(0, WIDTH, 45):
            pygame.draw.line(
                screen, (125, 145, 125),
                (x, 0), (x, HEIGHT), 1
            )

        pygame.draw.rect(
            screen, (75, 80, 80), court
        )

        line_color = WHITE

    else:
        # Indoor court
        screen.fill((30, 50, 90))

        pygame.draw.rect(
            screen, (195, 145, 95), court
        )

        for y in range(court.top, court.bottom, 30):
            pygame.draw.line(
                screen, (170, 125, 75),
                (court.left, y),
                (court.right, y), 2
            )

        line_color = (255, 240, 205)

    pygame.draw.rect(
        screen, line_color, court, 4
    )

    # Midcourt line
    pygame.draw.line(
        screen, line_color,
        (55, 340), (945, 340), 3
    )

    # Center circle
    pygame.draw.circle(
        screen, line_color,
        (500, 340), 70, 3
    )

    # Free-throw area
    pygame.draw.rect(
        screen, line_color,
        (400, 80, 200, 210), 3
    )

    # Three-point arc
    pygame.draw.arc(
        screen, line_color,
        (230, 30, 540, 540),
        math.pi + 0.2,
        2 * math.pi - 0.2, 3
    )

    # Backboard
    pygame.draw.rect(
        screen, WHITE,
        (440, 95, 120, 12)
    )

    # Hoop
    pygame.draw.ellipse(
        screen, ORANGE,
        (472, 115, 56, 20), 5
    )

    # Net
    for i in range(6):
        pygame.draw.line(
            screen, WHITE,
            (476 + i * 9, 130),
            (487 + i * 5, 158), 2
        )


# --------------------------------
# DRAW BASKETBALL PLAYER
# --------------------------------
def draw_player(pos, color, number):

    x, y = int(pos.x), int(pos.y)

    # Shadow
    pygame.draw.ellipse(
        screen, (45, 45, 45),
        (x - 18, y + 20, 36, 10)
    )

    # Legs
    pygame.draw.line(
        screen, BLACK,
        (x - 9, y + 2),
        (x - 13, y + 25), 7
    )

    pygame.draw.line(
        screen, BLACK,
        (x + 9, y + 2),
        (x + 13, y + 25), 7
    )

    skin = (185, 120, 80)

    # Arms
    pygame.draw.line(
        screen, skin,
        (x - 14, y - 25),
        (x - 23, y - 8), 7
    )

    pygame.draw.line(
        screen, skin,
        (x + 14, y - 25),
        (x + 23, y - 8), 7
    )

    # Jersey
    pygame.draw.rect(
        screen, color,
        (x - 16, y - 35, 32, 42),
        border_radius=6
    )

    # Head
    pygame.draw.circle(
        screen, skin,
        (x, y - 46), 12
    )

    # Hair
    pygame.draw.arc(
        screen, BLACK,
        (x - 13, y - 60, 26, 27),
        0, math.pi, 5
    )

    number_image = small_font.render(
        str(number), True, WHITE
    )

    screen.blit(
        number_image,
        number_image.get_rect(
            center=(x, y - 20)
        )
    )


# --------------------------------
# DRAW BASKETBALL
# --------------------------------
def draw_ball(position, radius=12):

    x, y = int(position.x), int(position.y)

    pygame.draw.circle(
        screen, ORANGE, (x, y), radius
    )

    pygame.draw.circle(
        screen, BLACK, (x, y), radius, 2
    )

    pygame.draw.line(
        screen, BLACK,
        (x - radius, y),
        (x + radius, y), 2
    )

    pygame.draw.arc(
        screen, BLACK,
        (x - radius // 2, y - radius,
         radius, radius * 2),
        math.pi / 2,
        math.pi * 1.5, 2
    )


# --------------------------------
# RESTART GAME
# --------------------------------
def reset_game():
    global player, defender, ball
    global score, time_left, shooting
    global charging, charge, game_over
    global message, message_time, bounce_timer

    player = pygame.Vector2(500, 510)
    defender = pygame.Vector2(610, 370)
    ball = player.copy()

    score = 0
    time_left = 60
    shooting = False
    charging = False
    charge = 0
    bounce_timer = 0
    game_over = False

    message = "NEW GAME STARTED!"
    message_time = 2


# --------------------------------
# MAIN GAME LOOP
# --------------------------------
running = True

while running:

    dt = min(clock.tick(60) / 1000, 0.04)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            if event.key == pygame.K_TAB:
                court_mode = 1 - court_mode

            if event.key == pygame.K_r:
                reset_game()

            # MUSIC ON/OFF
            if event.key == pygame.K_m:
                music_enabled = not music_enabled

                if music_channel is not None:
                    if music_enabled:
                        music_channel.unpause()
                    else:
                        music_channel.pause()

            # VOLUME UP
            if event.key in (
                pygame.K_EQUALS, pygame.K_KP_PLUS
            ):
                if music_channel is not None:
                    volume = music_channel.get_volume()
                    music_channel.set_volume(
                        min(1, volume + 0.1)
                    )

            # VOLUME DOWN
            if event.key in (
                pygame.K_MINUS, pygame.K_KP_MINUS
            ):
                if music_channel is not None:
                    volume = music_channel.get_volume()
                    music_channel.set_volume(
                        max(0, volume - 0.1)
                    )

            # START CHARGING SHOT
            if event.key == pygame.K_SPACE:
                if not shooting and not game_over:
                    charging = True
                    charge = 0

        if event.type == pygame.KEYUP:

            # RELEASE TO SHOOT
            if event.key == pygame.K_SPACE:

                if charging and not game_over:

                    charging = False
                    shooting = True
                    shot_time = 0

                    play_sound(shoot_sound)

                    shot_start = (
                        player + pygame.Vector2(23, -23)
                    )
                    shot_target = hoop.copy()

                    shot_distance = (
                        player.distance_to(hoop)
                    )

                    error = abs(charge - 0.65)

                    error += max(
                        0, shot_distance - 330
                    ) / 950

                    # Defender pressure
                    if defender.distance_to(player) < 65:
                        error += 0.20

                    shot_success = error < 0.17

                    if not shot_success:
                        shot_target.x += random.choice(
                            [-110, -80, 80, 110]
                        )

                    shot_duration = max(
                        0.5, shot_distance / 700
                    )

    # --------------------------------
    # UPDATE PLAYER
    # --------------------------------
    if not game_over:

        time_left -= dt

        if time_left <= 0:
            time_left = 0
            game_over = True
            charging = False

        keys = pygame.key.get_pressed()

        dx = (
            int(keys[pygame.K_d] or keys[pygame.K_RIGHT])
            - int(keys[pygame.K_a] or keys[pygame.K_LEFT])
        )

        dy = (
            int(keys[pygame.K_s] or keys[pygame.K_DOWN])
            - int(keys[pygame.K_w] or keys[pygame.K_UP])
        )

        movement = pygame.Vector2(dx, dy)

        if movement.length_squared() > 0:

            movement = movement.normalize()
            player += movement * 235 * dt

            # Bouncing basketball sound
            if not shooting:
                bounce_timer += dt

                if bounce_timer >= 0.45:
                    play_sound(bounce_sound)
                    bounce_timer = 0

        else:
            bounce_timer = 0

        # Keep player inside court
        player.x = max(
            court.left + 25,
            min(court.right - 25, player.x)
        )

        player.y = max(
            court.top + 160,
            min(court.bottom - 25, player.y)
        )

        # Computer defender
        direction = player - defender

        if direction.length() > 5 and not shooting:
            defender += (
                direction.normalize() * 105 * dt
            )

        defender.x = max(
            court.left + 20,
            min(court.right - 20, defender.x)
        )

        defender.y = max(
            court.top + 145,
            min(court.bottom - 20, defender.y)
        )

        if charging:
            charge = min(
                1.0, charge + dt * 0.65
            )

    # --------------------------------
    # BASKETBALL SHOT
    # --------------------------------
    if shooting:

        shot_time += dt / shot_duration

        t = min(1.0, shot_time)

        ball = shot_start.lerp(
            shot_target, t
        )

        # Ball flight arc
        ball.y -= 115 * 4 * t * (1 - t)

        if t >= 1:

            shooting = False

            if shot_success:

                play_sound(score_sound)

                if shot_distance > 385:
                    score += 3
                    message = "THREE POINTS!"
                else:
                    score += 2
                    message = "TWO POINTS!"

            else:
                message = "MISSED SHOT!"

            message_time = 2

    else:
        ball = player + pygame.Vector2(23, -19)

    message_time = max(
        0, message_time - dt
    )

    # --------------------------------
    # DRAW GAME
    # --------------------------------
    draw_court()

    draw_player(defender, RED, 12)
    draw_player(player, BLUE, 8)
    draw_ball(ball)

    # Scoreboard
    pygame.draw.rect(
        screen, BLACK,
        (0, 0, WIDTH, 70)
    )

    draw_text(
        f"SCORE: {score}", 20, 20
    )

    draw_text(
        f"TIME: {math.ceil(time_left)}",
        210, 20, YELLOW
    )

    court_name = (
        "OUTDOOR" if court_mode == 0
        else "INDOOR"
    )

    draw_text(
        court_name, 450, 20
    )

    music_status = (
        "ON" if music_enabled and audio_available
        else "OFF"
    )

    draw_text(
        f"MUSIC: {music_status}",
        700, 20, GREEN, small_font
    )

    # Shot power indicator
    if charging:

        bar = pygame.Rect(
            365, HEIGHT - 43,
            270, 20
        )

        pygame.draw.rect(
            screen, BLACK, bar
        )

        # Target shooting zone
        pygame.draw.rect(
            screen, GREEN,
            (bar.x + 151, bar.y, 49, bar.height)
        )

        pygame.draw.rect(
            screen, YELLOW,
            (
                bar.x, bar.y,
                int(bar.width * charge),
                bar.height
            )
        )

        pygame.draw.rect(
            screen, WHITE, bar, 2
        )

        draw_text(
            "RELEASE NEAR 65%",
            405, HEIGHT - 70,
            WHITE, small_font
        )

    elif message_time > 0:

        draw_text(
            message, 270,
            HEIGHT - 28,
            WHITE, small_font
        )

    # --------------------------------
    # GAME OVER
    # --------------------------------
    if game_over and not shooting:

        overlay = pygame.Surface(
            (WIDTH, HEIGHT),
            pygame.SRCALPHA
        )

        overlay.fill((0, 0, 0, 160))
        screen.blit(overlay, (0, 0))

        final_text = big_font.render(
            f"FINAL SCORE: {score}",
            True, WHITE
        )

        screen.blit(
            final_text,
            final_text.get_rect(
                center=(500, 275)
            )
        )

        draw_text(
            "Press R to Restart",
            385, 350, YELLOW
        )

    pygame.display.flip()

# Clean exit
if audio_available:
    pygame.mixer.stop()

pygame.quit()
