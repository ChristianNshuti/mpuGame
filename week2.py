import pygame
import serial

# === Pygame Setup ===
pygame.init()
WIDTH, HEIGHT = 600, 400
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tilt Ball Maze (MPU Test)")

clock = pygame.time.Clock()
FPS = 60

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

# === Serial Setup (MPU) ===
arduino_port = "COM3"   # Change to your port
baud_rate = 115200
ser = serial.Serial(arduino_port, baud_rate, timeout=0.1)

# --- Optional: scale factor for movement ---
scale = 0.05  # smaller = slower ball

# === Game Loop ===
running = True
while running:
    screen.fill((30, 30, 30))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # --- Read Serial Data ---
    try:
        line = ser.readline().decode('utf-8').strip()
        if line:
            ax, ay, az, gx, gy, gz = map(int, line.split(','))
            # Map MPU tilt to ball movement
            dx = int(ax * scale)
            dy = int(ay * scale)
    except:
        dx = dy = 0  # default if no data

    # --- Move Ball Separately X and Y ---
    ball_rect = pygame.Rect(ball_x + dx - ball_radius, ball_y - ball_radius, ball_radius*2, ball_radius*2)
    if not any(ball_rect.colliderect(wall) for wall in walls):
        ball_x += dx

    ball_rect = pygame.Rect(ball_x - ball_radius, ball_y + dy - ball_radius, ball_radius*2, ball_radius*2)
    if not any(ball_rect.colliderect(wall) for wall in walls):
        ball_y += dy

    # --- Keep Ball Inside Screen ---
    ball_x = max(ball_radius, min(WIDTH - ball_radius, ball_x))
    ball_y = max(ball_radius, min(HEIGHT - ball_radius, ball_y))

    # --- Draw Walls ---
    for wall in walls:
        pygame.draw.rect(screen, (200, 50, 50), wall)

    # --- Draw Danger Zones ---
    for danger in danger_zones:
        pygame.draw.rect(screen, (200, 0, 0), danger)

    # --- Draw Goal ---
    pygame.draw.rect(screen, (50, 50, 200), goal)

    # --- Draw Ball ---
    pygame.draw.circle(screen, (50, 200, 50), (int(ball_x), int(ball_y)), ball_radius)

    # --- Win Condition ---
    ball_rect = pygame.Rect(ball_x - ball_radius, ball_y - ball_radius, ball_radius*2, ball_radius*2)
    if ball_rect.colliderect(goal):
        print("You Win!")
        running = False

    # --- Fail Condition ---
    if any(ball_rect.colliderect(danger) for danger in danger_zones):
        print("You Lose!")
        running = False

    pygame.display.flip()
    clock.tick(FPS)

ser.close()
pygame.quit()
