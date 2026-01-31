import pygame
import sys
import json
import os
from pathlib import Path
# ================= KHỞI TẠO TỐI ƯU =================
pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()

# CẬP NHẬT KÍCH THƯỚC 1200x800
WIDTH, HEIGHT = 1200, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("TACTICAL ANALYSIS SYSTEM v2.0 - PRO")
clock = pygame.time.Clock()

RESULT_FILE = Path(__file__).resolve().parent / "visual_result.py"

# ================= PATHS (portable) =================
BASE_PATH = str(Path(__file__).resolve().parent)

# ================= BẢNG MÀU STYLE HIỆN ĐẠI =================
WHITE = (255, 255, 255)
BG_LIGHT = (245, 248, 245)
DARK_TEXT = (40, 40, 40)
GREEN_PRIMARY = (34, 94, 34)    
GREEN_HOVER = (46, 125, 50)     
CHART_BG = (225, 230, 225)      
RED_ALARM = (200, 30, 30)
CYAN = (0, 255, 255)

COL_GUN = (110, 140, 50)        
COL_FOLD = (50, 90, 50)         
COL_COMBO = (110, 200, 120)     

# ================= FONT =================
font_m = pygame.font.SysFont("Segoe UI", 22, bold=True) 
font_l = pygame.font.SysFont("Segoe UI", 48, bold=True) 
font_num = pygame.font.SysFont("Segoe UI", 18, bold=True) 
font_guide_big = pygame.font.SysFont("Segoe UI", 28, bold=True) 
font_pixel = pygame.font.SysFont("Segoe UI", 24, bold=True) 

# ================= TÀI NGUYÊN =================
try:
    yard_bg = pygame.transform.scale(pygame.image.load(f"{BASE_PATH}/game/yard.png.png"), (WIDTH, HEIGHT)).convert()
    teacher_img = pygame.transform.scale(pygame.image.load(f"{BASE_PATH}/game/bttg.png.png"), (250, 300)).convert_alpha()
    leader_img = pygame.transform.scale(pygame.image.load(f"{BASE_PATH}/game/lớp trưởng.png.png"), (250, 300)).convert_alpha()
    
    click_sound = pygame.mixer.Sound(f"{BASE_PATH}/click.wav")
    correct_sound = pygame.mixer.Sound(f"{BASE_PATH}/chọn đúng.wav.wav")
    wrong_sound = pygame.mixer.Sound(f"{BASE_PATH}/game/wrong.wav.mp3")
    voice_talk = pygame.mixer.Sound(f"{BASE_PATH}/thoại chạy.wav")
except:
    yard_bg = pygame.Surface((WIDTH, HEIGHT)); yard_bg.fill((30,30,30))
    teacher_img = pygame.Surface((300, 420)); leader_img = pygame.Surface((300, 420))
    click_sound = correct_sound = wrong_sound = voice_talk = None

TYPE_CHANNEL = pygame.mixer.Channel(1)

# ================= DỮ LIỆU & TRẠNG THÁI =================
rooms = [
    {"name": "PHÒNG 1", "gun": 62, "fold": 55, "combo": 78}, {"name": "PHÒNG 2", "gun": 58, "fold": 52, "combo": 70},
    {"name": "PHÒNG 3", "gun": 65, "fold": 60, "combo": 80}, {"name": "PHÒNG 4", "gun": 55, "fold": 50, "combo": 68},
    {"name": "PHÒNG 5", "gun": 60, "fold": 57, "combo": 75}, {"name": "PHÒNG 6", "gun": 59, "fold": 54, "combo": 74},
    {"name": "PHÒNG 7", "gun": 57, "fold": 53, "combo": 69}, {"name": "PHÒNG 8", "gun": 63, "fold": 58, "combo": 82},
    {"name": "PHÒNG 9", "gun": 56, "fold": 51, "combo": 71}
]
ANSWER = {"PHÒNG 4", "PHÒNG 9", "PHÒNG 7"}

story = [
    ("Chỉ huy", "Ưu tiên đơn vị có xạ thủ chậm nhất vẫn đạt tốc độ tốt."),
    ("Chỉ huy", "Duy trì kỷ luật nội vụ đồng đều nhất."),
    ("Chỉ huy", "Sở hữu cá nhân có kỷ lục 3 môn phối hợp đột phá nhất."),
    ("Lớp trưởng", "Rõ! Bắt đầu truy xuất dữ liệu!")
]

# Nội dung hướng dẫn đã cập nhật chỉ thị Thầy Giang
GUIDE_CONTENT = [
    "CHỈ THỊ CHIẾN THUẬT TỪ CHỈ HUY:",
    "1. Đơn vị có xạ thủ chậm nhất đạt tốc độ tốt.",
    "2. Duy trì kỷ luật nội vụ đồng đều nhất.",
    "3. Cá nhân có kỷ lục 3 môn phối hợp đột phá.",
    "------------------------------------------------------------------",
    "Mẹo: Hãy quan sát kỹ các cột thông số trên Dashboard!",
    "NHẤN CHUỘT BẤT KỲ ĐỂ ĐÓNG BẢNG CHỈ THỊ."
]

scene = "STORY"
selected = set()
show_dash_guide = False
wrong_count = 0
current_dialogue_idx = 0
char_index = 0.0
last_char = 0
type_counter = 0

# TỌA ĐỘ NÚT BẤM
btn_hoithao = pygame.Rect(WIDTH//2 - 175, HEIGHT//2 - 45, 350, 90)
btn_confirm = pygame.Rect(WIDTH - 230, HEIGHT - 110, 200, 80)
btn_guide_trigger = pygame.Rect(60, 40, 230, 75)
ok_btn_rect = pygame.Rect(WIDTH//2 - 110, HEIGHT//2 + 75, 220, 60) 
room_btns = [{"rect": pygame.Rect(WIDTH - 190, 60 + i*70, 150, 50), "name": f"PHÒNG {i+1}"} for i in range(9)]

# ================= HÀM HỖ TRỢ VẼ =================
def overlay_rect(alpha, color=(0,0,0)):
    s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    s.fill((*color, alpha))
    screen.blit(s, (0,0))

def draw_nice_popup(title, lines, color=GREEN_PRIMARY):
    overlay_rect(200)
    p_box = pygame.Rect(WIDTH//2-450, HEIGHT//2-250, 900, 500)
    pygame.draw.rect(screen, (0, 0, 0), (p_box.x + 10, p_box.y + 10, p_box.width, p_box.height)) # Shadow
    pygame.draw.rect(screen, WHITE, p_box)
    pygame.draw.rect(screen, color, p_box, 5)
    
    t_surf = font_guide_big.render(title, True, color)
    screen.blit(t_surf, (WIDTH//2 - t_surf.get_width()//2, p_box.y + 40))
    for i, l in enumerate(lines):
        text_color = color if i == 0 else DARK_TEXT
        ln = font_m.render(l, True, text_color)
        screen.blit(ln, (WIDTH//2 - ln.get_width()//2, p_box.y + 120 + i*50))

def draw_dashboard():
    screen.fill(BG_LIGHT)
    main_frame = pygame.Rect(45, 30, 950, 620)
    pygame.draw.rect(screen, GREEN_PRIMARY, main_frame, width=5, border_radius=55)
    
    pygame.draw.rect(screen, GREEN_HOVER, btn_guide_trigger, border_radius=35)
    gt_txt = font_guide_big.render("Hướng dẫn", True, WHITE)
    screen.blit(gt_txt, (btn_guide_trigger.centerx - gt_txt.get_width()//2, btn_guide_trigger.centery - 20))

    chart_area = pygame.Rect(80, 125, 870, 500)
    pygame.draw.rect(screen, CHART_BG, chart_area, border_radius=40)

    for i, r in enumerate(rooms):
        gx = chart_area.x + 40 + i * 92 
        for idx, (k, col) in enumerate([("gun", COL_GUN), ("fold", COL_FOLD), ("combo", COL_COMBO)]):
            h = r[k] * 4.4
            bx, by = gx + idx*23, 580 - h
            pygame.draw.rect(screen, col, (bx, by, 21, h))
            val_s = font_num.render(str(r[k]), True, DARK_TEXT)
            screen.blit(val_s, (bx, 585))
        
    leg_rect = pygame.Rect(40, 680, 300, 100)
    pygame.draw.rect(screen, WHITE, leg_rect, border_radius=20)
    pygame.draw.rect(screen, GREEN_PRIMARY, leg_rect, 2, border_radius=20)
    items = [("Tháo lắp súng", COL_GUN), ("Nội vụ", COL_FOLD), ("3 môn phối hợp", COL_COMBO)]
    for i, (txt, col) in enumerate(items):
        pygame.draw.rect(screen, col, (leg_rect.x+20, leg_rect.y+15 + i*28, 18, 18))
        screen.blit(font_num.render(txt, True, DARK_TEXT), (leg_rect.x+50, leg_rect.y+12 + i*28))

    for b in room_btns:
        sel = b["name"] in selected
        if sel:
            pygame.draw.rect(screen, GREEN_PRIMARY, b["rect"], border_radius=25)
            c = WHITE
        else:
            pygame.draw.rect(screen, WHITE, b["rect"], border_radius=25)
            pygame.draw.rect(screen, GREEN_PRIMARY, b["rect"], 2, border_radius=25)
            c = GREEN_PRIMARY
        ts = font_m.render(b["name"], True, c)
        screen.blit(ts, (b["rect"].centerx - ts.get_width()//2, b["rect"].centery - 15))

    pygame.draw.rect(screen, (0, 60, 0), btn_confirm, border_radius=40)
    cf_t = font_m.render("CHỌN", True, WHITE)
    screen.blit(cf_t, (btn_confirm.centerx-cf_t.get_width()//2, btn_confirm.centery-18))
def write_result(result):
    try:
        # scene mở đầu.py sẽ poll file này để biết WIN/LOSE
        # Format (python file): RESULT = "WIN" | "LOSE" | None
        with open(RESULT_FILE, "w", encoding="utf-8") as f:
            if result in ("WIN", "LOSE"):
                f.write(f'RESULT = "{result}"')
            else:
                f.write("RESULT = None")
    except Exception as e:
        print("Lỗi ghi result:", e)
# ================= VÒNG LẶP CHÍNH =================
running = True
result_written = False
while running:
    mx, my = pygame.mouse.get_pos()
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            # tránh treo ở scene chính nếu user đóng cửa sổ visual
            if not result_written:
                write_result("LOSE")
                result_written = True
            running = False
        
        if e.type == pygame.KEYDOWN:
            if scene == "STORY" and e.key == pygame.K_RETURN:
                TYPE_CHANNEL.stop()   # ← THÊM DÒNG NÀY
                if char_index < len(story[current_dialogue_idx][1]):
                    char_index = len(story[current_dialogue_idx][1])
                else:
                    current_dialogue_idx += 1
                    char_index, last_char, type_counter = 0, 0, 0
                    if current_dialogue_idx >= len(story):
                        scene = "MENU"
                        TYPE_CHANNEL.stop()

        if e.type == pygame.MOUSEBUTTONDOWN:
            if scene == "MENU" and btn_hoithao.collidepoint(mx, my):
                if click_sound: click_sound.play()
                scene = "PRE_GUIDE" 
            elif scene == "PRE_GUIDE":
                scene = "GAME"
                TYPE_CHANNEL.stop()
            elif scene == "GAME":
                if btn_guide_trigger.collidepoint(mx, my):
                    show_dash_guide = not show_dash_guide
                elif not show_dash_guide:
                    for b in room_btns:
                        if b["rect"].collidepoint(mx, my):
                            if click_sound: click_sound.play()
                            if b["name"] in selected: selected.remove(b["name"])
                            elif len(selected) < 3: selected.add(b["name"])
                    
                    if btn_confirm.collidepoint(mx, my) and len(selected) == 3:
                        if selected == ANSWER:
                            if correct_sound: correct_sound.play()
                            TYPE_CHANNEL.stop()

                            write_result("WIN")     # ✅ GHI KẾT QUẢ
                            result_written = True
                            pygame.time.delay(800)  # cho nghe sound
                            pygame.quit()
                            sys.exit()
                        else: 
                            if wrong_sound: wrong_sound.play()
                            wrong_count += 1

                            if wrong_count >= 4:
                                if wrong_sound: wrong_sound.play()
                                TYPE_CHANNEL.stop()

                                write_result("LOSE")    # ❌ GHI THUA
                                result_written = True
                                pygame.time.delay(800)
                                pygame.quit()
                                sys.exit()
                            else:
                                scene = "LOSE"
                else: show_dash_guide = False
            elif scene == "LOSE":
                scene = "GAME"; selected.clear()

    # ================= RENDER =================
    if scene == "STORY":
        screen.blit(yard_bg, (0,0)); overlay_rect(120)
        spk, txt = story[current_dialogue_idx]
        if char_index < len(txt):
            char_index += 0.4
            if int(char_index) > last_char:
                if txt[int(char_index)-1].strip() and type_counter % 2 == 0:
                    if voice_talk: TYPE_CHANNEL.play(voice_talk, maxtime=120)
                type_counter += 1
                last_char = int(char_index)
        
        bw, bh = 1000, 180
        bx, by = (WIDTH-bw)//2, HEIGHT-220
        pygame.draw.rect(screen, WHITE, (bx, by, bw, bh), border_radius=15)
        pygame.draw.rect(screen, DARK_TEXT, (bx, by, bw, bh), 4, border_radius=15)
        screen.blit(font_m.render(spk, True, GREEN_PRIMARY), (bx+35, by+30))
        screen.blit(font_m.render(txt[:int(char_index)], True, DARK_TEXT), (bx+35, by+85))
        img = teacher_img if spk == "Chỉ huy" else leader_img
        # Chỉnh vị trí nhân vật
        if spk == "Chỉ huy":
            screen.blit(img, ( (bx + bw -200, by-100)))
        else:
            screen.blit(img, ( (bx + bw -200, by-100)))

    elif scene == "MENU":
        screen.blit(yard_bg, (0,0)); overlay_rect(160)
        pygame.draw.rect(screen, GREEN_PRIMARY, btn_hoithao, border_radius=20)
        t_ht = font_m.render("VÀO HỘI THAO", True, WHITE)
        screen.blit(t_ht, (btn_hoithao.centerx-t_ht.get_width()//2, btn_hoithao.centery-18))
        t_title = font_l.render("HỆ THỐNG QUẢN LÝ QUÂN SỰ", True, WHITE)
        screen.blit(t_title, (WIDTH//2 - t_title.get_width()//2, 200))

    elif scene == "PRE_GUIDE":
        screen.blit(yard_bg, (0,0))
        draw_nice_popup("CHỈ THỊ HỘI THAO", GUIDE_CONTENT, GREEN_PRIMARY)

    elif scene == "GAME":
        draw_dashboard()
        if show_dash_guide: draw_nice_popup("CHỈ THỊ CỦA CHỈ HUY", GUIDE_CONTENT)

    elif scene == "WIN":
        draw_dashboard()
        overlay_rect(190, (20, 40, 60))
        px, py, pw, ph = WIDTH//2-350, HEIGHT//2-200, 700, 360
        pygame.draw.rect(screen, (0, 0, 0), (px + 10, py + 10, pw, ph)) # Shadow
        pygame.draw.rect(screen, WHITE, (px, py, pw, ph))
        pygame.draw.rect(screen, (0, 0, 0), (px, py, pw, ph), 5)
        msg_t = font_l.render("MISSION COMPLETE", True, (0, 0, 0))
        msg_s = font_pixel.render("> BẠN ĐÃ HOÀN THÀNH NHIỆM VỤ <", True, (80, 80, 80))
        screen.blit(msg_t, (WIDTH//2 - msg_t.get_width()//2, py + 70))
        screen.blit(msg_s, (WIDTH//2 - msg_s.get_width()//2, py + 150))
        pygame.draw.rect(screen, (0, 0, 0), (ok_btn_rect.x + 5, ok_btn_rect.y + 5, ok_btn_rect.width, ok_btn_rect.height))
        pygame.draw.rect(screen, WHITE, ok_btn_rect)
        pygame.draw.rect(screen, (0, 0, 0), ok_btn_rect, 3)
        btn_txt = font_m.render("[ EXIT GAME ]", True, (0, 0, 0))
        screen.blit(btn_txt, (ok_btn_rect.centerx - btn_txt.get_width()//2, ok_btn_rect.centery - btn_txt.get_height()//2))

    elif scene == "LOSE":
        draw_dashboard()
        overlay_rect(180, (50, 20, 20)) 
        px, py, pw, ph = WIDTH//2-350, HEIGHT//2-200, 700, 360
        # Shadow bóng đổ Retro
        pygame.draw.rect(screen, (0, 0, 0), (px + 10, py + 10, pw, ph))
        pygame.draw.rect(screen, WHITE, (px, py, pw, ph))
        pygame.draw.rect(screen, (0, 0, 0), (px, py, pw, ph), 5)
        title_lose = font_guide_big.render("CẢNH BÁO", True, RED_ALARM)
        msg_1 = font_m.render(f"SAI LẦN {wrong_count}/4!", True, (0, 0, 0))
        msg_2 = font_pixel.render("> NHẤN CHUỘT ĐỂ THỬ LẠI <", True, (80, 80, 80))
        screen.blit(title_lose, (WIDTH//2 - title_lose.get_width()//2, py + 60))
        screen.blit(msg_1, (WIDTH//2 - msg_1.get_width()//2, py + 140))
        screen.blit(msg_2, (WIDTH//2 - msg_2.get_width()//2, py + 200))
        # Nút Thử lại Retro
        pygame.draw.rect(screen, (0, 0, 0), (ok_btn_rect.x + 5, ok_btn_rect.y + 5, ok_btn_rect.width, ok_btn_rect.height))
        pygame.draw.rect(screen, WHITE, ok_btn_rect)
        pygame.draw.rect(screen, (0, 0, 0), ok_btn_rect, 3)
        btn_txt = font_m.render("[ THỬ LẠI ]", True, (0, 0, 0))
        screen.blit(btn_txt, (ok_btn_rect.centerx - btn_txt.get_width()//2, ok_btn_rect.centery - btn_txt.get_height()//2))

    elif scene == "GAMEOVER":
        overlay_rect(255, (0,0,0))
        t = font_l.render("SYSTEM LOCKED - FAILED", True, RED_ALARM)
        screen.blit(t, (WIDTH//2-t.get_width()//2, HEIGHT//2-50))

    pygame.display.flip()
    clock.tick(60) 
pygame.quit()