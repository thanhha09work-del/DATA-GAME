import pygame
import sys
import random

# ================= KHỞI TẠO =================
pygame.init()
pygame.mixer.init()  # Khởi tạo bộ trộn âm thanh

WIDTH, HEIGHT = 1200, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("HỘI THAO QUÂN SỰ: QUẢN LÝ THI ĐUA")
clock = pygame.time.Clock()

# ================= NHẠC NỀN =================
BG_MUSIC_PATH = "/Users/thanhha/Documents/data soldier.../start bg.mp3"

try:
    pygame.mixer.music.load(BG_MUSIC_PATH)
    pygame.mixer.music.set_volume(0.5)
    pygame.mixer.music.play(-1)  # loop vô hạn
except Exception as e:
    print("Lỗi nhạc nền:", e)

# ================= TÀI NGUYÊN ÂM THANH =================
try:
    # Load các file sound từ máy của bạn
    click_snd = pygame.mixer.Sound("/Users/thanhha/Documents/data soldier.../click.wav")
    win_snd = pygame.mixer.Sound("/Users/thanhha/Documents/data soldier.../chọn đúng.wav.wav")
    wrong_snd = pygame.mixer.Sound("/Users/thanhha/Documents/data soldier.../game/wrong.wav.mp3")
    # Điều chỉnh âm lượng nếu cần (0.0 đến 1.0)
    click_snd.set_volume(0.6)
    win_snd.set_volume(0.8)
    wrong_snd.set_volume(0.7)
except Exception as e:
    print(f"Lỗi load âm thanh: {e}")
    click_snd = win_snd = wrong_snd = None

# ================= MÀU SẮC & FONT =================
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN_THEME = (69, 130, 86)    
GRAY_LIGHT = (235, 235, 235)   
BAR_BG = (230, 230, 230)       
ORANGE_RUN = (230, 126, 34)
BLUE_SWIM = (52, 152, 219)
RED_SHOOT = (231, 76, 60)
SELECTED_COLOR = (180, 210, 190)

font_sm = pygame.font.SysFont("Segoe UI", 20)
font_md = pygame.font.SysFont("Segoe UI", 24, bold=True)
font_lg = pygame.font.SysFont("Arial", 60, bold=True)

# ================= TÀI NGUYÊN HÌNH ẢNH =================
try:
    bg = pygame.image.load("/Users/thanhha/Documents/data soldier.../ban1.jpg").convert()
    bg = pygame.transform.scale(bg, (WIDTH, HEIGHT))
except:
    bg = pygame.Surface((WIDTH, HEIGHT))
    bg.fill((60, 60, 60))

# ================= DỮ LIỆU =================
rooms_data = []
for i in range(9):
    run_t = round(random.uniform(12.5, 16.0), 2)
    swim_t = round(random.uniform(70.0, 100.0), 1)
    shoot_s = random.randint(18, 30)
    score = round((run_t * 10 + swim_t) - (shoot_s * 3), 2)
    rooms_data.append({"name": f"Phòng {i+1}", "run": run_t, "swim": swim_t, "shoot": shoot_s, "score": score})

BEST_ROOM_NAME = min(rooms_data, key=lambda x: x["score"])["name"]

paper_hitboxes = [
    (285, 115, 175, 105), (505, 120, 175, 105), (720, 115, 175, 105),
    (240, 355, 185, 110), (465, 360, 180, 110), (685, 355, 185, 110),
    (270, 585, 200, 115), (515, 595, 195, 115), (745, 590, 200, 115)
]
hitboxes = [{"rect": pygame.Rect(c), "room": rooms_data[i]} for i, c in enumerate(paper_hitboxes)]
btn_quiz_rect = pygame.Rect(WIDTH - 320, 20, 300, 75)

# ================= HÀM VẼ =================
def draw_quiz_button():
    pygame.draw.rect(screen, GREEN_THEME, btn_quiz_rect, border_radius=40)
    pygame.draw.rect(screen, WHITE, btn_quiz_rect, 3, border_radius=40)
    txt = font_md.render("CHỌN PHÒNG THẮNG", True, WHITE)
    screen.blit(txt, (btn_quiz_rect.centerx - txt.get_width()//2, btn_quiz_rect.centery - txt.get_height()//2))

def draw_detail_popup(room):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 150))
    screen.blit(overlay, (0, 0))
    panel = pygame.Rect(WIDTH // 2 - 240, HEIGHT // 2 - 300, 480, 600)
    pygame.draw.rect(screen, WHITE, panel, border_radius=40)
    header = pygame.Rect(panel.x, panel.y, panel.width, 100)
    pygame.draw.rect(screen, GREEN_THEME, header, border_top_left_radius=40, border_top_right_radius=40)
    title = font_md.render(room['name'].upper(), True, WHITE)
    screen.blit(title, (header.centerx - title.get_width() // 2, header.centery - title.get_height() // 2))
    
    y = panel.y + 130
    def draw_row(y, label, val, unit, color, max_v):
        screen.blit(font_sm.render(label, True, BLACK), (panel.x + 40, y))
        v_txt = font_sm.render(f"{val} {unit}", True, color)
        screen.blit(v_txt, (panel.right - 40 - v_txt.get_width(), y))
        pygame.draw.rect(screen, BAR_BG, (panel.x + 40, y + 30, panel.width - 80, 15), border_radius=10)
        pygame.draw.rect(screen, color, (panel.x + 40, y + 30, int((panel.width - 80) * min(val/max_v, 1)), 15), border_radius=10)

    draw_row(y, "1. Chạy Vũ Trang (phút)", room["run"], "phút", ORANGE_RUN, 20)
    draw_row(y+90, "2. Bơi Bao Gói (giây)", room["swim"], "giây", BLUE_SWIM, 120)
    draw_row(y+180, "3. Bắn Súng AK (điểm)", room["shoot"], "điểm", RED_SHOOT, 30)
    score_txt = font_md.render(f"ĐIỂM QUY ĐỔI: {room['score']}", True, GREEN_THEME)
    screen.blit(score_txt, (panel.centerx - score_txt.get_width() // 2, y + 310))
    esc_t = font_sm.render("Nhấn phím Esc để đóng", True, (180, 180, 180))
    screen.blit(esc_t, (panel.centerx - esc_t.get_width() // 2, panel.bottom - 40))

def draw_quiz_popup(selected_name):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))
    panel = pygame.Rect(WIDTH // 2 - 225, HEIGHT // 2 - 350, 450, 700)
    pygame.draw.rect(screen, WHITE, panel, border_radius=45)
    header = pygame.Rect(panel.x + 20, panel.y + 20, panel.w - 40, 80)
    pygame.draw.rect(screen, GREEN_THEME, header, border_radius=40)
    screen.blit(font_md.render("CHỌN PHÒNG XUẤT SẮC", True, WHITE), (header.centerx-130, header.centery-15))
    
    btns = []
    y = panel.y + 120
    for room in rooms_data:
        r = pygame.Rect(panel.x + 40, y, 350, 42)
        bg_c = SELECTED_COLOR if selected_name == room["name"] else GRAY_LIGHT
        pygame.draw.rect(screen, bg_c, r, border_radius=22)
        t = font_md.render(room["name"], True, BLACK)
        screen.blit(t, (r.centerx - t.get_width() // 2, r.y + 6))
        btns.append((r, room["name"]))
        y += 52
    
    confirm = pygame.Rect(panel.x + 50, panel.bottom - 85, 350, 65)
    pygame.draw.rect(screen, GREEN_THEME, confirm, border_radius=32)
    screen.blit(font_md.render("Chọn", True, WHITE), (confirm.centerx - 30, confirm.y + 15))
    return btns, confirm

def draw_mission_result(win):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))
    box_w, box_h = 750, 380
    box = pygame.Rect(WIDTH // 2 - box_w // 2, HEIGHT // 2 - box_h // 2, box_w, box_h)
    pygame.draw.rect(screen, BLACK, (box.x + 12, box.y + 12, box.w, box.h))
    pygame.draw.rect(screen, (245, 245, 245), box)
    pygame.draw.rect(screen, BLACK, box, 5)

    main_text = "MISSION COMPLETE" if win else "MISSION FAILED"
    sub_text = "> Chúc mừng bạn đã hoàn thành nhiệm vụ! <" if win else "> Vui lòng kiểm tra lại dữ liệu phòng! <"
    main_render = font_lg.render(main_text, True, BLACK)
    sub_render = font_md.render(sub_text, True, (0, 130, 0) if win else (200, 0, 0))
    screen.blit(main_render, (box.centerx - main_render.get_width() // 2, box.y + 70))
    screen.blit(sub_render, (box.centerx - sub_render.get_width() // 2, box.y + 170))

    btn_w, btn_h = 280, 65
    btn_rect = pygame.Rect(box.centerx - btn_w // 2, box.bottom - 100, btn_w, btn_h)
    pygame.draw.rect(screen, BLACK, btn_rect, 2)
    inner = btn_rect.inflate(-8, -8)
    pygame.draw.rect(screen, BLACK, inner, 1)
    btn_label = "[ EXIT GAME ]" if win else "[ THỬ LẠI ]"
    btn_t = font_md.render(btn_label, True, BLACK)
    screen.blit(btn_t, (btn_rect.centerx - btn_t.get_width() // 2, btn_rect.centery - btn_t.get_height() // 2))
    return btn_rect

# ================= VÒNG LẶP CHÍNH =================
view_room = None; quiz = False; selected = None; result_status = None; res_btn = None

while True:
    screen.blit(bg, (0, 0))
    draw_quiz_button()

    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        
        if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
            if click_snd: click_snd.play() # Sound khi đóng
            view_room = quiz = result_status = None

        if e.type == pygame.MOUSEBUTTONDOWN:
            pos = e.pos
            # 1. Sound click chung cho mọi lần nhấn chuột
            if click_snd: click_snd.play()

            if result_status is not None:
                if res_btn.collidepoint(pos):
                    if result_status == True:
                        pygame.quit()
                        sys.exit()
                    else:
                        result_status = None
                        selected = None
            elif quiz:
                quiz_btns, btn_confirm = current_quiz_ui
                for r, name in quiz_btns:
                    if r.collidepoint(pos):
                        selected = name
                if btn_confirm.collidepoint(pos) and selected:
                    result_status = (selected == BEST_ROOM_NAME)
                    # 2. Sound thắng/thua khi nhấn Chọn
                    pygame.mixer.music.stop()  # Tắt nhạc nền trước

                    if result_status:
                        if win_snd:
                            win_snd.play()
                    else:
                        if wrong_snd:
                            wrong_snd.play()
                    quiz = False
            elif view_room:
                view_room = None
            else:
                if btn_quiz_rect.collidepoint(pos):
                    quiz = True
                for hb in hitboxes:
                    if hb["rect"].collidepoint(pos):
                        view_room = hb["room"]

    if view_room:
        draw_detail_popup(view_room)
    elif quiz:
        current_quiz_ui = draw_quiz_popup(selected)
    
    if result_status is not None:
        res_btn = draw_mission_result(result_status)

    pygame.display.flip()
    clock.tick(60)