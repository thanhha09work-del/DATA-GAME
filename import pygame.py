import pygame
import sys

# ================= INIT =================
pygame.init()
pygame.font.init()

WIDTH, HEIGHT = 900, 500
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Data Cadet – Cleaning Duty")

clock = pygame.time.Clock()

# ================= FONT (FIX LỖI) =================
font = pygame.font.Font(None, 24)
big_font = pygame.font.Font(None, 40)

# ================= LOAD SPRITE =================
player_img = pygame.image.load("girl.png").convert_alpha()
player_img = pygame.transform.scale(player_img, (48, 64))

# ================= PLAYER =================
player_x, player_y = 430.0, 250.0
player_w, player_h = 48, 64
speed = 220  # pixels per second

# ================= OBJECTS =================
grass_list = [
    pygame.Rect(200, 380, 28, 28),
    pygame.Rect(400, 350, 28, 28),
    pygame.Rect(650, 390, 28, 28)
]

leaf_list = [
    pygame.Rect(250, 140, 24, 24),
    pygame.Rect(500, 120, 24, 24),
    pygame.Rect(720, 160, 24, 24)
]

INTERACT_RANGE = 40

# ================= GAME LOOP =================
running = True
while running:
    dt = clock.tick(60) / 1000  # delta time (seconds)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # -------- MOVEMENT (MƯỢT) --------
    keys = pygame.key.get_pressed()
    dx = dy = 0

    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        dx -= speed * dt
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        dx += speed * dt
    if keys[pygame.K_UP] or keys[pygame.K_w]:
        dy -= speed * dt
    if keys[pygame.K_DOWN] or keys[pygame.K_s]:
        dy += speed * dt

    player_x += dx
    player_y += dy

    player_x = max(0, min(WIDTH - player_w, player_x))
    player_y = max(0, min(HEIGHT - player_h, player_y))

    player_rect = pygame.Rect(int(player_x), int(player_y), player_w, player_h)

    # -------- WORK ACTION --------
    if keys[pygame.K_SPACE]:
        for g in grass_list[:]:
            if player_rect.centerx - INTERACT_RANGE < g.centerx < player_rect.centerx + INTERACT_RANGE \
               and player_rect.centery - INTERACT_RANGE < g.centery < player_rect.centery + INTERACT_RANGE:
                grass_list.remove(g)

        for l in leaf_list[:]:
            if player_rect.centerx - INTERACT_RANGE < l.centerx < player_rect.centerx + INTERACT_RANGE \
               and player_rect.centery - INTERACT_RANGE < l.centery < player_rect.centery + INTERACT_RANGE:
                leaf_list.remove(l)

    # -------- DRAW --------
    screen.fill((210, 235, 215))

    for g in grass_list:
        pygame.draw.circle(screen, (80, 170, 80), g.center, 14)

    for l in leaf_list:
        pygame.draw.ellipse(screen, (170, 120, 70), l)

    screen.blit(player_img, player_rect.topleft)

    # -------- UI --------
    ui = font.render(
        f"Cỏ: {len(grass_list)} | Lá: {len(leaf_list)} | SPACE để làm việc",
        True, (0, 0, 0)
    )
    screen.blit(ui, (20, 20))

    if not grass_list and not leaf_list:
        done = big_font.render("HOÀN THÀNH NHIỆM VỤ", True, (0, 0, 0))
        screen.blit(done, (WIDTH//2 - 200, HEIGHT//2 + 150))

    pygame.display.flip()

pygame.quit()
sys.exit()