import pygame
import sys
import random
import math

# ================= KHỞI TẠO =================

# Giảm buffer xuống 512 hoặc 256 để giảm delay âm thanh cực hạn
pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()

# ================= CHANNEL ÂM THANH =================
TYPE_CHANNEL = pygame.mixer.Channel(1)

# ================= CẤU HÌNH MÀN HÌNH =================
WIDTH, HEIGHT = 1200, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("QUÂN KHU 7 – NHIỆM VỤ NHỔ CỎ")
clock = pygame.time.Clock()

# ================= MÀU SẮC & FONT =================
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN_NAME = (34, 139, 34)
BLUE_NAME = (0, 0, 200)
GRAY_TEXT = (60, 60, 60)

font_guide = pygame.font.SysFont("Segoe UI", 22, bold=True)
font_speech = pygame.font.SysFont("Segoe UI", 26, bold=True)
font_mission = pygame.font.SysFont("Segoe UI", 60, bold=True)
font_sub_mission = pygame.font.SysFont("Segoe UI", 24, bold=True)

# ================= LOAD TÀI NGUYÊN =================
try:
    # Background & Nhân vật
    bg_img = pygame.transform.scale(pygame.image.load("C:/game/soil2.png.png"), (WIDTH, HEIGHT))
    
    # Nhân vật chính (Chỉnh size to theo ý bạn)
    player_img_raw = pygame.image.load("C:/game/girl.png.png")
    player_img = pygame.transform.scale(player_img_raw, (240, 280)) 
    player_icon = pygame.transform.scale(player_img_raw, (250, 250)) # Icon trong hộp thoại
    
    grass_img = pygame.image.load("C:/game/grass.png.png").convert_alpha()
    teacher_img = pygame.transform.scale(pygame.image.load("C:/game/bttg.png.png"), (250, 250))

    # Âm thanh
    pull_sound = pygame.mixer.Sound("C:/game/nhổ cỏ.mp3.mp3")
    pull_sound.set_volume(0.4)

    type_sound = pygame.mixer.Sound("D:/Downloads/type-writer-53735.mp3")
    type_sound.set_volume(1.5) # Giảm âm lượng thoại cho đỡ chói

    win_sound = pygame.mixer.Sound("D:/Downloads/success-340660.mp3")
    win_sound.set_volume(0.5)

except Exception as e:
    print(f"LỖI LOAD FILE: {e}")
    # Tạo surface giả để tránh crash game
    bg_img = pygame.Surface((WIDTH, HEIGHT)); bg_img.fill((100, 100, 100))
    player_img = pygame.Surface((240, 280)); player_img.fill((200, 0, 0))
    player_icon = pygame.Surface((150, 150))
    grass_img = pygame.Surface((40, 40)); grass_img.fill((0, 200, 0))
    teacher_img = pygame.Surface((250, 250))
    pull_sound = type_sound = win_sound = None

# ================= HỆ THỐNG HỘI THOẠI =================
dialogues = [
    {
        "name": "Chỉ huy", 
        "text": "Đồng chí Trưởng phòng! Nhìn xem cỏ đã mọc cao thế nào rồi?", 
        "img": teacher_img, 
        "color": GREEN_NAME
    },
    {
        "name": "Nhân vật", 
        "text": "Báo cáo Chỉ huy! Tôi sẽ xử lý ngay lập tức ạ!", 
        "img": player_icon, 
        "color": BLUE_NAME
    },
    {
        "name": "Chỉ huy", 
        "text": "Tốt! Phải dọn sạch trước khi trời tối. Bắt đầu đi!", 
        "img": teacher_img, 
        "color": GREEN_NAME
    }
]

current_dialogue_idx = 0
is_talking = True
current_text = ""
text_index = 0
char_delay = 0.015 # Tốc độ chữ chạy (nhanh hơn)
char_timer = 0

# ================= TRẠNG THÁI GAME =================
player_x, player_y = WIDTH // 2 - 120, HEIGHT - 380
player_speed = 380
PULL_RADIUS = 120 # Tầm nhổ cỏ
mission_complete = False
win_played = False

exit_btn_rect = pygame.Rect(WIDTH // 2 - 110, HEIGHT // 2 + 80, 220, 60)

# ================= LỚP CỎ =================
class Grass:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.scale = random.randint(120, 150)
        self.removing = False

    def update(self):
        if self.removing:
            self.scale -= 15
            return self.scale > 0
        return True

    def draw(self):
        w = int(60 * self.scale / 100)
        h = int(45 * self.scale / 100)
        img = pygame.transform.scale(grass_img, (w, h))
        screen.blit(img, (self.x, self.y - img.get_height()))

grass_list = [Grass(random.randint(100, 1100), random.randint(520, 750)) for _ in range(15)]

# ================= VÒNG LẶP CHÍNH =================
running = True
while running:
    dt = clock.tick(60)
    screen.blit(bg_img, (0, 0))

    # 1. XỬ LÝ SỰ KIỆN
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # Bấm ENTER để qua thoại
        if is_talking and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                full_txt = dialogues[current_dialogue_idx]["text"]
                if text_index < len(full_txt):
                    current_text = full_txt
                    text_index = len(full_txt)
                    TYPE_CHANNEL.stop()
                else:
                    current_dialogue_idx += 1
                    if current_dialogue_idx < len(dialogues):
                        current_text = ""
                        text_index = 0
                    else:
                        is_talking = False
                        TYPE_CHANNEL.stop()

        # Bấm chuột khi hoàn thành nhiệm vụ
        if mission_complete and event.type == pygame.MOUSEBUTTONDOWN:
            if exit_btn_rect.collidepoint(event.pos):
                running = False

    # 2. XỬ LÝ LOGIC CHỮ CHẠY
    if is_talking:
        data = dialogues[current_dialogue_idx]
        char_timer += dt / 1000
        if char_timer >= char_delay and text_index < len(data["text"]):
            char_timer = 0
            current_text += data["text"][text_index]
            text_index += 1
            if type_sound and not TYPE_CHANNEL.get_busy():
                TYPE_CHANNEL.play(type_sound, maxtime=120) # Âm thanh thoại ngắn, nhanh

    # 3. XỬ LÝ DI CHUYỂN & NHỔ CỎ
    if not is_talking and not mission_complete:
        keys = pygame.key.get_pressed()
        if keys[pygame.K_a] or keys[pygame.K_LEFT]: player_x -= player_speed * dt / 1000
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: player_x += player_speed * dt / 1000
        if keys[pygame.K_w] or keys[pygame.K_UP]: player_y -= player_speed * dt / 1000
        if keys[pygame.K_s] or keys[pygame.K_DOWN]: player_y += player_speed * dt / 1000

        if keys[pygame.K_SPACE]:
            # Tâm nhổ cỏ tại chân nhân vật
            p_pos = (player_x + 120, player_y + 260)
            for g in grass_list:
                if not g.removing and math.dist(p_pos, (g.x + 30, g.y)) < PULL_RADIUS:
                    g.removing = True
                    if pull_sound: pull_sound.play(maxtime=300)
                    break

    # 4. VẼ CÁC ĐỐI TƯỢNG
    grass_list = [g for g in grass_list if g.update()]
    for g in grass_list: g.draw()
    screen.blit(player_img, (player_x, player_y))

    # 5. GIAO DIỆN (UI)
    # --- Ô Hướng dẫn ---
    if not is_talking and not mission_complete:
        guide_box = pygame.Rect(30, 30, 350, 130)
        pygame.draw.rect(screen, WHITE, guide_box)
        pygame.draw.rect(screen, BLACK, guide_box, 3)
        screen.blit(font_guide.render("[ HƯỚNG DẪN ]", True, BLACK), (45, 40))
        screen.blit(font_guide.render("- Di chuyển: WASD / Mũi tên", True, GRAY_TEXT), (45, 80))
        screen.blit(font_guide.render("- Nhổ cỏ: SPACE", True, GRAY_TEXT), (45, 115))

    # --- Hộp thoại ---
    if is_talking:
        data = dialogues[current_dialogue_idx]
        box = pygame.Rect(70, HEIGHT - 200, 1050, 150)
        pygame.draw.rect(screen, WHITE, box)
        pygame.draw.rect(screen, BLACK, box, 3)
        screen.blit(font_speech.render(data["name"], True, data["color"]), (box.x + 20, box.y + 15))
        screen.blit(font_speech.render(current_text, True, BLACK), (box.x + 20, box.y + 65))
        screen.blit(data["img"], (box.right - 180, box.y - 80))
        # Gợi ý bấm Enter
        screen.blit(font_guide.render("Press ENTER", True, (200, 200, 200)), (box.right - 140, box.bottom - 35))

    # --- Mission Complete (Phong cách đổ bóng) ---
    # UI MISSION COMPLETE
    if not grass_list and not mission_complete:
        mission_complete = True
        if win_sound and not win_played:
            # Dừng tất cả âm thanh khác để ưu tiên âm thanh thắng cuộc
            pygame.mixer.stop() 
            # Phát ngay lập tức
            win_sound.play()
            win_played = True


    if mission_complete:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 100))
        screen.blit(overlay, (0, 0))

        # Bảng thông báo đổ bóng
        pygame.draw.rect(screen, BLACK, (WIDTH//2 - 445, HEIGHT//2 - 215, 900, 400)) # Bóng
        msg_box = pygame.Rect(WIDTH//2 - 450, HEIGHT//2 - 220, 900, 400)
        pygame.draw.rect(screen, WHITE, msg_box)
        pygame.draw.rect(screen, BLACK, msg_box, 4)

        # Chữ nội dung
        txt_m = font_mission.render("MISSION COMPLETE", True, BLACK)
        screen.blit(txt_m, txt_m.get_rect(center=(WIDTH//2, HEIGHT//2 - 80)))
        
        txt_s = font_sub_mission.render("> SÂN KÍ TÚC XÁ ĐÃ SẠCH BÓNG LÁ <", True, GRAY_TEXT)
        screen.blit(txt_s, txt_s.get_rect(center=(WIDTH//2, HEIGHT//2 - 10)))

        # Nút Exit đổ bóng
        pygame.draw.rect(screen, BLACK, (WIDTH//2 - 107, HEIGHT//2 + 83, 220, 60)) # Bóng nút
        pygame.draw.rect(screen, WHITE, exit_btn_rect)
        pygame.draw.rect(screen, BLACK, exit_btn_rect, 3)
        
        txt_e = font_guide.render("[ EXIT GAME ]", True, BLACK)
        screen.blit(txt_e, txt_e.get_rect(center=exit_btn_rect.center))

    pygame.display.flip()

pygame.quit()
sys.exit()