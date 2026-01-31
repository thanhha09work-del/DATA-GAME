import pygame
import sys
import random
import statistics

# ================= KHỞI TẠO =================
pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 1200, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("HỆ THỐNG ĐIỂM DANH QUÂN SỰ")
clock = pygame.time.Clock()

# ================= NHẠC NỀN =================
BG_MUSIC_PATH = "/Users/thanhha/Documents/data soldier.../start bg.mp3"

try:
    pygame.mixer.music.load(BG_MUSIC_PATH)
    pygame.mixer.music.set_volume(0.5)
    pygame.mixer.music.play(-1)   # loop vô hạn
except Exception as e:
    print("Lỗi nhạc nền:", e)

# ================= MÀU SẮC =================
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
MILITARY_GREEN = (66, 131, 86)  
GRAY_LIGHT = (230, 230, 230)
TEXT_RED = (200, 60, 60)
TEXT_GREEN = (66, 131, 86)

# ================= FONT =================
font_sm = pygame.font.SysFont("Segoe UI", 24)
font_md = pygame.font.SysFont("Segoe UI", 24, bold=True)
font_lg = pygame.font.SysFont("Arial", 56, bold=True)
font_esc = pygame.font.SysFont("Segoe UI", 22, bold=True)

# ================= TÀI NGUYÊN =================
try:
    bg = pygame.image.load("/Users/thanhha/Documents/data soldier.../ban1.jpg").convert()
    bg = pygame.transform.scale(bg, (WIDTH, HEIGHT))
except:
    bg = pygame.Surface((WIDTH, HEIGHT))
    bg.fill((60, 60, 60))

# Load âm thanh
click_s = pygame.mixer.Sound("/Users/thanhha/Documents/data soldier.../click.wav")
wrong_s = pygame.mixer.Sound("/Users/thanhha/Documents/data soldier.../game/wrong.wav.mp3")
win_s = pygame.mixer.Sound("/Users/thanhha/Documents/data soldier.../game/chọn đúng.wav.wav")

# ================= DỮ LIỆU =================
rooms_data = []
for i in range(9):
    total = random.randint(18, 22)
    data = []
    for _ in range(7):
        v = random.randint(0, 1)
        data.append((total - v, v))
    v_list = [v for _, v in data]
    score = 100 - (sum(v_list) / total) * 50 - (statistics.pstdev([v/total for v in v_list]) * 30)
    rooms_data.append({"name": f"Phòng {i+1}", "total": total, "data": data, "score": round(max(0, score), 2)})

BEST_ROOM_NAME = max(rooms_data, key=lambda x: x["score"])["name"]

hitboxes = []
for i in range(9):
    r = pygame.Rect(110 + (i % 3) * 345, 100 + (i // 3) * 205, 280, 180)
    hitboxes.append({"rect": r, "room": rooms_data[i]})

btn_quiz_rect = pygame.Rect(WIDTH - 320, 10, 300, 60)

# ================= HÀM VẼ GIAO DIỆN =================

def draw_room_popup(room):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 100))
    screen.blit(overlay, (0, 0))

    panel = pygame.Rect(WIDTH // 2 - 250, HEIGHT // 2 - 320, 500, 640)
    pygame.draw.rect(screen, BLACK, panel, border_radius=40)
    pygame.draw.rect(screen, WHITE, panel.inflate(-4, -4), border_radius=40)
    
    header = pygame.Rect(panel.x + 10, panel.y + 10, panel.w - 20, 100)
    pygame.draw.rect(screen, MILITARY_GREEN, header, border_radius=30)
    
    title = font_md.render(f"{room['name']} (Sĩ số: {room['total']})", True, WHITE)
    screen.blit(title, (header.centerx - title.get_width() // 2, header.y + 30))

    y = panel.y + 150
    for i, (p, v) in enumerate(room["data"], 1):
        day_t = font_md.render(f"Ngày {i}", True, BLACK)
        screen.blit(day_t, (panel.x + 60, y))
        color = TEXT_GREEN if v == 0 else TEXT_RED
        status_t = font_md.render(f"Có mặt: {p} | Vắng: {v}", True, color)
        screen.blit(status_t, (panel.x + 180, y))
        y += 50

    score_lbl = font_md.render(f"ĐIỂM THI ĐUA: {room['score']}", True, MILITARY_GREEN)
    screen.blit(score_lbl, (panel.centerx - score_lbl.get_width() // 2, panel.bottom - 140))
    esc_t = font_esc.render("Nhấn phím Esc để đóng", True, (180, 180, 180))
    screen.blit(esc_t, (panel.centerx - esc_t.get_width() // 2, panel.bottom - 60))

def draw_quiz_popup(selected_room):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 120))
    screen.blit(overlay, (0, 0))

    panel = pygame.Rect(WIDTH // 2 - 220, HEIGHT // 2 - 350, 440, 700)
    pygame.draw.rect(screen, BLACK, panel, border_radius=45)
    pygame.draw.rect(screen, WHITE, panel.inflate(-6, -6), border_radius=45)

    header = pygame.Rect(panel.x + 10, panel.y + 10, panel.w - 20, 80)
    pygame.draw.rect(screen, MILITARY_GREEN, header, border_radius=35)
    title = font_md.render("CHỌN PHÒNG XUẤT SẮC", True, WHITE)
    screen.blit(title, (header.centerx - title.get_width() // 2, header.y + 22))

    btns = []
    y = panel.y + 110
    for room in rooms_data:
        r = pygame.Rect(panel.x + 40, y, panel.w - 80, 45)
        color, bg_c = (WHITE, MILITARY_GREEN) if selected_room == room["name"] else (BLACK, GRAY_LIGHT)
        pygame.draw.rect(screen, bg_c, r, border_radius=22)
        t = font_md.render(room["name"].upper(), True, color)
        screen.blit(t, (r.centerx - t.get_width() // 2, r.y + 6))
        btns.append((r, room["name"]))
        y += 55

    btn_choose = pygame.Rect(panel.x + 40, panel.bottom - 80, panel.w - 80, 55)
    pygame.draw.rect(screen, MILITARY_GREEN, btn_choose, border_radius=25)
    txt = font_md.render("Chọn", True, WHITE)
    screen.blit(txt, (btn_choose.centerx - txt.get_width() // 2, btn_choose.y + 10))
    return btns, btn_choose

def draw_result(win):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))

    box = pygame.Rect(WIDTH // 2 - 350, HEIGHT // 2 - 160, 700, 320)
    pygame.draw.rect(screen, BLACK, (box.x + 12, box.y + 12, box.w, box.h))
    pygame.draw.rect(screen, (235, 235, 235), box)
    pygame.draw.rect(screen, BLACK, box, 3)

    m_text = "MISSION COMPLETE" if win else "MISSION FAILED"
    m_render = font_lg.render(m_text, True, BLACK)
    screen.blit(m_render, (box.centerx - m_render.get_width() // 2, box.y + 60))

    sub_text = "> Chúc mừng bạn đã hoàn thành nhiệm vụ! <" if win else "> Vui lòng kiểm tra lại dữ liệu phòng! <"
    sub_render = font_md.render(sub_text, True, (0, 150, 0) if win else TEXT_RED)
    screen.blit(sub_render, (box.centerx - sub_render.get_width() // 2, box.y + 150))

    btn_exit = pygame.Rect(box.centerx - 120, box.bottom - 90, 240, 60)
    pygame.draw.rect(screen, BLACK, (btn_exit.x + 5, btn_exit.y + 5, btn_exit.w, btn_exit.h))
    pygame.draw.rect(screen, WHITE, btn_exit)
    pygame.draw.rect(screen, BLACK, btn_exit, 2)
    
    t_render = font_md.render("[ EXIT ]" if win else "[ QUAY LẠI ]", True, BLACK)
    screen.blit(t_render, (btn_exit.centerx - t_render.get_width() // 2, btn_exit.y + 14))
    return btn_exit

# ================= LOOP =================
view_room = None; quiz = False; selected = None; result = None

while True:
    screen.blit(bg, (0, 0))
    pygame.draw.rect(screen, MILITARY_GREEN, btn_quiz_rect, border_radius=15)
    screen.blit(font_md.render("BÌNH CHỌN THI ĐUA", True, WHITE), (btn_quiz_rect.centerx - 120, btn_quiz_rect.y + 15))

    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.mixer.music.stop()
            pygame.quit()
            sys.exit()
        if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE: view_room = None
        if e.type == pygame.MOUSEBUTTONDOWN:
            click_s.play()
            if result is not None:
                if result_btn.collidepoint(e.pos):
                    if result: pygame.quit(); sys.exit()
                    else: result = None; selected = None
            elif view_room: view_room = None
            elif quiz:
                for r, name in quiz_btns:
                    if r.collidepoint(e.pos):
                        selected = name

                if btn_choose.collidepoint(e.pos) and selected:
                    result = (selected == BEST_ROOM_NAME)

                    # Tắt nhạc nền khi có kết quả
                    pygame.mixer.music.stop()

                    if result:
                        win_s.play()
                    else:
                        wrong_s.play()

                    quiz = False
            else:
                if btn_quiz_rect.collidepoint(e.pos): quiz = True
                for hb in hitboxes:
                    if hb["rect"].collidepoint(e.pos): view_room = hb["room"]

    if view_room: draw_room_popup(view_room)
    elif quiz: quiz_btns, btn_choose = draw_quiz_popup(selected)
    if result is not None: result_btn = draw_result(result)

    pygame.display.flip()
    clock.tick(60)