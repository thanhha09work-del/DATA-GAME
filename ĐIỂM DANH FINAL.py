import pygame
import sys
import random

# ================== KHỞI TẠO ==================
pygame.init()
pygame.mixer.init()

# ================== CẤU HÌNH KHUNG HÌNH ==================
WIDTH, HEIGHT = 1200, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Điểm danh Quân số - Random Edition")

clock = pygame.time.Clock()

# ================== FONT & MÀU SẮC ==================
FONT = pygame.font.SysFont("Segoe UI", 20)
FONT_BOLD = pygame.font.SysFont("Segoe UI", 24, bold=True)
FONT_INPUT = pygame.font.SysFont("Segoe UI", 60, bold=True)
font_title = pygame.font.SysFont("Segoe UI", 45, bold=True)
font_pixel = pygame.font.SysFont("Segoe UI", 22, bold=True) 

WHITE, BLACK = (255, 255, 255), (0, 0, 0)
GRAY_BG, GRAY_INPUT, SHADOW = (240, 240, 240), (220, 220, 220), (40, 40, 40)
RED_ERROR = (200, 30, 30)

# ================== LOAD TÀI NGUYÊN ==================
BGM_PATH = "/Users/thanhha/Documents/data soldier.../start bg.mp3"
def load_assets():
    try:
        s_raw = pygame.image.load("/Users/thanhha/Documents/data soldier.../đồ họa/phu1.png").convert_alpha()
        lt_raw = pygame.image.load("/Users/thanhha/Documents/data soldier.../đồ họa/lt.png").convert_alpha()
        tp_raw = pygame.image.load("/Users/thanhha/Documents/data soldier.../đồ họa/nhan.png").convert_alpha()
        bg = pygame.image.load("/Users/thanhha/Documents/data soldier.../đồ họa/sân.png").convert()
        bg = pygame.transform.scale(bg, (WIDTH, HEIGHT))
        type_snd = pygame.mixer.Sound("/Users/thanhha/Documents/data soldier.../thoại chạy.wav")
        pop_snd = pygame.mixer.Sound("/Users/thanhha/Documents/data soldier.../click.wav")
        win_snd = pygame.mixer.Sound("/Users/thanhha/Documents/data soldier.../chọn đúng.wav.wav")
        type_snd.set_volume(0.5); pop_snd.set_volume(0.8); win_snd.set_volume(0.7)
    except:
        s_raw = lt_raw = tp_raw = pygame.Surface((100, 200))
        bg = pygame.Surface((WIDTH, HEIGHT)); bg.fill((100, 100, 100))
        type_snd = pop_snd = win_snd = None
    return s_raw, lt_raw, tp_raw, bg, type_snd, pop_snd, win_snd

def scale_by_height(img, target_h):
    w, h = img.get_size()
    return pygame.transform.scale(img, (int(w * (target_h / h)), target_h))

S_RAW, LT_RAW, TP_RAW, BG_IMG, TYPE_SND, POP_SND, WIN_SND = load_assets()
soldier_img = scale_by_height(S_RAW, 320)
loptruong_img = scale_by_height(LT_RAW, 240)
truongphong_img = scale_by_height(TP_RAW, 260)

# ================== RANDOM QUÂN SỐ & ĐỘI HÌNH ==================
num_actual = random.randint(16, 19) 
soldiers = []
per_row = (num_actual + 1) // 2
spacing_x, spacing_y = 110, 140

for i in range(num_actual):
    row, col = i // per_row, i % per_row
    curr_row_count = per_row if row == 0 else (num_actual - per_row)
    start_x = (WIDTH // 2) - ((curr_row_count - 1) * spacing_x) // 2
    x, y = start_x + col * spacing_x, 650 + (row * spacing_y)
    soldiers.append(soldier_img.get_rect(midbottom=(x, y)))

# ================== TRẠNG THÁI & BIẾN ĐIỀU KHIỂN ==================
STATE_DIALOG, STATE_COUNT, STATE_FORM, STATE_DONE = 0, 1, 2, 3
state = STATE_DIALOG
present_input, dialog_index = "", 0
dialogues = [
    ("loptruong", "Đã tập hợp xong chưa?"),
    ("truongphong", f"Báo cáo! Đã tập hợp xong."),
    ("loptruong", "Báo cáo quân số!")
]
text_counter, typing_speed, last_char_count = 0, 0.2, 0
played_win_sound = False
error_msg = ""
error_timer = 0
show_esc_hint = False

# UI RECTS
guide_rect = pygame.Rect(30, 30, 480, 160) 
log_btn = pygame.Rect(WIDTH - 280, 30, 250, 60)
panel_rect = pygame.Rect(WIDTH//2 - 225, HEIGHT//2 - 160, 450, 320)
save_btn = pygame.Rect(panel_rect.centerx - 100, panel_rect.y + 230, 200, 60)
exit_btn = pygame.Rect(WIDTH//2 - 100, HEIGHT//2 + 50, 200, 60)
pygame.mixer.music.load(BGM_PATH)
pygame.mixer.music.set_volume(0.4)  # chỉnh nhỏ để không át thoại
pygame.mixer.music.play(-1)  
# ================== LOOP CHÍNH ==================
while True:
    screen.blit(BG_IMG, (0, 0))
    for r in soldiers: screen.blit(soldier_img, r)

    # --- HƯỚNG DẪN ---
    if state != STATE_DONE:
        pygame.draw.rect(screen, SHADOW, (guide_rect.x + 6, guide_rect.y + 6, 480, 160))
        pygame.draw.rect(screen, WHITE, guide_rect); pygame.draw.rect(screen, BLACK, guide_rect, 3)
        screen.blit(FONT_BOLD.render("[ HƯỚNG DẪN ]", True, BLACK), (50, 45))
        screen.blit(FONT.render("- ENTER: Tiếp tục / Hiện chữ nhanh", True, BLACK), (50, 85))
        screen.blit(FONT.render("- Click SỔ ĐIỂM DANH để nhập số", True, BLACK), (50, 115))
        screen.blit(FONT.render("- Đếm số người dưới sân rồi nhập", True, BLACK), (50, 145))

    # --- TRẠNG THÁI HỘI THOẠI ---
    if state == STATE_DIALOG:
        diag_box = pygame.Rect(100, HEIGHT - 200, WIDTH - 200, 150)
        pygame.draw.rect(screen, WHITE, diag_box); pygame.draw.rect(screen, BLACK, diag_box, 3)
        speaker, full_text = dialogues[dialog_index]
        if text_counter < len(full_text):
            text_counter += typing_speed
            if int(text_counter) > last_char_count:
                if TYPE_SND: TYPE_SND.play(maxtime=300); last_char_count = int(text_counter)
        display_text = full_text[:int(text_counter)]
        name = "Lớp trưởng" if speaker == "loptruong" else "Trưởng phòng"
        screen.blit(FONT_BOLD.render(name, True, (34, 139, 34)), (diag_box.x + 30, diag_box.y + 20))
        screen.blit(FONT.render(display_text, True, BLACK), (diag_box.x + 30, diag_box.y + 70))
        img = loptruong_img if speaker == "loptruong" else truongphong_img
        screen.blit(img, img.get_rect(bottomright=(WIDTH - 80, diag_box.bottom + 20)))

    # --- TRẠNG THÁI CHỜ MỞ SỔ ---
    elif state == STATE_COUNT:
        pygame.draw.rect(screen, SHADOW, (log_btn.x+5, log_btn.y+5, 250, 60))
        pygame.draw.rect(screen, WHITE, log_btn); pygame.draw.rect(screen, BLACK, log_btn, 3)
        txt = font_pixel.render("SỔ ĐIỂM DANH", True, BLACK)
        screen.blit(txt, (log_btn.centerx - txt.get_width()//2, log_btn.centery - txt.get_height()//2))

    # --- TRẠNG THÁI NHẬP LIỆU & KIỂM TRA ---
    elif state == STATE_FORM:
        pygame.draw.rect(screen, SHADOW, (panel_rect.x+10, panel_rect.y+10, 450, 320))
        pygame.draw.rect(screen, GRAY_BG, panel_rect); pygame.draw.rect(screen, BLACK, panel_rect, 4)
        
        title = font_pixel.render("[ NHẬP QUÂN SỐ ]", True, BLACK)
        screen.blit(title, (panel_rect.centerx - title.get_width()//2, panel_rect.y + 20))
        
        # Ô nhập
        pygame.draw.rect(screen, GRAY_INPUT, (panel_rect.centerx - 75, panel_rect.y + 80, 150, 85))
        pygame.draw.rect(screen, BLACK, (panel_rect.centerx - 75, panel_rect.y + 80, 150, 85), 2)
        txt_val = FONT_INPUT.render(present_input, True, BLACK)
        screen.blit(txt_val, (panel_rect.centerx - txt_val.get_width()//2, panel_rect.y + 85))
        
        # Hiện lỗi nếu có
        if error_msg:
            err_surface = FONT.render(error_msg, True, RED_ERROR)
            screen.blit(
                err_surface,
                (panel_rect.centerx - err_surface.get_width()//2,
                panel_rect.y + 180)
            )

            # Khi hết thời gian lỗi → cho phép hiện hướng dẫn ESC
            if pygame.time.get_ticks() > error_timer:
                error_msg = ""
                show_esc_hint = True

        # Hiện hướng dẫn ESC (sau khi lỗi biến mất)
        elif show_esc_hint:
            esc_surface = FONT.render("ESC để thoát", True, (80, 80, 80))
            screen.blit(
                esc_surface,
                (panel_rect.centerx - esc_surface.get_width()//2,
                panel_rect.y + 180)
            )

        # Nút Chốt
        pygame.draw.rect(screen, SHADOW, (save_btn.x+4, save_btn.y+4, 200, 60))
        pygame.draw.rect(screen, WHITE, save_btn); pygame.draw.rect(screen, BLACK, save_btn, 3)
        screen.blit(font_pixel.render("CHỐT SỔ", True, BLACK), (save_btn.centerx - 45, save_btn.y + 15))

    # --- TRẠNG THÁI HOÀN THÀNH ---
    elif state == STATE_DONE:
        if not played_win_sound:
            if WIN_SND: WIN_SND.play()
            played_win_sound = True

        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA); overlay.fill((255, 255, 255, 140)); screen.blit(overlay, (0, 0))
        p_d = pygame.Rect(WIDTH//2 - 325, HEIGHT//2 - 150, 650, 300)
        pygame.draw.rect(screen, SHADOW, (p_d.x+10, p_d.y+10, 650, 300)); pygame.draw.rect(screen, GRAY_BG, p_d); pygame.draw.rect(screen, BLACK, p_d, 4)
        msg_t = font_title.render("MISSION COMPLETE", True, BLACK)
        screen.blit(msg_t, (WIDTH//2 - msg_t.get_width()//2, p_d.y + 60))
        msg_s = font_pixel.render(f"> Chúc mừng bạn đã hoàn thành nhiệm vụ! <", True, (0, 128, 0))
        screen.blit(msg_s, (WIDTH//2 - msg_s.get_width()//2, p_d.y + 130))
        
        pygame.draw.rect(screen, BLACK, (exit_btn.x+5, exit_btn.y+5, 200, 60)); pygame.draw.rect(screen, WHITE, exit_btn); pygame.draw.rect(screen, BLACK, exit_btn, 3)
        screen.blit(font_pixel.render("[ EXIT ]", True, BLACK), (exit_btn.centerx-40, exit_btn.centery-15))
    elif state == STATE_DONE and exit_btn.collidepoint(event.pos):
        pygame.mixer.music.stop()
        pygame.time.delay(150)
        pygame.quit()
        sys.exit()

    # ================== XỬ LÝ SỰ KIỆN ==================
    for event in pygame.event.get():
        if event.type == pygame.QUIT: pygame.quit(); sys.exit()
        
        if event.type == pygame.KEYDOWN:
            if state == STATE_DIALOG and event.key == pygame.K_RETURN:
                if text_counter < len(dialogues[dialog_index][1]): 
                    text_counter = len(dialogues[dialog_index][1])
                else:
                    dialog_index += 1; text_counter = last_char_count = 0
                    if dialog_index >= len(dialogues): state = STATE_COUNT
            
            if state == STATE_FORM:
                if event.unicode.isdigit():
                    if len(present_input) < 2: present_input += event.unicode
                elif event.key == pygame.K_BACKSPACE: 
                    present_input = present_input[:-1]
                elif event.key == pygame.K_RETURN: # Nhấn Enter để chốt luôn cho tiện
                    if present_input != "" and int(present_input) == num_actual: state = STATE_DONE
                    else: 
                        error_msg = "Yêu cầu thực hiện lại việc điểm danh quân số!"
                        error_timer = pygame.time.get_ticks() + 2000
                        present_input = ""
                        show_esc_hint = False
                if event.key == pygame.K_ESCAPE and show_esc_hint:
                # Reset trạng thái
                    present_input = ""
                    show_esc_hint = False
                    error_msg = ""
                    state = STATE_COUNT

        if event.type == pygame.MOUSEBUTTONDOWN:
            if POP_SND: POP_SND.play()
            
            if state == STATE_COUNT and log_btn.collidepoint(event.pos): 
                state = STATE_FORM
                
            elif state == STATE_FORM and save_btn.collidepoint(event.pos):
                if present_input == "":
                    error_msg = "Nhập số!"; error_timer = pygame.time.get_ticks() + 2000
                elif int(present_input) == num_actual:
                    state = STATE_DONE
                else:
                    error_msg = f"Yêu cầu thực hiện lại việc điểm danh quân số!."; error_timer = pygame.time.get_ticks() + 2000
                    present_input = ""
            
            elif state == STATE_DONE and exit_btn.collidepoint(event.pos):
                pygame.time.delay(150); pygame.quit(); sys.exit()
            if event.type == pygame.QUIT:
                pygame.mixer.music.stop()
                pygame.quit()
                sys.exit()
    pygame.display.flip()
    clock.tick(60)