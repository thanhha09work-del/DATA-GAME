import pygame
import sys
import random
import math

# ================== AUDIO LOW LATENCY ==================
pygame.mixer.pre_init(
    frequency=44100,
    size=-16,
    channels=2,
    buffer=256
)
pygame.init()
pygame.mixer.init()

# ================== AUDIO CHANNEL ==================
TYPE_CHANNEL = pygame.mixer.Channel(1)
SWEEP_CHANNEL = pygame.mixer.Channel(2)

# ================== CỬA SỔ ==================
WIDTH, HEIGHT = 1200, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Quét lá quân khu - Final Edition")
clock = pygame.time.Clock()

# ================== MÀU ==================
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
SHADOW = (40, 40, 40)

# ================== FONT ==================
font_title = pygame.font.SysFont("segoe ui", 45, bold=True)
font_name = pygame.font.SysFont("segoe ui", 28, bold=True)
font_pixel = pygame.font.SysFont("segoe ui", 22, bold=True)
font_hud = pygame.font.SysFont("Segoe UI", 30, bold=True)
font_exit = pygame.font.SysFont("Segoe UI", 16, bold=True)
# ================== BACKGROUND MUSIC ==================
BG_MUSIC_PATH = "/Users/thanhha/Documents/data soldier.../start bg.mp3"

try:
    pygame.mixer.music.load(BG_MUSIC_PATH)
    pygame.mixer.music.set_volume(0.4)
    pygame.mixer.music.play(-1)   # loop vô hạn
    print("🎵 Background music started")
except Exception as e:
    print("❌ Không load được nhạc nền:", e)
# ================== LOAD ASSETS ==================
def load_assets():
    try:
        bg = pygame.image.load("/Users/thanhha/Documents/data soldier.../đồ họa/sân.png").convert()
        bg = pygame.transform.scale(bg, (WIDTH, HEIGHT))
        player = pygame.image.load("/Users/thanhha/Documents/data soldier.../đồ họa/nhân2.png").convert_alpha()
        player = pygame.transform.scale(player, (160, 260))
        leaf = pygame.image.load("/Users/thanhha/Documents/data soldier.../đồ họa/lá.png").convert_alpha()
        leaf = pygame.transform.scale(leaf, (45, 45))
        
        chihuy_img = pygame.image.load("/Users/thanhha/Documents/data soldier.../đồ họa/bttg.png").convert_alpha()
        chihuy_img = pygame.transform.scale(chihuy_img, (180, 260))
        truongphong_img = pygame.image.load("/Users/thanhha/Documents/data soldier.../đồ họa/nhan.png").convert_alpha() 
        truongphong_img = pygame.transform.scale(truongphong_img, (180, 260))

        sweep_s = pygame.mixer.Sound("/Users/thanhha/Documents/data soldier.../sweep.mp3")
        sweep_s.set_volume(0.55)
        win_s = pygame.mixer.Sound("/Users/thanhha/Documents/data soldier.../chọn đúng.wav.wav")
        win_s.set_volume(0.05)
        type_s = pygame.mixer.Sound("/Users/thanhha/Documents/data soldier.../thoại chạy.wav")
        type_s.set_volume(0.8)
    except:
        bg = pygame.Surface((WIDTH, HEIGHT)); bg.fill((60, 120, 60))
        player = pygame.Surface((160, 250)); player.fill((0, 0, 255))
        leaf = pygame.Surface((45, 45)); leaf.fill((200, 200, 0))
        chihuy_img = truongphong_img = pygame.Surface((180, 220)); chihuy_img.fill((180, 180, 180))
        sweep_s = win_s = type_s = None
    return bg, player, leaf, chihuy_img, truongphong_img, sweep_s, win_s, type_s

BG_IMG, PLAYER_IMG, LEAF_IMG, CH_IMG, TP_IMG, sweep_snd, win_snd, TYPE_SND = load_assets()

# ================== STATE & DATA ==================
STATE_DIALOG, STATE_PLAYING, STATE_DONE = 0, 1, 2
state = STATE_DIALOG

player_x, player_y = 520, 450
speed = 7
facing_right = True
leaves = [{"x": random.randint(100, 1000), "y": random.randint(520, 750), "alive": True, "shake": 0} for _ in range(20)]

dialogues = [
    ("chihuy", "Đồng chí Trưởng phòng! "),
    ("truongphong", "Có!"),
    ("chihuy", "Sân kí túc xá đang rất nhiều lá. Đồng chí triển khai dọn dẹp ngay!"),
    ("truongphong", "Rõ! Cả đội chú ý, bắt đầu thực hiện nhiệm vụ!")
]
dialog_index = 0
text_counter = 0.0
last_char = 0
typing_speed = 0.2

guide_rect = pygame.Rect(30, 30, 350, 120)
ok_btn_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + 50, 150, 60)
played_win_sound = False
running = True

# ================== MAIN LOOP ==================
while running:
    dt = clock.tick(60) / 1000
    screen.blit(BG_IMG, (0, 0))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE: running = False
            if state == STATE_DIALOG and event.key in (pygame.K_SPACE, pygame.K_RETURN):
                _, full_text = dialogues[dialog_index]
                if text_counter < len(full_text):
                    text_counter = len(full_text)
                else:
                    dialog_index += 1
                    text_counter, last_char = 0.0, 0
                    if dialog_index >= len(dialogues): state = STATE_PLAYING
            if state == STATE_PLAYING and event.key == pygame.K_SPACE:
                if sweep_snd and not SWEEP_CHANNEL.get_busy():
                    SWEEP_CHANNEL.play(sweep_snd, maxtime=500)
        if event.type == pygame.MOUSEBUTTONDOWN and state == STATE_DONE:
            if ok_btn_rect.collidepoint(event.pos): running = False

    # 2. LOGIC
    if state == STATE_DIALOG:
        _, full_text = dialogues[dialog_index]
        if text_counter < len(full_text):
            text_counter += typing_speed
            if int(text_counter) > last_char:
                if TYPE_SND: TYPE_SND.play(maxtime=300)
                last_char = int(text_counter)
    elif state == STATE_PLAYING:
        keys = pygame.key.get_pressed()
        if keys[pygame.K_a] or keys[pygame.K_LEFT]: player_x -= speed; facing_right = False
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: player_x += speed; facing_right = True
        if keys[pygame.K_w] or keys[pygame.K_UP]: player_y -= speed
        if keys[pygame.K_s] or keys[pygame.K_DOWN]: player_y += speed
        player_x = max(0, min(WIDTH - 160, player_x))
        player_y = max(380, min(HEIGHT - 250, player_y))
        if keys[pygame.K_SPACE]:
            for leaf in leaves:
                if leaf["alive"] and math.hypot(player_x + 80 - leaf["x"], player_y + 180 - leaf["y"]) < 140:
                    leaf["shake"] = 0.15
        for leaf in leaves:
            if leaf["shake"] > 0:
                leaf["shake"] -= dt
                if leaf["shake"] <= 0: leaf["alive"] = False
        if all(not l["alive"] for l in leaves):
            state = STATE_DONE
            if win_snd and not played_win_sound:
                pygame.mixer.music.stop()   # 🔥 tắt nhạc nền
                win_snd.play()
                played_win_sound = True

    # 3. RENDER (Z-ORDER)
    if state != STATE_DONE:
        for leaf in leaves:
            if leaf["alive"]:
                off = random.randint(-2, 2) if leaf["shake"] > 0 else 0
                screen.blit(LEAF_IMG, (leaf["x"] + off, leaf["y"]))
        img_p = PLAYER_IMG if facing_right else pygame.transform.flip(PLAYER_IMG, True, False)
        screen.blit(img_p, (player_x, player_y))

    if state == STATE_PLAYING:
        pygame.draw.rect(screen, WHITE, guide_rect)
        pygame.draw.rect(screen, BLACK, guide_rect, 3)
        screen.blit(font_pixel.render("[ HƯỚNG DẪN ]", True, BLACK), (guide_rect.x + 15, guide_rect.y + 15))
        screen.blit(font_pixel.render("- Di chuyển: WASD / Mũi tên", True, (60, 60, 60)), (guide_rect.x + 15, guide_rect.y + 50))
        screen.blit(font_pixel.render("- Quét lá: SPACE", True, (60, 60, 60)), (guide_rect.x + 15, guide_rect.y + 80))
        remain = sum(1 for l in leaves if l["alive"])
        screen.blit(font_hud.render(f"Lá còn lại: {remain}", True, WHITE), (WIDTH - 220, 30))

    if state == STATE_DIALOG:
        box = pygame.Rect(100, HEIGHT - 200, WIDTH - 200, 150)
        pygame.draw.rect(screen, SHADOW, (box.x + 5, box.y + 5, box.width, box.height))
        pygame.draw.rect(screen, WHITE, box); pygame.draw.rect(screen, BLACK, box, 3)
        speaker, full_text = dialogues[dialog_index]
        display_text = full_text[:int(text_counter)]
        name_str, name_col, ava_img = ("Chỉ huy", (34, 139, 34), CH_IMG) if speaker == "chihuy" else ("Trưởng phòng", (0, 102, 204), TP_IMG)
        screen.blit(font_name.render(name_str, True, name_col), (box.x + 30, box.y + 20))
        screen.blit(font_pixel.render(display_text, True, BLACK), (box.x + 30, box.y + 70))
        screen.blit(ava_img, ava_img.get_rect(bottomright=(WIDTH - 120, box.bottom + 10)))

    if state == STATE_DONE:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((255, 255, 255, 160))
        screen.blit(overlay, (0, 0))
        px, py, pw, ph = WIDTH // 2 - 320, HEIGHT // 2 - 160, 640, 300
        # ĐỔ BÓNG CHO MISSION COMPLETE
        pygame.draw.rect(screen, SHADOW, (px + 10, py + 10, pw, ph))
        pygame.draw.rect(screen, WHITE, (px, py, pw, ph))
        pygame.draw.rect(screen, BLACK, (px, py, pw, ph), 4)
        t = font_title.render("MISSION COMPLETE", True, BLACK)
        s = font_pixel.render("> SÂN KÍ TÚC XÁ ĐÃ SẠCH BÓNG LÁ <", True, (80, 80, 80))
        screen.blit(t, (WIDTH // 2 - t.get_width() // 2, py + 60))
        screen.blit(s, (WIDTH // 2 - s.get_width() // 2, py + 120))
        # Nút Exit cũng đổ bóng nhẹ
        pygame.draw.rect(screen, SHADOW, (ok_btn_rect.x + 4, ok_btn_rect.y + 10, ok_btn_rect.width, ok_btn_rect.height))
        pygame.draw.rect(screen, WHITE, ok_btn_rect); pygame.draw.rect(screen, BLACK, ok_btn_rect, 3)
        btn_txt = font_exit.render(" [ EXIT GAME ] ", True, BLACK)
        screen.blit(btn_txt, (ok_btn_rect.centerx - btn_txt.get_width()//2, ok_btn_rect.centery - btn_txt.get_height()//2))

    pygame.display.flip()

pygame.quit()
sys.exit()