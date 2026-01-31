import pygame

# ================= KHỞI TẠO TỐI ƯU ÂM THANH =================
pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
WIDTH, HEIGHT = 1150, 750
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("TACTICAL ANALYSIS SYSTEM")
clock = pygame.time.Clock()

# ================= MÀU SẮC & FONT =================
CYAN, GREEN, RED, WHITE, DARK, YELLOW = (0,255,255), (34, 139, 34), (220,20,20), (240,240,240), (10,15,20), (255,255,0)
BLUE_CHART, ORANGE_CHART = (0,150,255), (255,165,0)

font_m = pygame.font.SysFont("Segoe UI", 22, bold=True) 
font_l = pygame.font.SysFont("Segoe UI", 45, bold=True) 
font_guide_big = pygame.font.SysFont("Segoe UI", 26, bold=True) 
font_num = pygame.font.SysFont("Segoe UI", 18, bold=True) 
font_title = pygame.font.SysFont("Segoe UI", 45, bold=True) 
font_pixel = pygame.font.SysFont("Segoe UI", 22, bold=True) 

# ================= TÀI NGUYÊN =================
yard_bg = pygame.transform.scale(pygame.image.load("C:/game/yard.png.png"), (WIDTH, HEIGHT)).convert()
teacher_img = pygame.transform.scale(pygame.image.load("C:/game/bttg.png.png"), (280, 400)).convert_alpha()
leader_img = pygame.transform.scale(pygame.image.load("C:/game/lớp trưởng.png.png"), (280, 400)).convert_alpha()

click_sound = pygame.mixer.Sound("C:/game/click chọn.wav_1.wav")
correct_sound = pygame.mixer.Sound("C:/game/chọn đúng.wav_1.wav")
wrong_sound = pygame.mixer.Sound("C:/game/wrong.wav_1.mp3") # File đã được bạn sửa
voice_talk = pygame.mixer.Sound("C:/game/thoại.wav.wav")

# ================= DỮ LIỆU =================
rooms = [
    {"name": "P1", "gun": 62, "fold": 55, "combo": 78}, {"name": "P2", "gun": 58, "fold": 52, "combo": 70},
    {"name": "P3", "gun": 65, "fold": 60, "combo": 80}, {"name": "P4", "gun": 55, "fold": 50, "combo": 68},
    {"name": "P5", "gun": 60, "fold": 57, "combo": 75}, {"name": "P6", "gun": 59, "fold": 54, "combo": 74},
    {"name": "P7", "gun": 57, "fold": 53, "combo": 69}, {"name": "P8", "gun": 63, "fold": 58, "combo": 82},
    {"name": "P9", "gun": 56, "fold": 51, "combo": 71}
]
ANSWER = {"PHÒNG 4", "PHÒNG 9", "PHÒNG 7"}

story = [
    ("Thầy Giang", "Ưu tiên đơn vị có xạ thủ chậm nhất vẫn đạt tốc độ tốt."),
    ("Thầy Giang", "Duy trì kỷ luật nội vụ đồng đều nhất."),
    ("Thầy Giang", "Sở hữu cá nhân có kỷ lục 3 môn phối hợp đột phá nhất."),
    ("Lớp trưởng", "Rõ! Toàn đội bắt đầu truy xuất dữ liệu!")
]

total_chars = sum(len(s[1]) for s in story)
voice_len = voice_talk.get_length()
CHAR_SPEED = ((voice_len - 9.0) * 1000) / total_chars 

GUIDE_CONTENT = [
    "CHÚ Ý: VUI LÒNG ĐỌC KỸ CÁC NỘI DUNG SAU:",
    "1. ĐÂY LÀ GAME MANG TÍNH CHẤT ĐỒNG ĐỘI.",
    "2. CHỌN ĐÚNG 3 ĐƠN VỊ DỰA TRÊN CHỈ THỊ THẦY GIANG.",
    "3. SAI QUÁ 4 LẦN HỆ THỐNG SẼ TỰ ĐỘNG KHÓA!",
    "HÃY QUAN SÁC CÁC CỘT CHỈ SỐ TRÊN DASHBOARD."
]

# ================= TRẠNG THÁI =================
scene = "STORY"; selected = set(); show_dash_guide = False
wrong_count = 0; voice_played = False; start_time = 0

btn_hoithao = pygame.Rect(WIDTH//2 - 150, HEIGHT//2 - 40, 300, 80)
btn_confirm = pygame.Rect(WIDTH - 210, HEIGHT - 90, 170, 60)
btn_guide = pygame.Rect(30, 25, 280, 70) 
ok_btn_rect = pygame.Rect(WIDTH//2 - 100, HEIGHT//2 + 65, 200, 50) 
room_btns = [{"rect": pygame.Rect(WIDTH - 190, 120 + i*45, 140, 35), "name": f"PHÒNG {i+1}"} for i in range(9)]

# ================= HÀM VẼ =================
def overlay_rect(alpha, color=(0,0,0)):
    s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA); s.fill((*color, alpha))
    screen.blit(s, (0,0))

def draw_legend():
    leg_box = pygame.Rect(30, HEIGHT - 130, 320, 110)
    pygame.draw.rect(screen, (20,30,40), leg_box, border_radius=10)
    pygame.draw.rect(screen, CYAN, leg_box, 1, border_radius=10)
    items = [("Xanh dương: Súng", BLUE_CHART), ("Xanh lá: Nội vụ", GREEN), ("Cam: 3 môn phối hợp", ORANGE_CHART)]
    for i, (txt, col) in enumerate(items):
        pygame.draw.rect(screen, col, (leg_box.x+15, leg_box.y+15 + i*30, 18, 18))
        screen.blit(font_num.render(txt, True, WHITE), (leg_box.x+45, leg_box.y+12 + i*30))

def draw_nice_popup(title, lines, color=CYAN):
    overlay_rect(220)
    p_box = pygame.Rect(WIDTH//2-400, HEIGHT//2-220, 800, 440)
    pygame.draw.rect(screen, (10,15,25), p_box, border_radius=20)
    pygame.draw.rect(screen, color, p_box, 4, border_radius=20)
    t_surf = font_l.render(title, True, color)
    screen.blit(t_surf, (WIDTH//2 - t_surf.get_width()//2, p_box.y+40))
    for i, l in enumerate(lines):
        ln = font_m.render(l, True, WHITE)
        screen.blit(ln, (WIDTH//2 - ln.get_width()//2, p_box.y + 130 + i*55))

def draw_dashboard():
    screen.fill(DARK)
    chart_area = pygame.Rect(50, 110, 850, 490)
    pygame.draw.rect(screen, (25,30,40), chart_area, border_radius=15)
    pygame.draw.rect(screen, CYAN, chart_area, 1, border_radius=15)
    
    pygame.draw.rect(screen, (50,60,100), btn_guide, border_radius=10)
    pygame.draw.rect(screen, WHITE, btn_guide, 2, border_radius=10)
    gt_txt = font_guide_big.render("HƯỚNG DẪN", True, WHITE)
    screen.blit(gt_txt, (btn_guide.centerx - gt_txt.get_width()//2, btn_guide.centery - gt_txt.get_height()//2))

    draw_legend()

    for i, r in enumerate(rooms):
        x = chart_area.x + 45 + i * 88
        for idx, (m, col) in enumerate([("gun", BLUE_CHART), ("fold", GREEN), ("combo", ORANGE_CHART)]):
            h = r[m] * 4; y_p = 560 - h
            pygame.draw.rect(screen, col, (x + idx*20, y_p, 16, h))
            val_txt = font_num.render(str(r[m]), True, WHITE)
            screen.blit(val_txt, (x + idx*20, y_p - 25))
        screen.blit(font_m.render(r["name"], True, CYAN), (x + 10, 570))
    
    for b in room_btns:
        sel = b["name"] in selected
        pygame.draw.rect(screen, GREEN if sel else (80,80,80), b["rect"], 2 if sel else 1, border_radius=5)
        t_s = font_m.render(b["name"], True, WHITE)
        screen.blit(t_s, (b["rect"].centerx - t_s.get_width()//2, b["rect"].centery - t_s.get_height()//2))
    
    if len(selected) == 3:
        pygame.draw.rect(screen, GREEN, btn_confirm, border_radius=12)
        ct = font_m.render("XÁC NHẬN", True, WHITE)
        screen.blit(ct, (btn_confirm.centerx-ct.get_width()//2, btn_confirm.centery-ct.get_height()//2))

# ================= VÒNG LẶP CHÍNH =================
running = True
while running:
    mx, my = pygame.mouse.get_pos()
    for e in pygame.event.get():
        if e.type == pygame.QUIT: running = False
        
        if e.type == pygame.KEYDOWN and scene == "LOSE" and e.key == pygame.K_r:
            click_sound.play(); scene = "GAME"; selected.clear(); wrong_sound.stop()

        if e.type == pygame.MOUSEBUTTONDOWN:
            if scene == "MENU" and btn_hoithao.collidepoint(mx, my):
                click_sound.play(); scene = "PRE_GUIDE"
            elif scene == "PRE_GUIDE": scene = "GAME"
            elif scene == "GAME":
                if btn_guide.collidepoint(mx, my): 
                    click_sound.play(); show_dash_guide = True
                elif not show_dash_guide:
                    for b in room_btns:
                        if b["rect"].collidepoint(mx, my):
                            click_sound.play()
                            if b["name"] in selected: selected.remove(b["name"])
                            elif len(selected) < 3: selected.add(b["name"])
                    
                    if len(selected) == 3 and btn_confirm.collidepoint(mx, my):
                        if selected == ANSWER: 
                            correct_sound.play(); scene = "WIN"
                        else: 
                            # FILE ĐÃ CẮT: Dùng Sound play trực tiếp là nhanh nhất
                            wrong_sound.play()
                            wrong_count += 1
                            scene = "LOSE"
                else: show_dash_guide = False
            elif scene == "LOSE": 
                if wrong_count >= 4: scene = "GAMEOVER"
                else: scene = "GAME"; selected.clear(); wrong_sound.stop()
            elif scene in ["WIN", "GAMEOVER"] and ok_btn_rect.collidepoint(mx, my):
                running = False

    if scene == "STORY":
        screen.blit(yard_bg, (0,0)); overlay_rect(120)
        if not voice_played: voice_talk.play(); voice_played = True; start_time = pygame.time.get_ticks()
        elapsed = pygame.time.get_ticks() - start_time
        total_typed = elapsed / CHAR_SPEED
        acc = 0; found = False
        for i, (spk, txt) in enumerate(story):
            if total_typed <= acc + len(txt):
                box_w, box_h = 900, 160; box_x, box_y = (WIDTH - box_w) // 2, HEIGHT - 200
                pygame.draw.rect(screen, WHITE, (box_x, box_y, box_w, box_h))
                pygame.draw.rect(screen, (0, 0, 0), (box_x, box_y, box_w, box_h), 3)
                name_surf = font_m.render(spk, True, GREEN); screen.blit(name_surf, (box_x + 30, box_y + 25))
                content_surf = font_m.render(txt[:int(total_typed - acc)], True, (80, 80, 80)); screen.blit(content_surf, (box_x + 30, box_y + 75))
                img = teacher_img if spk == "Thầy Giang" else leader_img
                screen.blit(pygame.transform.scale(img, (140, 180)), (box_x + box_w - 130, box_y - 25))
                found = True; break
            acc += len(txt)
        if not found: voice_talk.stop(); scene = "MENU"

    elif scene == "MENU":
        screen.blit(yard_bg, (0,0)); overlay_rect(150)
        pygame.draw.rect(screen, GREEN, btn_hoithao, border_radius=12); pygame.draw.rect(screen, WHITE, btn_hoithao, 2, border_radius=12)
        screen.blit(font_m.render("HỘI THAO", True, WHITE), (btn_hoithao.centerx-50, btn_hoithao.centery-15))
        title = font_l.render("HỆ THỐNG QUẢN LÝ QUÂN SỰ", True, CYAN); screen.blit(title, (WIDTH//2 - title.get_width()//2, 200))

    elif scene == "PRE_GUIDE":
        screen.blit(yard_bg, (0,0)); draw_nice_popup("HƯỚNG DẪN CHIẾN THUẬT", GUIDE_CONTENT, GREEN)

    elif scene == "GAME":
        draw_dashboard()
        if show_dash_guide: draw_nice_popup("HƯỚNG DẪN CHIẾN THUẬT", GUIDE_CONTENT, YELLOW)

    elif scene == "WIN":
        draw_dashboard(); overlay_rect(180, (20, 40, 60))
        px, py, pw, ph = WIDTH//2-320, HEIGHT//2-180, 640, 320
        pygame.draw.rect(screen, (240, 240, 240), (px, py, pw, ph))
        pygame.draw.rect(screen, (0, 0, 0), (px, py, pw, ph), 4)
        msg_t = font_title.render("MISSION COMPLETE", True, (0, 0, 0))
        msg_s = font_pixel.render("> TRUY XUẤT DỮ LIỆU THÀNH CÔNG <", True, (80, 80, 80))
        screen.blit(msg_t, (WIDTH//2 - msg_t.get_width()//2, py + 60)); screen.blit(msg_s, (WIDTH//2 - msg_s.get_width()//2, py + 130))
        pygame.draw.rect(screen, (0, 0, 0), (ok_btn_rect.x + 4, ok_btn_rect.y + 4, ok_btn_rect.width, ok_btn_rect.height))
        pygame.draw.rect(screen, (255, 255, 255), ok_btn_rect); pygame.draw.rect(screen, (0, 0, 0), ok_btn_rect, 2)
        btn_txt = font_pixel.render("[ EXIT GAME ]", True, (0, 0, 0))
        screen.blit(btn_txt, (ok_btn_rect.centerx - btn_txt.get_width()//2, ok_btn_rect.centery - btn_txt.get_height()//2))

    elif scene == "LOSE":
        draw_dashboard()
        lose_lines = [f"SAI LẦN {wrong_count}!", "HÃY PHÂN TÍCH LẠI CHỈ SỐ CÁC CỘT.", "ĐỌC KỸ HƯỚNG DẪN CHƠI LẠI MỘT LẦN NỮA.", "NHẤN PHÍM [R] ĐỂ THỬ LẠI NHANH."]
        draw_nice_popup("CẢNH BÁO SAI LẦM", lose_lines, RED)
        
    elif scene == "GAMEOVER":
        overlay_rect(255, (0,0,0)); txt = font_l.render("MISSION FAILED - SYSTEM LOCKED", True, RED); screen.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT//2 - 50))
        pygame.draw.rect(screen, WHITE, ok_btn_rect, border_radius=10); bt = font_m.render("THOÁT", True, DARK); screen.blit(bt, (ok_btn_rect.centerx-bt.get_width()//2, ok_btn_rect.centery-bt.get_height()//2))

    pygame.display.flip(); clock.tick(60)
pygame.quit()