import pygame

# ================= KHỞI TẠO =================
pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
WIDTH, HEIGHT = 1150, 750
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("TACTICAL ANALYSIS SYSTEM")
clock = pygame.time.Clock()

# ================= MÀU SẮC & FONT =================
CYAN, GREEN, RED, WHITE, DARK, YELLOW = (0,255,255), (0,255,120), (220,20,20), (240,240,240), (10,15,20), (255,255,0)
font_m = pygame.font.SysFont("Segoe UI", 22, bold=True)
font_l = pygame.font.SysFont("Segoe UI", 36, bold=True)
font_num = pygame.font.SysFont("Consolas", 14, bold=True)

# ================= TÀI NGUYÊN =================
yard_bg = pygame.transform.scale(pygame.image.load("C:/game/yard.png.png"), (WIDTH, HEIGHT)).convert()
teacher_img = pygame.transform.scale(pygame.image.load("C:/game/bttg.png.png"), (280, 400)).convert_alpha()
leader_img = pygame.transform.scale(pygame.image.load("C:/game/lớp trưởng.png.png"), (280, 400)).convert_alpha()

click_sound = pygame.mixer.Sound("C:/game/click chọn.wav_1.wav")
correct_sound = pygame.mixer.Sound("C:/game/chọn đúng.wav_1.wav")
wrong_sound = pygame.mixer.Sound("C:/game/wrong.wav.mp3")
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
    ("THẦY GIANG", "Ưu tiên đơn vị có xạ thủ chậm nhất vẫn đạt tốc độ tốt."),
    ("THẦY GIANG", "Duy trì kỷ luật nội vụ đồng đều nhất."),
    ("THẦY GIANG", "Sở hữu cá nhân có kỷ lục đột phá nhất."),
    ("LỚP TRƯỞNG", "Rõ! Toàn đội bắt đầu truy xuất dữ liệu!")
]

# TÍNH TOÁN TỐC ĐỘ ĐỂ KHỚP ÂM THANH
total_chars = sum(len(s[1]) for s in story)
voice_duration = voice_talk.get_length() * 1000 # Chuyển sang miligiây
# Tốc độ ký tự = Tổng thời gian nhạc / Tổng số ký tự (đảm bảo nhạc hết là chữ hết)
CHAR_SPEED = (voice_duration / total_chars) * 0.8 # Nhân 0.8 để chữ chạy hơi nhanh hơn nhạc một chút cho dứt khoát

GUIDE_CONTENT = [
    "ĐÂY LÀ GAME MANG TÍNH CHẤT ĐỒNG ĐỘI.",
    "HÃY CÙNG NHAU QUAN SÁT VÀ PHÂN TÍCH CHỈ SỐ.",
    "CHỌN ĐÚNG 3 ĐƠN VỊ DỰA TRÊN CHỈ THỊ CỦA THẦY GIANG.",
    "LƯU Ý: SAI QUÁ 4 LẦN HỆ THỐNG SẼ TỰ ĐỘNG KHÓA (GAME OVER)!"
]

# ================= TRẠNG THÁI =================
scene = "STORY"; story_step = 0; start_time = 0
selected = set(); show_dash_guide = False
wrong_count = 0; voice_played = False

btn_hoithao = pygame.Rect(WIDTH//2 - 150, HEIGHT//2 - 40, 300, 80)
btn_confirm = pygame.Rect(WIDTH - 210, HEIGHT - 90, 170, 60)
btn_guide = pygame.Rect(30, 30, 220, 50)
exit_btn_rect = pygame.Rect(WIDTH//2 - 100, HEIGHT//2 + 60, 200, 50)
room_btns = [{"rect": pygame.Rect(WIDTH - 190, 120 + i*45, 140, 35), "name": f"PHÒNG {i+1}"} for i in range(9)]

def overlay(alpha):
    s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA); s.fill((0, 0, 0, alpha))
    screen.blit(s, (0,0))

def draw_styled_button(rect, text, base_col, text_col):
    pygame.draw.rect(screen, (20, 20, 20), (rect.x+4, rect.y+4, rect.width, rect.height), border_radius=12)
    pygame.draw.rect(screen, base_col, rect, border_radius=12)
    pygame.draw.rect(screen, WHITE, rect, 2, border_radius=12)
    txt_surf = font_m.render(text, True, text_col)
    screen.blit(txt_surf, (rect.centerx - txt_surf.get_width()//2, rect.centery - txt_surf.get_height()//2))

def draw_popup(title, lines, color=CYAN, show_exit=False):
    overlay(235)
    p_box = pygame.Rect(WIDTH//2-400, HEIGHT//2-180, 800, 360)
    pygame.draw.rect(screen, (15,20,30), p_box, border_radius=20)
    pygame.draw.rect(screen, color, p_box, 3, border_radius=20)
    title_surf = font_l.render(title, True, color)
    screen.blit(title_surf, (WIDTH//2 - title_surf.get_width()//2, p_box.y+30))
    for i, l in enumerate(lines):
        line_surf = font_m.render(l, True, WHITE)
        screen.blit(line_surf, (WIDTH//2 - line_surf.get_width()//2, p_box.y + 110 + i*45))
    if show_exit:
        draw_styled_button(exit_btn_rect, "THOÁT GAME", RED, WHITE)

# ================= VÒNG LẶP CHÍNH =================
running = True
while running:
    mx, my = pygame.mouse.get_pos()
    for e in pygame.event.get():
        if e.type == pygame.QUIT: running = False
        
        if scene == "STORY":
            if not voice_played: 
                voice_talk.play(); voice_played = True
                start_time = pygame.time.get_ticks()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE:
                if story_step < len(story) - 1:
                    story_step += 1
                    start_time = pygame.time.get_ticks()
                else:
                    voice_talk.stop(); scene = "MENU"
        
        elif scene == "MENU":
            if e.type == pygame.MOUSEBUTTONDOWN and btn_hoithao.collidepoint(mx, my):
                click_sound.play(); scene = "PRE_GUIDE"

        elif scene == "PRE_GUIDE":
            if e.type == pygame.MOUSEBUTTONDOWN: scene = "GAME"

        elif scene == "GAME":
            if e.type == pygame.MOUSEBUTTONDOWN:
                if btn_guide.collidepoint(mx, my): 
                    click_sound.play(); show_dash_guide = not show_dash_guide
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
                            wrong_sound.play(); wrong_count += 1
                            scene = "LOSE" if wrong_count < 4 else "GAMEOVER"
                else: show_dash_guide = False

        elif scene == "LOSE":
            if e.type == pygame.MOUSEBUTTONDOWN or (e.type == pygame.KEYDOWN and e.key == pygame.K_r):
                scene = "GAME"; selected.clear()
        
        elif scene in ["WIN", "GAMEOVER"]:
            if e.type == pygame.MOUSEBUTTONDOWN and exit_btn_rect.collidepoint(mx, my):
                running = False

    # RENDERING
    if scene == "STORY":
        screen.blit(yard_bg, (0,0)); overlay(140)
        speaker, text = story[story_step]
        img = teacher_img if speaker == "THẦY GIANG" else leader_img
        screen.blit(img, (100 if speaker == "THẦY GIANG" else WIDTH-380, HEIGHT-450))
        box = pygame.Rect(150, HEIGHT-200, WIDTH-300, 160)
        pygame.draw.rect(screen, (20,30,45), box, border_radius=15); pygame.draw.rect(screen, CYAN, box, 2, border_radius=15)
        screen.blit(font_m.render(f"{speaker}:", True, YELLOW if speaker == "THẦY GIANG" else GREEN), (box.x+30, box.y+25))
        
        elapsed = pygame.time.get_ticks() - start_time
        typing_idx = elapsed // CHAR_SPEED 
        visible = text[:int(typing_idx)]
        screen.blit(font_m.render(visible, True, WHITE), (box.x+50, box.y+70))
        
        # Nhạc tắt khi thoại hết
        if typing_idx >= len(text) and story_step == len(story)-1:
            voice_talk.stop()

        if typing_idx >= len(text):
            screen.blit(font_num.render("NHẤN SPACE ĐỂ TIẾP TỤC", True, CYAN), (box.right-220, box.bottom-35))

    elif scene == "MENU":
        screen.blit(yard_bg, (0,0)); overlay(150)
        draw_styled_button(btn_hoithao, "HỘI THAO", GREEN, DARK)
        title_surf = font_l.render("HỆ THỐNG QUẢN LÝ QUÂN SỰ", True, CYAN)
        screen.blit(title_surf, (WIDTH//2 - title_surf.get_width()//2, HEIGHT//2 - 150))

    elif scene == "PRE_GUIDE":
        screen.blit(yard_bg, (0,0))
        draw_popup("HƯỚNG DẪN CHƠI", GUIDE_CONTENT, GREEN)
        screen.blit(font_num.render("CLICK BẤT KỲ ĐỂ VÀO DASHBOARD", True, WHITE), (WIDTH//2-120, HEIGHT//2+140))

    elif scene == "GAME":
        screen.fill(DARK)
        chart_area = pygame.Rect(50, 100, 850, 500)
        pygame.draw.rect(screen, (25,30,40), chart_area, border_radius=15); pygame.draw.rect(screen, CYAN, chart_area, 1, border_radius=15)
        draw_styled_button(btn_guide, "HƯỚNG DẪN CHƠI", (50, 60, 100), WHITE)
        
        for i, r in enumerate(rooms):
            x = chart_area.x + 45 + i * 88
            for idx, (m, col) in enumerate([("gun", (0,150,255)), ("fold", GREEN), ("combo", (255,165,0))]):
                h = r[m] * 4; y_p = 560 - h
                pygame.draw.rect(screen, col, (x + idx*20, y_p, 16, h))
                val_txt = font_num.render(str(r[m]), True, WHITE)
                screen.blit(val_txt, (x + idx*20, y_p - 20))
            screen.blit(font_m.render(r["name"], True, CYAN), (x + 10, 570))
        
        for b in room_btns:
            sel = b["name"] in selected
            pygame.draw.rect(screen, GREEN if sel else (80,80,80), b["rect"], 2 if sel else 1, border_radius=5)
            t_s = font_m.render(b["name"], True, WHITE)
            screen.blit(t_s, (b["rect"].centerx - t_s.get_width()//2, b["rect"].centery - t_s.get_height()//2))
        if len(selected) == 3:
            draw_styled_button(btn_confirm, "XÁC NHẬN", GREEN, DARK)
        if show_dash_guide:
            draw_popup("HƯỚNG DẪN CHIẾN THUẬT", GUIDE_CONTENT, YELLOW)

    elif scene == "WIN":
        draw_popup("MISSION COMPLETE", ["CHÚC MỪNG LỚP TRƯỞNG!", "DỮ LIỆU ĐÃ ĐƯỢC TRUY XUẤT THÀNH CÔNG."], GREEN, True)

    elif scene == "LOSE":
        draw_popup("CẢNH BÁO SAI LẦM", [
            f"SAI LẦN {wrong_count}!", 
            "GỢI Ý: HÃY CHÚ Ý VÀO TIÊU CHÍ RIÊNG CỦA THẦY GIANG!",
            "HÃY CHỌN ĐÚNG 3 ĐƠN VỊ THEO CHỈ THỊ CỦA THẦY GIANG."
        ], RED)
        screen.blit(font_num.render("NHẤN [ R ] HOẶC CLICK ĐỂ THỬ LẠI", True, YELLOW), (WIDTH//2-130, HEIGHT//2+140))

    elif scene == "GAMEOVER":
        draw_popup("MISSION FAILED", ["HỆ THỐNG ĐÃ BỊ KHÓA.", "VUI LÒNG RỜI KHỎI PHÒNG THAM MƯU."], RED, True)

    pygame.display.flip(); clock.tick(60)
pygame.quit()