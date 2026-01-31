import pygame
import sys
import random
import statistics

# ================= INIT =================
pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
# ================= MUSIC =================
BG_MUSIC_PATH = "/Users/thanhha/Documents/data soldier.../start bg.mp3"

try:
    pygame.mixer.music.load(BG_MUSIC_PATH)
    pygame.mixer.music.set_volume(0.5)
    pygame.mixer.music.play(-1)  # loop vô hạn
except Exception as e:
    print("Lỗi nhạc nền:", e)

WIDTH, HEIGHT = 1200, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("HỘI THAO KỸ THUẬT: THÁO LẮP SÚNG")
clock = pygame.time.Clock()

# ================= MÀU SẮC & CẤU HÌNH (THEO STYLE MỚI) =================
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BG_MODAL = (240, 245, 240) 
GREEN_MILITARY = (65, 131, 86)  # Xanh lá quân đội
RED_ALERT = (200, 60, 60)      # Đỏ cảnh báo
GOLD = (218, 165, 32)
GRAY_LIGHT = (230, 230, 230)

# ================= FONT =================
font_sm = pygame.font.SysFont("Segoe UI", 19)
font_md = pygame.font.SysFont("Segoe UI", 24, bold=True)
font_lg = pygame.font.SysFont("Segoe UI", 32, bold=True)
font_xl = pygame.font.SysFont("Segoe UI", 60, bold=True) # Dành cho bảng Mission

# ================= LOAD TÀI NGUYÊN =================
def load_assets():
    try:
        # Đường dẫn ảnh nền của bạn
        bg = pygame.image.load("/Users/thanhha/Documents/data soldier.../ban1.jpg").convert() 
        bg = pygame.transform.scale(bg, (WIDTH, HEIGHT))
        
        click_snd = pygame.mixer.Sound("/Users/thanhha/Documents/data soldier.../click.wav")
        correct_snd = pygame.mixer.Sound("/Users/thanhha/Documents/data soldier.../chọn đúng.wav.wav")
        wrong_snd = pygame.mixer.Sound("/Users/thanhha/Documents/data soldier.../game/wrong.wav.mp3")
        
        return bg, click_snd, correct_snd, wrong_snd
    except:
        temp_bg = pygame.Surface((WIDTH, HEIGHT))
        temp_bg.fill((45, 65, 45)) 
        return temp_bg, None, None, None

bg_img, click_snd, correct_snd, wrong_snd = load_assets()

# ================= TẠO DỮ LIỆU (GIỮ NGUYÊN LOGIC) =================
soldiers_data = []
for i in range(9):
    attempts = []
    base_speed = random.uniform(21.0, 28.0)
    consistency = random.uniform(0.5, 3.0)
    for _ in range(5):
        time_val = max(20.0, min(30.0, random.gauss(base_speed, consistency)))
        attempts.append(round(time_val, 2))

    # Tính performance
    avg_time = statistics.mean(attempts)
    stability = statistics.stdev(attempts)
    best_record = min(attempts)
    final_score = avg_time + (stability * 1.5) 

    soldiers_data.append({
        "name": f"PHÒNG {i+1}", 
        "data": attempts,
        "score": round(final_score, 2),
        "stats": {"avg": round(avg_time, 2), "std": round(stability, 2), "best": best_record}
    })

best_soldier = min(soldiers_data, key=lambda x: x["score"])
BEST_SOLDIER_NAME = best_soldier["name"]

# ================= HITBOX (TÀNG HÌNH THEO VỊ TRÍ TỜ GIẤY) =================
paper_hitboxes = [
    (285, 115, 175, 105), (505, 120, 175, 105), (720, 115, 175, 105),
    (240, 355, 185, 110), (465, 360, 180, 110), (685, 355, 185, 110),
    (270, 585, 200, 115), (515, 595, 195, 115), (745, 590, 200, 115)
]
hitboxes = [{"rect": pygame.Rect(c), "soldier": soldiers_data[i]} for i, c in enumerate(paper_hitboxes)]
btn_quiz_rect = pygame.Rect(WIDTH - 320, 20, 300, 75)

# ================= UI FUNCTIONS (THAY ĐỔI ĐỒ HỌA) =================

def draw_detail_popup(soldier):
    """Bảng chi tiết 5 lần lắp súng - Style Xanh lá bo tròn"""
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    screen.blit(overlay, (0, 0))

    panel = pygame.Rect(WIDTH//2 - 240, HEIGHT//2 - 310, 480, 620)
    pygame.draw.rect(screen, WHITE, panel, border_radius=40)

    # Header Xanh lá
    header_rect = pygame.Rect(panel.x, panel.y, panel.w, 100)
    pygame.draw.rect(screen, GREEN_MILITARY, header_rect, border_top_left_radius=40, border_top_right_radius=40)
    title = font_md.render(soldier['name'], True, WHITE)
    screen.blit(title, (header_rect.centerx - title.get_width()//2, header_rect.centery - title.get_height()//2))

    y_pos = panel.y + 130
    def draw_stat_row(y, label, val, color, max_val):
        lbl = font_sm.render(label, True, BLACK)
        screen.blit(lbl, (panel.x + 40, y))
        v_txt = font_sm.render(f"{val}s", True, color)
        screen.blit(v_txt, (panel.right - 40 - v_txt.get_width(), y))
        # Progress Bar
        pygame.draw.rect(screen, GRAY_LIGHT, (panel.x + 40, y + 30, panel.w - 80, 15), border_radius=10)
        w = int((panel.w - 80) * (val / max_val))
        pygame.draw.rect(screen, color, (panel.x + 40, y + 30, w, 15), border_radius=10)

    # Hiển thị 5 lần thực hiện
    for i, t in enumerate(soldier["data"]):
        color = RED_ALERT if t > 27 else GREEN_MILITARY
        draw_stat_row(y_pos + i*80, f"Lần {i+1}:", t, color, 35)

    # Tổng kết Score

    score_txt = font_lg.render(f"ĐIỂM QUY ĐỔI: {soldier['score']}", True, GREEN_MILITARY)
    screen.blit(score_txt, (panel.centerx - score_txt.get_width()//2, panel.bottom - 110))
    
    esc_t = font_sm.render("Nhấn phím Esc để đóng", True, (180, 180, 180))
    screen.blit(esc_t, (panel.centerx - esc_t.get_width()//2, panel.bottom - 40))

def draw_quiz_popup(selected_name):
    """Bảng chọn người chiến thắng - Style Nút bầu dục"""
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))

    box = pygame.Rect(WIDTH//2 - 225, HEIGHT//2 - 350, 450, 700)
    pygame.draw.rect(screen, WHITE, box, border_radius=45)

    header = pygame.Rect(box.x + 20, box.y + 20, box.w - 40, 80)
    pygame.draw.rect(screen, GREEN_MILITARY, header, border_radius=40)
    title = font_md.render("CHỌN PHÒNG XUẤT SẮC", True, WHITE)
    screen.blit(title, (header.centerx - title.get_width()//2, header.centery - title.get_height()//2))

    rects = []
    y = box.y + 120
    for s in soldiers_data:
        r = pygame.Rect(box.x + 50, y, 350, 42)
        color = SELECTED_COLOR if selected_name == s["name"] else GRAY_LIGHT
        pygame.draw.rect(screen, color, r, border_radius=22)
        txt = font_md.render(s["name"], True, BLACK)
        screen.blit(txt, (r.centerx - txt.get_width()//2, r.centery - txt.get_height()//2))
        rects.append((r, s["name"]))
        y += 52

    confirm_btn = pygame.Rect(box.x + 50, box.bottom - 85, 350, 65)
    pygame.draw.rect(screen, GREEN_MILITARY, confirm_btn, border_radius=32)
    ct = font_md.render("Chọn", True, WHITE)
    screen.blit(ct, (confirm_btn.centerx - ct.get_width()//2, confirm_btn.centery - ct.get_height()//2))
    
    return rects, confirm_btn

def draw_mission_result(win):
    """Bảng Mission Complete/Failed phong cách Retro"""
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))

    box = pygame.Rect(WIDTH // 2 - 350, HEIGHT // 2 - 160, 700, 320)
    pygame.draw.rect(screen, BLACK, (box.x + 12, box.y + 12, box.w, box.h))
    pygame.draw.rect(screen, (245, 245, 245), box)
    pygame.draw.rect(screen, BLACK, box, 4)

    m_text = "MISSION COMPLETE" if win else "MISSION FAILED"
    m_render = font_xl.render(m_text, True, BLACK)
    screen.blit(m_render, (box.centerx - m_render.get_width() // 2, box.y + 60))

    sub_text = "> Chúc mừng bạn đã hoàn thành nhiệm vụ! <" if win else "> Vui lòng kiểm tra lại dữ liệu! <"
    sub_render = font_md.render(sub_text, True, (0, 130, 0) if win else RED_ALERT)
    screen.blit(sub_render, (box.centerx - sub_render.get_width() // 2, box.y + 160))

    btn_exit = pygame.Rect(box.centerx - 120, box.bottom - 90, 240, 60)
    pygame.draw.rect(screen, BLACK, (btn_exit.x + 5, btn_exit.y + 5, btn_exit.w, btn_exit.h))
    pygame.draw.rect(screen, WHITE, btn_exit)
    pygame.draw.rect(screen, BLACK, btn_exit, 2)
    
    t_label = "[ EXIT GAME ]" if win else "[ THỬ LẠI ]"
    t_render = font_md.render(t_label, True, BLACK)
    screen.blit(t_render, (btn_exit.centerx - t_render.get_width() // 2, btn_exit.y + 15))
    return btn_exit

# ================= MAIN LOOP =================
view_soldier = None; quiz_active = False; selected_name = None; result_status = None
SELECTED_COLOR = (180, 210, 190)

while True:
    screen.blit(bg_img, (0, 0))
    
    # Vẽ nút Bình chọn góc phải trên
    pygame.draw.rect(screen, GREEN_MILITARY, btn_quiz_rect, border_radius=35)
    pygame.draw.rect(screen, WHITE, btn_quiz_rect, 3, border_radius=35)
    btn_t = font_md.render("BÌNH CHỌN XUẤT SẮC", True, WHITE)
    screen.blit(btn_t, (btn_quiz_rect.centerx - btn_t.get_width() // 2, btn_quiz_rect.centery - btn_t.get_height() // 2))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.mixer.music.stop()
            pygame.quit()
            sys.exit()
        
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            view_soldier = quiz_active = result_status = None

        if event.type == pygame.MOUSEBUTTONDOWN:
            if click_snd: click_snd.play()
            pos = event.pos
            
            if result_status is not None:
                if res_btn_rect.collidepoint(pos):
                    if result_status: pygame.quit(); sys.exit()
                    else: result_status = None; selected_name = None
            elif quiz_active:
                quiz_btns, btn_confirm = draw_quiz_popup(selected_name)
                for r, name in quiz_btns:
                    if r.collidepoint(pos): selected_name = name
                if btn_confirm.collidepoint(pos) and selected_name:
                    result_status = (selected_name == BEST_SOLDIER_NAME)
                    if result_status:
                        pygame.mixer.music.stop()
                        if correct_snd: correct_snd.play()
                    else:
                        if wrong_snd: wrong_snd.play()
                    quiz_active = False
            elif view_soldier:
                view_soldier = None
            else:
                if btn_quiz_rect.collidepoint(pos): quiz_active = True
                for hb in hitboxes:
                    if hb["rect"].collidepoint(pos): view_soldier = hb["soldier"]

    if view_soldier: draw_detail_popup(view_soldier)
    elif quiz_active: current_quiz_ui = draw_quiz_popup(selected_name)
    if result_status is not None: res_btn_rect = draw_mission_result(result_status)

    pygame.display.flip()
    clock.tick(60)