# ĐỒ ÁN: CỜ CARO AI với MINIMAX + ALPHA-BETA PRUNING

**Môn học:** Trí Tuệ Nhân Tạo
**Công nghệ:** Python 3.x · Pygame · Lập trình hướng đối tượng (OOP)

---

## 1. GIỚI THIỆU

Chương trình chơi cờ caro (Gomoku) giữa **người (X)** và **máy (O)**. Máy
sử dụng thuật toán **Minimax kết hợp Alpha-Beta Pruning** để tự suy luận và
chọn nước đi tối ưu. Người chơi thắng khi có **5 quân liên tiếp** theo hàng
ngang, hàng dọc hoặc đường chéo.

---

## 2. HƯỚNG DẪN CÀI ĐẶT & CHẠY

### Yêu cầu

- Python 3.7 trở lên
- Thư viện Pygame

### Cài đặt

```bash
pip install pygame
```

### Chạy game

```bash
python main.py
```

---

## 3. CÁCH CHƠI

- Bạn là quân **X** (màu xanh), đi trước. Click vào ô trống để đặt quân.
- Máy là quân **O** (màu đen), tự động đi sau.
- Ai có **5 quân liên tiếp** trước thì thắng — 5 quân thắng sẽ được
  **tô sáng màu vàng**.

### Các nút chức năng

| Nút            | Chức năng                 |
| -------------- | ------------------------- |
| **New Game**   | Bắt đầu ván mới           |
| **Difficulty** | Đổi độ khó: Easy <-> Hard |
| **Exit**       | Thoát game                |

### Độ khó AI

| Độ khó   | Độ sâu Minimax | Đặc điểm                                 |
| -------- | -------------- | ---------------------------------------- |
| **Easy** | 2              | Nhìn trước 2 nước, đôi khi đi ngẫu nhiên |
| **Hard** | 3              | Nhìn trước 3 nước, chơi chặt chẽ         |

---

## 4. KIẾN TRÚC CHƯƠNG TRÌNH (OOP)

Chương trình chia thành các class theo mô hình MVC:

```
            main.py  (Entry point)
                |
          GameManager  (Controller - dieu phoi)
         /      |       \
  GameBoard   AIPlayer   GameUI
  (Model)        |        (View)
              MinimaxAI
                 |
          HeuristicEvaluator
```

| File              | Class                | Vai trò                                  |
| ----------------- | -------------------- | ---------------------------------------- |
| `constants.py`    | ---                  | Hằng số: kích thước, màu, điểm heuristic |
| `game_board.py`   | `GameBoard`          | Logic bàn cờ: đặt quân, kiểm tra thắng   |
| `heuristic.py`    | `HeuristicEvaluator` | Hàm đánh giá trạng thái bàn cờ           |
| `minimax.py`      | `MinimaxAI`          | Thuật toán Minimax + Alpha-Beta          |
| `ai_player.py`    | `AIPlayer`           | Điều khiển AI, quản lý độ khó            |
| `game_ui.py`      | `GameUI`             | Giao diện Pygame                         |
| `game_manager.py` | `GameManager`        | Điều phối luồng game                     |
| `main.py`         | ---                  | Khởi chạy chương trình                   |

---

## 5. THUẬT TOÁN MINIMAX

Minimax là thuật toán tìm kiếm đối kháng. Cây trò chơi gồm hai loại nút:

- **MAX node** (lượt AI): chọn nước có **điểm cao nhất**.
- **MIN node** (lượt người): giả định người chơi tối ưu, chọn nước có
  **điểm thấp nhất** cho AI.

AI duyệt cây xuống độ sâu `depth`, dùng hàm Heuristic đánh giá ở nút lá, rồi
truyền điểm ngược lên gốc để chọn nước đi tốt nhất.

### Pseudocode

```
function MINIMAX(board, depth, alpha, beta, isMax):
    if depth == 0 or game_over:
        return HEURISTIC(board)

    if isMax:                       # Luot AI
        best = -vo_cuc
        for each move:
            val = MINIMAX(child, depth-1, alpha, beta, False)
            best = max(best, val)
            alpha = max(alpha, val)
            if beta <= alpha: break    # Cat tia
        return best
    else:                           # Luot nguoi
        best = +vo_cuc
        for each move:
            val = MINIMAX(child, depth-1, alpha, beta, True)
            best = min(best, val)
            beta = min(beta, val)
            if beta <= alpha: break    # Cat tia
        return best
```

---

## 6. ALPHA-BETA PRUNING

Alpha-Beta tối ưu Minimax bằng cách **cắt bỏ các nhánh không cần xét**, mà
**không làm thay đổi kết quả**.

- **Alpha:** giá trị tốt nhất mà MAX tìm được cho đến hiện tại.
- **Beta:** giá trị tốt nhất mà MIN tìm được cho đến hiện tại.
- **Điều kiện cắt:** khi `beta <= alpha`. Lý do: nút cha đã có lựa chọn tốt
  hơn, nên nhánh đang xét chắc chắn không được chọn -> bỏ qua để tiết kiệm.

### Hiệu quả

|             | Minimax thường | Alpha-Beta (tốt nhất) |
| ----------- | -------------- | --------------------- |
| Độ phức tạp | O(b^d)         | O(b^(d/2))            |

Với b xấp xỉ 20, d = 3: giảm từ ~8.000 nút xuống còn vài trăm nút.

---

## 7. HÀM ĐÁNH GIÁ HEURISTIC

Quét bàn cờ theo 4 hướng (ngang, dọc, 2 chéo). Với mỗi chuỗi quân liên tiếp,
tính điểm dựa trên **số quân** và **số đầu mở** (open ends):

| Mẫu hình        | Điểm        |
| --------------- | ----------- |
| 5 quân (thắng)  | 100.000.000 |
| 4 quân mở 2 đầu | 10.000.000  |
| 4 quân mở 1 đầu | 100.000     |
| 3 quân mở 2 đầu | 10.000      |
| 3 quân mở 1 đầu | 1.000       |
| 2 quân mở 2 đầu | 100         |
| 2 quân mở 1 đầu | 10          |
| 1 quân          | 1           |

### Công thức tổng

```
Diem = AI_score - Human_score * 1.1
```

Hệ số **1.1** (DEFENSE_MULTIPLIER) ưu tiên **phòng thủ** hơn tấn công 10%,
vì chặn đối thủ trong caro thường quan trọng hơn.

---

## 8. CÁC TỐI ƯU AI ĐÃ ÁP DỤNG

1. **Phát hiện nước thắng/chặn ngay** (`detect_winning_move`): nếu AI thắng
   được hoặc phải chặn người thắng, đi luôn - không cần chạy Minimax.

2. **Smart moves** (`get_candidate_moves`): chỉ xét các ô **gần quân đã đặt**
   (bán kính 2) và các ô tạo mối đe dọa, thay vì cả 169 ô. Giảm branching
   factor từ ~169 xuống ~20 -> nhanh hơn hàng trăm lần.

3. **Sắp xếp nước đi ưu tiên** (move ordering): xét nước gần trung tâm trước,
   giúp Alpha-Beta cắt tỉa hiệu quả hơn.

---

## 9. LUỒNG HOẠT ĐỘNG AI

```
Nguoi dat X
    |
    v
AIPlayer.get_move()
    |
    +-- Nuoc thang ngay?  -> Di luon
    +-- Nguoi sap thang?  -> Chan luon
    |
    v
MinimaxAI.find_best_move()
    |
    +-- Lay candidate moves (smart)
    +-- Voi moi nuoc: chay _minimax() (de quy MAX/MIN + cat tia)
    |       +-- Nut la: HeuristicEvaluator.evaluate()
    |
    v
Tra ve nuoc di diem cao nhat -> AI dat O
```

---

## 10. PHÂN CÔNG (Nhóm 2 thành viên)

| Thành viên    | Phụ trách                                                     |
| ------------- | ------------------------------------------------------------- |
| Đặng Ngọc Sơn | Thuật toán AI: minimax.py, heuristic.py, ai_player.py         |
| Hồng Ân       | Logic & giao diện: game_board.py, game_ui.py, game_manager.py |

---

_Đồ án môn Trí Tuệ Nhân Tạo._
