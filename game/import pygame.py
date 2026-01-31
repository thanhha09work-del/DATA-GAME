import pygame
import sys
import random

# ================= INIT =================
pygame.init()
pygame.font.init()

WIDTH, HEIGHT = 900, 500
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Quan Khu 7 – Nhiem Vu Quet La")

clock = pygame.time.Clock()

# ================= FONT (KHONG LOI) =================
font = pygame.font.Font(None, 24)
big_font = pygame.font.Font(None, 40)

# ================= LINK ẢNH (SỬA Ở ĐÂY) =================
PLAYER_IMG_PATH = "C:\game\girl.png.png"
BG_IMG_PATH     = "C:\game\yard.png.png"
LEAF_IMG_PATH   = "C:\game\leaves.png.png"

# ================= LOAD IMAGE =================
bg_img = pygame.image.load(BG_IMG_PATH).convert()
bg_img = pygame.transform.scale(bg_img, (WIDTH, HEIGHT))

player_img = pygame.image.load(PLAYER_IMG_PATH).convert_alpha()
player_img = pygame.transform.scale(player_img, (100, 100))

leaf_img = pygame.image.load(LEAF_IMG_PATH).convert_alpha()
leaf_img = pygame.transform.scale(leaf_img, (50, 40))

# ================= PLAYER =================
player_x, player_y = 430.0, 300.0
player_w, player_h = 48, 64
speed = 220  # px / second

# ================= LEAVES =================
leaf_piles = []
for _ in range(10):   # số đống lá vừa phải
    x = random.randint(80, WIDTH - 80)
    y = random.randint(280, HEIGHT - 80)
    leaf_piles.append(pygame.Rect(x, y, 40, 30))

INTERACT_RANGE = 55

# ================= GAME LOOP =================
running = True
while running:
    dt = clock.tick(60) / 1000  # delta time

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # -------- MOVE --------
    keys = pygame.key.get_pressed()
    dx = dy = 0

    if keys[pygame.K_a] or keys[pygame.K_LEFT]:
        dx -= speed * dt
    if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
        dx += speed * dt
    if keys[pygame.K_w] or keys[pygame.K_UP]:
        dy -= speed * dt
    if keys[pygame.K_s] or keys[pygame.K_DOWN]:
        dy += speed * dt

    player_x += dx
    player_y += dy

    player_x = max(0, min(WIDTH - player_w, player_x))
    player_y = max(0, min(HEIGHT - player_h, player_y))

    player_rect = pygame.Rect(int(player_x), int(player_y), player_w, player_h)

    # -------- CLEAN ACTION --------
    if keys[pygame.K_SPACE]:
        for leaf in leaf_piles[:]:
            if abs(player_rect.centerx - leaf.centerx) < INTERACT_RANGE and \
               abs(player_rect.centery - leaf.centery) < INTERACT_RANGE:
                leaf_piles.remove(leaf)

    # -------- DRAW --------
    screen.blit(bg_img, (0, 0))

    for leaf in leaf_piles:
        screen.blit(leaf_img, leaf.topleft)

    screen.blit(player_img, player_rect.topleft)

    # -------- UI --------
    ui = font.render(
        f"La con lai: {len(leaf_piles)} | Di chuyen: WASD | Quet: SPACE",
        True, (0, 0, 0)
    )
    screen.blit(ui, (20, 20))

    if not leaf_piles:
        done = big_font.render("HOAN THANH NHIEM VU QUET SAN!", True, (0, 0, 0))
        done_rect = done.get_rect(center=(WIDTH//2, HEIGHT//2))
        screen.blit(done, done_rect)

     # ================= SCENE NEXT =================
    elif screen == "NEXT":
        screen.fill((220, 225, 230))
        title = big_font.render("MÀN 2: LỚP TRƯỞNG PHÂN TÍCH DỮ LIỆU", True, (0, 0, 0))
        sub = font.render("Chuẩn bị EDA – bảng điểm danh – báo cáo các phòng", True, (50, 50, 50))
        screen.blit(title, title.get_rect(center=(WIDTH//2, HEIGHT//2 - 20)))
        screen.blit(sub, sub.get_rect(center=(WIDTH//2, HEIGHT//2 + 20)))

    pygame.display.flip()

pygame.quit()
sys.exit()
 

