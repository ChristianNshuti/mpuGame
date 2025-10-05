import pygame
import serial

# === Pygame Setup ===
pygame.init()
WIDTH, HEIGHT = 600, 400
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tilt Ball Maze (MPU Test)")

clock = pygame.time.Clock()
FPS = 60

# === Load Sounds ===
pygame.mixer.init()
win_sound = pygame.mixer.Sound("win.mp3")
lose_sound = pygame.mixer.Sound("lose.mp3")

# === Ball Setup ===
ball_radius = 15
ball_x, ball_y = 50, 50
ball_speed = 5

# === Maze Walls ===
walls = [
    pygame.Rect(0, 0, WIDTH, 20),
    pygame.Rect(0, 0, 20, HEIGHT),
    pygame.Rect(0, HEIGHT-20, WIDTH, 20),
    pygame.Rect(WIDTH-20, 0, 20, HEIGHT),
    pygame.Rect(100, 100, 20, 300),
    pygame.Rect(200, 50, 20, 300),
    pygame.Rect(300, 50, 20, 250),
    pygame.Rect(400, 150, 20, 250),
    pygame.Rect(500, 50, 20, 300),
    pygame.Rect(120, 50, 80, 20),
    pygame.Rect(220, 200, 80, 20),
    pygame.Rect(380, 150, 80, 20),
    pygame.Rect(420, 250, 80, 20),
]

# === Goal and Danger Zones ===
goal = pygame.Rect(550, 350, 30, 30)
danger_zones = [
    pygame.Rect(100, 100, 40, 40),
    pygame.Rect(250, 150, 50, 50),
    pygame.Rect(360, 200, 40, 40),
    pygame.Rect(450, 300, 50, 50)
]

# === Timer Setup ===
start_ticks = pygame.time.get_ticks()
font = pygame.font.SysFont(None, 36)

# === Serial Setup ===
arduino_port = "COM3"  # Change to your Arduino port
baud_rate = 115200
ser = serial.Serial(arduino_port, baud_rate, timeout=0.1)

# Movement sensitivity
scale = 0.05  # adjust for slower/faster ball movement

# === Game Loop ===
running = True
while running:
    screen.fill((30, 30, 30))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # --- Read MPU Data from Serial ---
    try:
        line = ser.readline().decode('utf-8').strip()
        if line:
            ax, ay, az, gx, gy, gz = map(int, line.split(','))
            dx = int(ax * scale)
            dy = int(ay * scale)
        else:
            dx = dy = 0
    except:
        dx = dy = 0

    # --- Move Ball Separately X and Y ---
    ball_rect = pygame.Rect(ball_x + dx - ball_radius, ball_y - ball_radius, ball_radius*2, ball_radius*2)
    if not any(ball_rect.colliderect(wall) for wall in walls):
        ball_x += dx

    ball_rect = pygame.Rect(ball_x - ball_radius, ball_y + dy - ball_radius, ball_radius*2, ball_radius*2)
    if not any(ball_rect.colliderect(wall) for wall in walls):
        ball_y += dy

    # Keep inside screen
    ball_x = max(ball_radius, min(WIDTH - ball_radius, ball_x))
    ball_y = max(ball_radius, min(HEIGHT - ball_radius, ball_y))

    # --- Draw Maze ---
    for wall in walls:
        pygame.draw.rect(screen, (200, 50, 50), wall)
    for danger in danger_zones:
        pygame.draw.rect(screen, (200, 0, 0), danger)
    pygame.draw.rect(screen, (50, 50, 200), goal)
    pygame.draw.circle(screen, (50, 200, 50), (int(ball_x), int(ball_y)), ball_radius)

    # --- Draw Timer ---
    seconds = (pygame.time.get_ticks() - start_ticks) // 1000
    timer_text = font.render(f"Time: {seconds}s", True, (255, 255, 255))
    screen.blit(timer_text, (10, 10))

    # --- Win / Lose ---
    ball_rect = pygame.Rect(ball_x - ball_radius, ball_y - ball_radius, ball_radius*2, ball_radius*2)
    if ball_rect.colliderect(goal):
        win_sound.play()
        text = font.render("You Win!", True, (255, 255, 0))
        screen.blit(text, (WIDTH//2 - 60, HEIGHT//2 - 24))
        pygame.display.flip()
        pygame.time.delay(3000)
        running = False
    if any(ball_rect.colliderect(danger) for danger in danger_zones):
        lose_sound.play()
        text = font.render("You Lose!", True, (255, 0, 0))
        screen.blit(text, (WIDTH//2 - 60, HEIGHT//2 - 24))
        pygame.display.flip()
        pygame.time.delay(3000)
        running = False

    pygame.display.flip()
    clock.tick(FPS)

ser.close()
pygame.quit()
