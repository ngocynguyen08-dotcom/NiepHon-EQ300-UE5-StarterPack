# THIẾT KẾ MÀN CHƠI & BLUEPRINT CHƯƠNG 1: 《NHÀ BA NGƯỜI》 (CẤP D)

Đây là **Vertical Slice (Màn chơi mẫu hoàn chỉnh đầu tiên)** để bạn dựng ngay trên UE5. Nhỏ gọn (chỉ 1 ngôi nhà + sân trước), ít asset, nhưng phô diễn trọn vẹn 100% cái hay của game: **Góc nhìn thứ nhất Chibi → Thấu Kính EQ 300 → Tương tác tay → Đấu trí thoại → Hiệu ứng Xóa Sổ Mã Code → Đánh giá 5 Sao!**

---

## 1. SƠ ĐỒ MẶT BẰNG 3D (Diện tích nhỏ gọn: 18m × 16m)

```text
                        [HƯỚNG RA HỒ CÁ — Trigger chuyển cảnh NPC]
                                        ▲
  +-------------------------------------+-------------------------------------+
  |                              SÂN TRƯỚC (18m x 7m)                         |
  |   [Spawn Lam Chi + 5 Người chơi]       [Anh Cả & Em Út đang cào cấu]      |
  |   [Sở Hoằng Du ghi sổ bên cột]         [Bà Mẹ khóc can ngăn + Lâm Nhiên]  |
  +===================[ CỬA CHÍNH ]===========================================+
  |                                     |                                     |
  |      PHÒNG NGỦ CỦA MẸ (6m x 8m)     |         PHÒNG KHÁCH (7m x 8m)       |
  |                                     |                                     |
  |  [Tủ gỗ cũ — Stencil 2]             |     [Bàn ăn cơm + Ghế gỗ]           |
  |   • Clue_03: Ảnh gia đình CÓ ANH CẢ |                                     |
  |   • Clue_04: Giấy xét nghiệm        |     [Bàn phải — Stencil 2]          |
  |     Bệnh Bạch Cầu (cần EQ Vision!)  |      • Clue_02: Ảnh gia đình        |
  |                                     |        KHÔNG có Anh Cả              |
  +-------------------------------------+==================[ CỬA BẾP ]========+
                                        |          NHÀ BẾP NHỎ (5m x 5m)      |
                                        |  [Chậu rửa bát — Trigger đặc biệt]  |
                                        |   • Clue_07: Lâm Nhiên thú nhận     |
                                        |   • Clue_08: Vụn thịt lạ (EQ 300!)  |
                                        +-------------------------------------+
```

---

## 2. 4 BLUEPRINT STRUCTURE KHỚP 100% VỚI FILE `.CSV`

Trong UE5 (`Content/Soulsnatch/Data/`), tạo 4 Blueprint **Structure** với tên biến **giống hệt từng chữ** (không tính cột đầu `---` vì UE5 tự dùng nó làm `RowName`):

### A. `ST_ItemSummon` (Import `DT_Items_And_Summons.csv`)
- `DisplayName` (Text), `Category` (Name), `Rank` (String), `OwnerDefault` (Name), `CooldownOrLimit` (String), `PrimaryEffect` (Text), `FirstPersonVisual` (Text), `LoreNote` (Text).

### B. `ST_CharacterStats` (Import `DT_Characters_Stats.csv`)
- `DisplayName` (Text), `Guild` (String), `PlayerRank` (String), `IQ` (Integer), `STR` (Integer), `Beauty` (Integer), `EQ` (Integer), `SignatureAbility` (Text), `AI_BehaviorNote` (Text).

### C. `ST_Ch1Clue` (Import `DT_Ch1_Clues.csv`)
- `ClueName` (Text), `LocationInMap` (String), `RequireEQVision` (Boolean), `RequireAffectionMin` (Integer), `SummaryText` (Text), `TruthWeight` (Integer), `UnlocksConclusion` (Boolean).

### D. `ST_Ch1Dialogue` (Import `DT_Ch1_NhaBaNguoi_Dialogue.csv`)
- `Speaker` (Name), `FaceIndex` (Integer), `Tone` (Name), `DialogueText` (Text), `EQ300_HiddenOverlay` (Text), `IsGlitchLie` (Boolean), `DeltaAffection` (Integer), `DeltaHatred` (Integer), `UnlockClueID` (Name), `NextOptions` (String).

---

## 3. LUỒNG SỰ KIỆN & LOGIC BLUEPRINT CHƯƠNG 1 (5 PHÚT CHƠI CỰC CUỐN)

### Giai đoạn 1: Sân Trước — Thử Thách EQ Đầu Tiên
1. **System Log 3D:** Hiện widget `WBP_NiepHonLog` kèm `SFX_NiepHon_Notice.wav`:
   `//Phó bản: 《Nhà 3 Người》 | Xếp hạng: D | Nhiệm vụ: Tìm đứa trẻ thực sự của gia đình.//`
2. **Tương tác góc nhìn thứ nhất:** Người chơi đi lại gần 2 bé Chibi đang cào cấu nhau.
   - Nếu chọn **Hỏi thẳng** (như Sở Hoằng Du) → Bà Mẹ trả lời máy móc, `Affection = 0`, cửa nhà khóa!
   - Nếu bấm nút **Tương Tác Tay (`E`: Xoa đầu 2 nhóc + khen dì nấu ngon)** → Tay Chibi của Lam Chi vươn ra xoa đầu, mặt 2 nhóc đổi `FaceIndex = 6` (ngại/dịu lại), Bà Mẹ đổi `FaceIndex = 0` (`Affection +30`) → **Mở khóa cửa vào nhà ăn cơm!**

### Giai đoạn 2: Bàn Ăn & Phát Hiện Lời Nói Dối Bằng Thấu Kính EQ 300
1. Khi Bà Mẹ kể chuyện *"hôm trước thằng cả và em gái đi câu cá ở hồ..."*, người chơi bấm **`Q` (Bật Thấu Kính EQ 300)**:
   - Phụ đề thoại của Bà Mẹ rung lắc chuyển màu tím glitch (`IsGlitchLie = true`).
   - Quay camera nhìn sang **Lâm Nhiên** đang ngồi ăn: `CustomStencil` của cô bé chuyển sang `3`, hiện `NS_MaliceCloud` tím mờ trên vai + dòng chú thích nổi: *"Gương mặt em gái chỉ có PHIỀN PHỨC, không hề đau lòng!"*
2. **Nhánh quyết định vàng:** Sở Hoằng Du và nhóm người chơi đứng dậy ra Hồ Cá. Người chơi có 2 lựa chọn:
   - *Đi theo ra hồ* (bỏ lỡ bí mật cốt lõi).
   - **Ở lại nhà bếp phụ Lâm Nhiên rửa bát** (đúng chất EQ 300!) → Mở khóa 2 manh mối then chốt: `Clue_07` (Lâm Nhiên khai mẹ bị đổi ký ức, lúc đó em ở trong bếp) và `Clue_08` (bật EQ Vision nhìn vào chậu bát thấy vụn thịt lạ phát sáng `Stencil = 2`!).
3. **Khám phá Phòng Mẹ (Khi `Affection >= 30`):** Mở tủ gỗ với EQ Vision → phát sáng `Clue_03` (bức ảnh gia đình có Anh Cả) & `Clue_04` (Giấy xét nghiệm bệnh bạch cầu).

### Giai đoạn 3: Cao Trào — Xóa Sổ Chu Viễn Trì & Reset 2 Phút!
1. Khi bước từ bếp ra phòng khách, sự kiện kịch bản tự chạy: Người chơi NPC **Chu Viễn Trì** hét vào mặt Bà Mẹ *"Thằng cả là ma da!"*.
2. Trên đầu Bà Mẹ, thanh `Hatred` vọt lên **`100%`**, `FaceIndex` đổi sang **`11` (Hắc hóa)**, Bà Mẹ giơ chổi đánh!
3. Hệ thống phát `SFX_Code_Erase.wav` + kích hoạt **`NS_CodeDisintegrate`** ngay trên mesh `BP_NPC_ChuVienTri` → cả người chơi vỡ tan thành hàng ngàn khối mã code phát sáng bay vút lên bầu trời nắng đẹp!
4. Sau 2 giây: Hiệu ứng Tua Ngược Glitch (chớp trắng + âm thanh ngược) → `//Tiến hành reset NPC về 2 phút trước//` → Bà Mẹ cười hiền từ lại như chưa hề có chuyện gì! *(Tạo cảm giác vừa dễ thương vừa lạnh gáy chuẩn thương hiệu game!)*

### Giai đoạn 4: Trao Đổi Sổ Tay Với Sở Hoằng Du & Chốt Đáp Án 5 Sao
1. Đi tới gần Sở Hoằng Du → bấm `E` trao đổi thông tin nhà bếp để nhận trang ghi chép hồ cá (`Clue_06`).
2. Bấm `Tab` mở **Bảng Kết Luận Nhiếp Hồn** gồm 2 ô chọn:
   - **Ô 1 — Đứa trẻ thực sự là ai?** (Anh cả / Em út / **Em gái Lâm Nhiên**)
   - **Ô 2 — Cốt truyện thực sự là gì?**
     - *Đáp án Logic thuần (Sở Hoằng Du):* "Mẹ và em gái quá đau lòng vì anh mất nên sinh ảo giác." → **3 Sao ☆☆☆** (qua màn, KHÔNG có đạo cụ!).
     - *Đáp án EQ 300 (Đủ `Clue_04 + Clue_06 + Clue_07`):* "**Em gái KHÔNG đau lòng!** Em bị sinh ra chỉ để lấy máu cuống rốn cứu anh trai bạch cầu, uất ức giết cả anh lẫn em út — phó bản này chỉ là giấc mộng lúc cô bé chưa nhúng chàm!" → **5 SAO TUYỆT ĐỐI ☆☆☆☆☆!**
3. **Phần thưởng 5 Sao:** Nổ pháo hoa `T_VFX_StarChibi_512.png`, phát `SFX_Rank_5Star.wav`, cộng `+3 Điểm thuộc tính`, mở khóa Đạo cụ Bậc B **`《Cần Câu Cá》`** cầm ngay trên tay trái Lam Chi, và dịch chuyển về Hub **Trường Starfall**!

---

## 4. CHECKLIST MỞ RỘNG NHANH SANG CHƯƠNG 2 《CÁ TRONG CHẬU》
Toàn bộ hệ thống xây ở Chương 1 sẽ tái sử dụng 90% cho Chương 2:
- `AC_EQVision` + `PP_ChibiOutline_And_EQVision` → dùng thẳng soi sát khí người làng chài & Trưởng làng Trần Sinh!
- `AC_EmotionState` → gắn cho Tiểu Hắc (tăng Hảo Cảm khi ôm) & Dân làng chài (nấu lẩu cá mở Safezone).
- Chỉ cần code thêm 3 cơ chế mới đặc trưng Chương 2:
  1. `BP_SoulLinkBeam`: Tia sáng nối Lam Chi ↔ Sở Hoằng Du (kiểm tra `Distance > 5000cm` để báo đỏ).
  2. `WBP_FingerSignalMiniGame`: Bấm 5 ngón tay phát sáng mã màu truyền qua tường trong trò *Tâm Đầu Ý Hợp*.
  3. `BP_FishCurse_Mode`: Chế độ hóa Cá Bống góc nhìn sát sàn!
