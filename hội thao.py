import pygame
import sys

# ================= TỐI ƯU ÂM THANH (CHỐNG Ù, TRỄ) =================
# Tần số 44100Hz và Buffer 512 giúp âm thanh trong trẻo, không bị rè ù
pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
pygame.font.init()

# ================= INIT =================
WIDTH, HEIGHT = 1200, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("HỘI THAO QUÂN SỰ – DATA ANALYST GAME")
clock = pygame.time.Clock()

# ================= FONT =================
font = pygame.font.SysFont("arial", 20)
font_small = pygame.font.SysFont("arial", 18)
font_bold = pygame.font.SysFont("arial", 20, bold=True)
font_title = pygame.font.SysFont("arial", 32, bold=True)
font_pixel = pygame.font.SysFont("consolas", 22, bold=True)

# ================= SOUND (CHỈNH SPEED & VOLUME) =================
# Để chỉnh "speed" âm thanh thực thụ trong Pygame cần thư viện rất nặng, 
# cách tốt nhất là tối ưu tần số quét để âm thanh nghe mượt và "nhanh" hơn.
click_sound = pygame.mixer.Sound("C:/game/click chọn.wav_1.wav")
correct_sound = pygame.mixer.Sound("C:/game/chọn đúng.wav_1.wav")
wrong_sound = pygame.mixer.Sound("C:/game/wrong.wav.mp3")

# Chỉnh độ lớn (0.0 đến 1.0)
click_sound.set_volume(0.6)
correct_sound.set_volume(0.8)
wrong_sound.set_volume(1.0)

# ================= BACKGROUND =================
try:
    bg = pygame.image.load("C:/game/+ban.png.jpg").convert()
    bg = pygame.transform.scale(bg, (WIDTH, HEIGHT))
except:
    bg = pygame.Surface((WIDTH, HEIGHT))
    bg.fill((45, 55, 45))

# ================= DATA =================
rooms = [
    {"name": "PHÒNG 1", "gun": 62, "fold": 55, "combo": 78},
    {"name": "PHÒNG 2", "gun": 58, "fold": 52, "combo": 70},
    {"name": "PHÒNG 3", "gun": 65, "fold": 60, "combo": 80},
    {"name": "PHÒNG 4", "gun": 55, "fold": 50, "combo": 68},
    {"name": "PHÒNG 5", "gun": 60, "fold": 57, "combo": 75},
    {"name": "PHÒNG 6", "gun": 59, "fold": 54, "combo": 74},
    {"name": "PHÒNG 7", "gun": 57, "fold": 53, "combo": 69},
    {"name": "PHÒNG 8", "gun": 63, "fold": 58, "combo": 82},
    {"name": "PHÒNG 9", "gun": 56, "fold": 51, "combo": 71},
]

for r in rooms:
    r["score"] = r["gun"]*0.3 + r["fold"]*0.2 + r["combo"]*0.5

TOP3 = {r["name"] for r in sorted(rooms, key=lambda x: x["score"])[:3]}

# ================= PAPER BOX =================
paper_boxes = []
coords = [(130,150),(390,150),(650,150),(910,150), (260,330),(520,330),(780,330), (390,520),(650,520)]
for i,(x,y) in enumerate(coords):
    paper_boxes.append({"rect":pygame.Rect(x,y,220,120),"room":rooms[i]})

# ================= BUTTON =================
choose_btn = pygame.Rect(WIDTH//2-200,HEIGHT-90,400,55)
criteria_btn = pygame.Rect(WIDTH-200,40,160,40)
exit_btn = pygame.Rect(WIDTH//2-140,HEIGHT//2+65,280,50) # Căn lại nút Exit

# ================= STATE =================
scene = "VIEW"
popup_room = None
show_criteria = False
selected = set()

# ================= UTILS =================
def overlay(a=160):
    s = pygame.Surface((WIDTH,HEIGHT), pygame.SRCALPHA)
    s.fill((0,0,0,a))
    screen.blit(s,(0,0))

# ================= DRAW FUNCTIONS (BỐ CỤC MỚI) =================
def draw_room_data(r):
    overlay(180)
    box = pygame.Rect(WIDTH//2-250, HEIGHT//2-150, 500, 300)
    pygame.draw.rect(screen, (255,255,255), box, border_radius=15)
    pygame.draw.rect(screen, (0,0,0), box, 3, border_radius=15)

    title = font_title.render(r["name"], True, (0,0,0))
    screen.blit(title, (box.centerx - title.get_width()//2, box.y + 25))

    rows = [("Tháo lắp súng (s)", r["gun"]), ("Gấp nội vụ (s)", r["fold"]), ("3 môn kết hợp (s)", r["combo"])]
    y_offset = box.y + 100
    for k, v in rows:
        screen.blit(font.render(k, True, (0,0,0)), (box.x+80, y_offset))
        screen.blit(font_bold.render(str(v), True, (0,0,0)), (box.x+380, y_offset))
        y_offset += 45

    msg = font_small.render("Nhấn ESC để đóng", True, (150, 150, 150))
    screen.blit(msg, (box.centerx - msg.get_width()//2, box.bottom - 35))

def draw_select():
    overlay(200)
    # Khung chọn phòng căn giữa đẹp mắt
    box = pygame.Rect(WIDTH//2-350, 120, 700, 560)
    pygame.draw.rect(screen, (255,255,255), box, border_radius=20)
    pygame.draw.rect(screen, (0,0,0), box, 3, border_radius=20)

    title = font_title.render("DANH SÁCH ĐỀ CỬ", True, (0,0,0))
    screen.blit(title, (box.centerx - title.get_width()//2, box.y + 25))

    headers = ["CHỌN", "PHÒNG", "SÚNG", "NỘI VỤ", "3 MÔN"]
    hx = [box.x+60, box.x+170, box.x+360, box.x+470, box.x+580]
    for i, h in enumerate(headers):
        screen.blit(font_bold.render(h, True, (100,100,100)), (hx[i], box.y+85))

    confirm_btn = None
    for i, r in enumerate(rooms):
        y = box.y + 130 + i*40
        # Vẽ Checkbox căn chỉnh chuẩn
        cb = pygame.Rect(box.x + 70, y+4, 22, 22)
        pygame.draw.rect(screen, (230,230,230), cb, border_radius=4)
        pygame.draw.rect(screen, (0,0,0), cb, 2, border_radius=4)

        if r["name"] in selected:
            pygame.draw.line(screen, (0,150,0), (cb.x+4, cb.y+11), (cb.x+10, cb.y+18), 3)
            pygame.draw.line(screen, (0,150,0), (cb.x+10, cb.y+18), (cb.x+18, cb.y+4), 3)

        screen.blit(font.render(r["name"], True, (0,0,0)), (box.x+170, y))
        screen.blit(font.render(str(r["gun"]), True, (0,0,0)), (box.x+375, y))
        screen.blit(font.render(str(r["fold"]), True, (0,0,0)), (box.x+490, y))
        screen.blit(font.render(str(r["combo"]), True, (0,0,0)), (box.x+600, y))

    if len(selected) == 3:
        confirm_btn = pygame.Rect(box.centerx-100, box.bottom-65, 200, 45)
        pygame.draw.rect(screen, (60, 130, 60), confirm_btn, border_radius=10)
        txt = font_bold.render("XÁC NHẬN", True, (255,255,255))
        screen.blit(txt, txt.get_rect(center=confirm_btn.center))
    
    return confirm_btn

def draw_win():
    overlay(210)
    # Khung Mission Complete căn giữa tuyệt đối
    box = pygame.Rect(WIDTH//2-300, HEIGHT//2-180, 600, 320)
    pygame.draw.rect(screen, (255,255,255), box, border_radius=20)
    pygame.draw.rect(screen, (0, 120, 0), box, 5, border_radius=20)

    t1 = font_title.render("MISSION COMPLETE", True, (0, 100, 0))
    screen.blit(t1, (box.centerx - t1.get_width()//2, box.y + 50))
    
    t2 = font_pixel.render("> HOÀN THÀNH XUẤT SẮC <", True, (60,60,60))
    screen.blit(t2, (box.centerx - t2.get_width()//2, box.y + 110))

    pygame.draw.rect(screen, (30,30,30), exit_btn, border_radius=12)
    txt = font_pixel.render("EXIT GAME", True, (255,255,255))
    screen.blit(txt, txt.get_rect(center=exit_btn.center))

# ================= LOOP =================
running=True
while running:
    clock.tick(60)
    screen.blit(bg,(0,0))
    mx, my = pygame.mouse.get_pos()

    for e in pygame.event.get():
        if e.type==pygame.QUIT: running=False

        if scene=="VIEW":
            if e.type==pygame.MOUSEBUTTONDOWN:
                for p in paper_boxes:
                    if p["rect"].collidepoint(mx,my):
                        click_sound.play(); popup_room=p["room"]
                if choose_btn.collidepoint(mx,my):
                    click_sound.play(); scene="SELECT"
                if criteria_btn.collidepoint(mx,my):
                    click_sound.play(); show_criteria=not show_criteria
            if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE:
                popup_room=None

        elif scene=="SELECT":
            if e.type==pygame.MOUSEBUTTONDOWN:
                # Xử lý click chọn phòng (hitbox checkbox)
                for i, r in enumerate(rooms):
                    y_pos = 120 + 130 + i*40
                    hitbox = pygame.Rect(WIDTH//2-350+60, y_pos, 200, 30)
                    if hitbox.collidepoint(mx,my):
                        click_sound.play()
                        if r["name"] in selected: selected.remove(r["name"])
                        elif len(selected)<3: selected.add(r["name"])
                
                # Nút xác nhận
                if len(selected) == 3:
                    c_btn = pygame.Rect(WIDTH//2-100, 120+560-65, 200, 45)
                    if c_btn.collidepoint(mx,my):
                        if selected == TOP3:
                            correct_sound.play(); scene="WIN"
                        else: scene="LOSE"
            if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE:
                scene="VIEW"

        elif scene=="LOSE":
            if e.type==pygame.KEYDOWN and e.key==pygame.K_r:
                selected.clear(); scene="SELECT"

        elif scene=="WIN":
            if e.type==pygame.MOUSEBUTTONDOWN and exit_btn.collidepoint(mx,my):
                running=False

    # ================= RENDER =================
    if scene=="VIEW":
        pygame.draw.rect(screen,(80,110,180),criteria_btn, border_radius=8)
        screen.blit(font_bold.render("TIÊU CHÍ",True,(255,255,255)), (criteria_btn.x+42,criteria_btn.y+8))
        pygame.draw.rect(screen,(50,100,200),choose_btn, border_radius=12)
        txt = font_title.render("CHỌN PHÒNG ĐẠI DIỆN",True,(255,255,255))
        screen.blit(txt, txt.get_rect(center=choose_btn.center))
        if popup_room: draw_room_data(popup_room)
        if show_criteria:
            box = pygame.Rect(WIDTH-420, 100, 380, 280)
            pygame.draw.rect(screen, (255,255,255), box, border_radius=10)
            pygame.draw.rect(screen, (0,0,0), box, 2, border_radius=10)
            lines = ["TRỌNG SỐ:", "• Súng: 30% | Nội vụ: 20%", "• 3 môn phối hợp: 50%", "", "GỢI Ý:", "Ưu tiên phòng có 3 môn thấp nhất."]
            for i, l in enumerate(lines):
                screen.blit(font.render(l, True, (0,0,0)), (box.x+25, box.y+30+i*30))

    elif scene=="SELECT":
        draw_select()
    elif scene=="LOSE":
        overlay()
        # Giữ nguyên draw_lose cũ của bạn
        wrong_sound.play()
        box=pygame.Rect(350,260,500,280); pygame.draw.rect(screen,(255,245,245),box); pygame.draw.rect(screen,(120,0,0),box,3)
        screen.blit(font_title.render("CHỌN CHƯA PHÙ HỢP",True,(120,0,0)), (box.x+100,box.y+30))
        lines=["Dữ liệu chưa tối ưu.","Hãy bám sát trọng số 3 môn.","","Nhấn R để chọn lại"]
        for i, l in enumerate(lines): screen.blit(font_bold.render(l,True,(0,0,0)), (box.x+80, box.y+100+i*35))
    elif scene=="WIN":
        draw_win()

    pygame.display.flip()

pygame.quit()
sys.exit()