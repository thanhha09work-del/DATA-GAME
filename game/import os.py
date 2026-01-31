import os

folder_path = "C:/game/"

if os.path.exists(folder_path):
    print(f"Các file đang có trong {folder_path}:")
    files = os.listdir(folder_path)
    for f in files:
        # Chỉ hiện ảnh và âm thanh cho đỡ rối
        if f.endswith(('.png', '.jpg', '.jpeg', '.mp3', '.wav')):
            print(f" - {f}")
else:
    print("Thư mục này không tồn tại!")