import pygame
import sys

# ================= INIT =================
pygame.init()
pygame.font.init()

WIDTH, HEIGHT = 1200, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("HOI THAO QUAN SU - EDA GAME")

clock = pygame.time.Clock()

# ===== SAFE FONT (KHONG BAO GIO LOI) =====
font = pygame.font.Font(None, 24)
big_font = pygame.font.Font(None, 40)

# ================= LOAD BACKGROUND (BÀN) =================
BAN_IMG_PATH = "C:\game\+ban.png.jpg"


# ================= LOAD IMAGE =================
ban_img = pygame.image.load(BAN_IMG_PATH).convert()
ban_img = pygame.transform.scale(ban_img, (WIDTH, HEIGHT))

# ================= DATA (CO DINH) =================
rooms = [
    {"name": "PHONG 1", "gun": 62, "fold": 55, "combo": 78},
    {"name": "PHONG 2", "gun": 58, "fold": 52, "combo": 70},
    {"name": "PHONG 3", "gun": 65, "fold": 60, "combo": 80},
    {"name": "PHONG 4", "gun": 55, "fold": 50, "combo": 68},
    {"name": "PHONG 5", "gun": 60, "fold": 57, "combo": 75},
    {"name": "PHONG 6", "gun": 59, "fold": 54, "combo": 74},
    {"name": "PHONG 7", "gun": 57, "fold": 53, "combo": 69},
    {"name": "PHONG 8", "gun": 63, "fold": 58, "combo": 82},
    {"name": "PHONG 9", "gun": 56, "fold": 51, "combo": 71},
]

for r in rooms:
    r["total"] = r["gun"] + r["fold"] + r["combo"]

TOP3_ANSWER = {"PHONG 4", "PHONG 7", "PHONG 9"}

# ================= HITBOX GIAY =================
paper_boxes = [
    pygame.Rect(140, 140, 220, 120),
    pygame.Rect(390, 140, 220, 120),
    pygame.Rect(640, 140, 220, 120),
    pygame.Rect(890, 140, 220, 120),
    pygame.Rect(260, 300, 220, 120),
    pygame.Rect(520, 300, 220, 120),
    pygame.Rect(780, 300, 220, 120),
    pygame.Rect(400, 470, 220, 120),
    pygame.Rect(660, 470, 220, 120),
]

# ================= STATE =================
scene = "VIEW"   # VIEW | SELECT | WIN | LOSE
popup_room = None
selected_rooms = set()

# ================= BUTTON =================
next_button = pygame.Rect(WIDTH//2 - 150, HEIGHT - 80, 300, 45)

# ================= CHECKBOX SELECT =================
select_boxes = []
sx, sy = 430, 220
for i in range(9):
    select_boxes.append({
        "rect": pygame.Rect(sx, sy + i*40, 24, 24),
        "name": rooms[i]["name"]
    })

# ================= DRAW TABLE =================
def draw_table(room):
    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.set_alpha(160)
    overlay.fill((0, 0, 0))
    screen.blit(overlay, (0, 0))

    box = pygame.Rect(350, 170, 500, 340)
    pygame.draw.rect(screen, (255, 255, 245), box)
    pygame.draw.rect(screen, (0, 0, 0), box, 3)

    title = big_font.render(room["name"] + " - DATA", True, (0, 0, 0))
    screen.blit(title, (box.x + 120, box.y + 20))

    rows = [
        ("THAO LAP SUNG", room["gun"]),
        ("GAP NOI VU", room["fold"]),
        ("3 MON KET HOP", room["combo"]),
        ("TONG", room["total"])
    ]

    y = box.y + 90
    for k, v in rows:
        color = (255,230,200) if k == "TONG" else (245,245,245)
        pygame.draw.rect(screen, color, (box.x+40, y, 420, 36))
        pygame.draw.rect(screen, (0,0,0), (box.x+40, y, 420, 36), 1)
        screen.blit(font.render(k, True, (0,0,0)), (box.x+60, y+8))
        screen.blit(font.render(str(v), True, (0,0,0)), (box.x+350, y+8))
        y += 40

# ================= DRAW SELECT POPUP =================
def draw_select_popup():
    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.set_alpha(180)
    overlay.fill((0, 0, 0))
    screen.blit(overlay, (0, 0))

    box = pygame.Rect(350, 140, 500, 420)
    pygame.draw.rect(screen, (255, 255, 250), box)
    pygame.draw.rect(screen, (0, 0, 0), box, 3)

    screen.blit(big_font.render("CHON 3 PHONG", True, (0,0,0)),
                (box.x + 160, box.y + 20))

    for b in select_boxes:
        pygame.draw.rect(screen, (0,0,0), b["rect"], 2)
        if b["name"] in selected_rooms:
            pygame.draw.line(screen, (0,140,0),
                             b["rect"].topleft, b["rect"].bottomright, 3)
            pygame.draw.line(screen, (0,140,0),
                             b["rect"].topright, b["rect"].bottomleft, 3)

        screen.blit(font.render(b["name"], True, (0,0,0)),
                    (b["rect"].x + 40, b["rect"].y))

    if len(selected_rooms) == 3:
        pygame.draw.rect(screen, (80,160,80), (box.x+150, box.y+360, 200, 40))
        screen.blit(font.render("XAC NHAN", True, (255,255,255)),
                    (box.x+215, box.y+370))

# ================= GAME LOOP =================
running = True
while running:
    clock.tick(60)
    screen.blit(ban_img, (0, 0))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # ===== VIEW DATA =====
        if scene == "VIEW":
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos

                for i, box in enumerate(paper_boxes):
                    if box.collidepoint(mx, my):
                        popup_room = rooms[i]

                if next_button.collidepoint(mx, my):
                    popup_room = None
                    scene = "SELECT"

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                popup_room = None

        # ===== SELECT ROOM =====
        elif scene == "SELECT":
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos

                for b in select_boxes:
                    if b["rect"].collidepoint(mx, my):
                        name = b["name"]
                        if name in selected_rooms:
                            selected_rooms.remove(name)
                        elif len(selected_rooms) < 3:
                            selected_rooms.add(name)

                if len(selected_rooms) == 3:
                    if pygame.Rect(500, 500, 200, 40).collidepoint(mx, my):
                        scene = "WIN" if selected_rooms == TOP3_ANSWER else "LOSE"

        elif scene == "LOSE":
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                selected_rooms.clear()
                scene = "SELECT"

    # ================= DRAW =================
    if scene == "VIEW":
        screen.blit(big_font.render("BAM GIAY DE XEM DATA", True, (0,0,0)),
                    (WIDTH//2 - 180, 30))

        pygame.draw.rect(screen, (50,120,200), next_button)
        screen.blit(font.render("TIEP TUC -> CHON PHONG", True, (255,255,255)),
                    (next_button.x + 40, next_button.y + 12))

        if popup_room:
            draw_table(popup_room)

    elif scene == "SELECT":
        draw_select_popup()

    elif scene == "WIN":
        screen.fill((30,70,30))
        screen.blit(big_font.render("CHON DUNG - CHIEN THANG", True, (255,215,0)),
                    (WIDTH//2 - 260, HEIGHT//2))

    elif scene == "LOSE":
        screen.fill((80,30,30))
        screen.blit(big_font.render("SAI - HAY CHON LAI", True, (255,80,80)),
                    (WIDTH//2 - 220, HEIGHT//2))
        screen.blit(font.render("NHAN SPACE DE THU LAI", True, (255,255,255)),
                    (WIDTH//2 - 150, HEIGHT//2 + 40))

    pygame.display.flip()

pygame.quit()
sys.exit()
