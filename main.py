"""
╔══════════════════════════════════════════════════════════════════╗
║                         MAIN.PY                                  ║
║               Entry Point – Khởi Chạy Game Cờ Caro               ║
╚══════════════════════════════════════════════════════════════════╝

Cách chạy (từ BẤT KỲ thư mục nào):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    python main.py
    python caro_ai_project/main.py
    python path/to/caro_ai_project/main.py

Flow khởi động:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    1. Tự động thêm thư mục chứa main.py vào sys.path
       → Giải quyết lỗi "No module named ..." khi chạy từ xa
    2. In banner và thông tin đồ án
    3. Kiểm tra dependencies (Python version, Pygame)
    4. Import và khởi tạo GameManager
    5. Chạy game loop
    6. Xử lý exception và thoát sạch

Yêu cầu:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    Python  : 3.7+
    Pygame  : 2.0+   →   pip install pygame
"""

import sys
import os

# ══════════════════════════════════════════════════════════════════
# FIX ĐƯỜNG DẪN – PHẢI ĐẶT TRƯỚC MỌI IMPORT KHÁC
# ══════════════════════════════════════════════════════════════════

# Lấy thư mục chứa file main.py này (tuyệt đối, không phụ thuộc CWD)
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))

# Thêm vào đầu sys.path nếu chưa có
# → Python sẽ tìm constants.py, game_board.py, ... trong thư mục này
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

# Đổi working directory về thư mục project
# → os.path.exists("constants.py") hoạt động đúng ở mọi nơi
os.chdir(_THIS_DIR)


# ══════════════════════════════════════════════════════════════════
# BANNER VÀ THÔNG TIN ĐỒ ÁN
# ══════════════════════════════════════════════════════════════════

def print_banner():
    """
    In banner đồ án và hướng dẫn chơi ra console
    """
    print("""
╔═══════════════════════════════════════════════════════════════════╗
║                                                                   ║
║        ██████╗ █████╗ ██████╗  ██████╗                            ║
║       ██╔════╝██╔══██╗██╔══██╗██╔═══██╗                           ║
║       ██║     ███████║██████╔╝██║   ██║                           ║
║       ██║     ██╔══██║██╔══██╗██║   ██║                           ║
║       ╚██████╗██║  ██║██║  ██║╚██████╔╝                           ║
║        ╚═════╝╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝   AI                      ║
║                                                                   ║
║            CỜ CARO AI – ĐỒ ÁN TRÍ TUỆ NHÂN TẠO                   ║
║                                                                   ║
╚═══════════════════════════════════════════════════════════════════╝

┌───────────────────────────────────────────────────────────────────┐
│                      📚 THÔNG TIN ĐỒ ÁN                           │
├───────────────────────────────────────────────────────────────────┤
│  Môn học   : Trí Tuệ Nhân Tạo (Artificial Intelligence)          │
│  Đề tài    : Cờ Caro với Minimax + Alpha-Beta Pruning            │
│  Công nghệ : Python 3.x  |  Pygame  |  OOP                      │
│                                                                   │
│  Thuật toán AI:                                                   │
│    ✓ Minimax Algorithm        – Tìm nước đi tối ưu               │
│    ✓ Alpha-Beta Pruning       – Cắt tỉa tăng tốc Minimax         │
│    ✓ Heuristic Evaluation     – Đánh giá trạng thái bàn cờ       │
│    ✓ Game Tree Search         – Duyệt cây trò chơi               │
│    ✓ Threat Detection         – Phát hiện nước nguy hiểm         │
└───────────────────────────────────────────────────────────────────┘

┌───────────────────────────────────────────────────────────────────┐
│                       🎮 HƯỚNG DẪN CHƠI                           │
├───────────────────────────────────────────────────────────────────┤
│  Luật chơi:                                                       │
│    • Bạn chơi quân X (màu xanh dương)                            │
│    • AI chơi quân O (màu đen)                                    │
│    • Bạn đi TRƯỚC – Click vào ô trống để đặt quân                │
│    • Ai có 5 quân liên tiếp (ngang/dọc/chéo) trước → THẮNG      │
│    • Bàn đầy mà không ai thắng → HÒA                             │
│                                                                   │
│  Các nút điều khiển (panel bên phải):                            │
│    🆕 New Game    – Bắt đầu ván mới                               │
│    ⏮  Undo        – Hoàn tác 2 nước (bạn + AI)                   │
│    💡 Hint        – Gợi ý nước đi tốt (vòng tròn vàng)           │
│    🔄 Restart     – Khởi động lại ván hiện tại                   │
│    ⚙️  Difficulty  – Đổi độ khó: Easy → Medium → Hard → ...      │
│    🚪 Exit        – Thoát game                                    │
└───────────────────────────────────────────────────────────────────┘

┌───────────────────────────────────────────────────────────────────┐
│                        🤖 ĐỘ KHÓ AI                               │
├───────────────────────────────────────────────────────────────────┤
│  🟢 Easy   (depth=2) – AI nghĩ 2 bước, 30% random                │
│                         Thời gian: 0.1–0.5s  |  ~50-200 nodes   │
│                                                                   │
│  🟡 Medium (depth=3) – AI nghĩ 3 bước, chơi khá tốt              │
│                         Thời gian: 0.5–2s    |  ~500-2k nodes   │
│                                                                   │
│  🔴 Hard   (depth=4) – AI nghĩ 4 bước, rất khó thắng!            │
│                         Thời gian: 2–5s      |  ~5k-20k nodes   │
└───────────────────────────────────────────────────────────────────┘

┌───────────────────────────────────────────────────────────────────┐
│                    ⚙️  THÔNG SỐ KỸ THUẬT                          │
├───────────────────────────────────────────────────────────────────┤
│  Bàn cờ        : 15 × 15 (225 ô)                                 │
│  Thắng khi     : 5 quân liên tiếp                                │
│  Alpha-Beta    : Giảm ~90-95% nodes cần duyệt                   │
│                  O(b^d) → O(b^(d/2))                             │
│  Branching     : ~20-50 nước/node (tối ưu smart moves)          │
│  Heuristic     : 8 pattern types, trọng số riêng                │
└───────────────────────────────────────────────────────────────────┘
""")


# ══════════════════════════════════════════════════════════════════
# KIỂM TRA DEPENDENCIES
# ══════════════════════════════════════════════════════════════════

def check_dependencies() -> bool:
    """
    Kiểm tra môi trường trước khi chạy game

    Kiểm tra:
      1. Python version ≥ 3.7
      2. Pygame đã được cài đặt

    Returns:
        True  → OK, có thể chạy game
        False → Thiếu dependency
    """
    all_ok = True

    print("┌─────────────────────────────────────────────────────────┐")
    print("│              🔍 KIỂM TRA DEPENDENCIES                   │")
    print("├─────────────────────────────────────────────────────────┤")

    # ── Python version ───────────────────────────────────────────
    py     = sys.version_info
    py_str = f"Python {py.major}.{py.minor}.{py.micro}"

    if py.major < 3 or (py.major == 3 and py.minor < 7):
        print(f"│  ❌ {py_str}  –  Cần Python 3.7+           │")
        all_ok = False
    else:
        print(f"│  ✅ {py_str:<51}│")

    # ── Pygame ───────────────────────────────────────────────────
    try:
        import pygame
        pg_str = f"Pygame {pygame.version.ver}"
        print(f"│  ✅ {pg_str:<51}│")
    except ImportError:
        print("│  ❌ Pygame chưa được cài đặt!                          │")
        print("│                                                         │")
        print("│     Cài đặt bằng lệnh:                                  │")
        print("│       pip install pygame                                 │")
        print("│       pip3 install pygame                                │")
        all_ok = False

    # ── Kiểm tra các file project ────────────────────────────────
    required = [
        "constants.py", "game_board.py", "heuristic.py",
        "minimax.py",   "ai_player.py",  "game_ui.py",
        "game_manager.py"
    ]
    missing = [f for f in required if not os.path.exists(f)]

    if missing:
        print("│                                                         │")
        print("│  ❌ Thiếu các file sau:                                 │")
        for f in missing:
            print(f"│      • {f:<50}│")
        all_ok = False
    else:
        print("│  ✅ Tất cả file project đầy đủ                         │")

    print("└─────────────────────────────────────────────────────────┘")
    print()

    return all_ok


# ══════════════════════════════════════════════════════════════════
# HÀM MAIN
# ══════════════════════════════════════════════════════════════════

def main():
    """
    ★ ENTRY POINT – HÀM KHỞI ĐỘNG GAME ★

    Flow:
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
      1. In banner
      2. Kiểm tra dependencies
      3. Import GameManager
      4. Khởi tạo GameManager → Board + AI + UI
      5. Chạy game.run()
      6. Thoát sạch
    """

    # ── Bước 1: Banner ───────────────────────────────────────────
    print_banner()

    # ── Bước 2: Kiểm tra dependencies ───────────────────────────
    if not check_dependencies():
        print("❌ Vui lòng giải quyết các vấn đề trên rồi chạy lại.\n")
        sys.exit(1)

    # ── Bước 3: Import GameManager ───────────────────────────────
    # (sys.path đã được fix ở đầu file, import sẽ tìm đúng thư mục)
    try:
        from game_manager import GameManager
    except ImportError as e:
        print(f"❌ Lỗi import: {e}")
        print(f"   Thư mục project: {_THIS_DIR}")
        print(f"   sys.path[0]: {sys.path[0]}\n")
        sys.exit(1)

    # ── Bước 4 & 5: Khởi tạo và chạy game ───────────────────────
    try:
        print("┌─────────────────────────────────────────────────────────┐")
        print("│              🎮 ĐANG KHỞI ĐỘNG GAME...                  │")
        print("└─────────────────────────────────────────────────────────┘")
        print()

        game = GameManager()

        print("┌─────────────────────────────────────────────────────────┐")
        print("│  ✅ Sẵn sàng!  Click vào bàn cờ để bắt đầu.            │")
        print("└─────────────────────────────────────────────────────────┘")
        print()

        # Vòng lặp game chính
        game.run()

        # ── Bước 6: Thoát sạch ───────────────────────────────────
        print()
        print("╔═══════════════════════════════════════════════════════════╗")
        print("║      👋  Cảm ơn bạn đã chơi Cờ Caro AI!                  ║")
        print("║      🌟  Hy vọng bạn đã có trải nghiệm thú vị!            ║")
        print("╚═══════════════════════════════════════════════════════════╝")
        print()

    except KeyboardInterrupt:
        print("\n\n⚠️  Game bị ngắt (Ctrl+C). Tạm biệt!\n")
        sys.exit(0)

    except Exception as e:
        print()
        print("╔═══════════════════════════════════════════════════════════╗")
        print("║                    ❌ LỖI KHÔNG MONG MUỐN                 ║")
        print("╚═══════════════════════════════════════════════════════════╝")
        print(f"\nLỗi: {e}\n")
        print("Chi tiết:")
        print("─" * 60)
        import traceback
        traceback.print_exc()
        print("─" * 60)
        print("\n💡 Gợi ý:")
        print("  1. Kiểm tra Pygame: pip install --upgrade pygame")
        print("  2. Kiểm tra tất cả file .py trong cùng thư mục")
        print("  3. Xem chi tiết lỗi ở trên\n")
        sys.exit(1)


# ══════════════════════════════════════════════════════════════════
# ENTRY POINT
# ══════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    main()