# THIẾT KẾ CƠ CHẾ UE5 CHO CÁC CHƯƠNG 2 → 6 & END-GAME

Tài liệu thiết kế kiến trúc Blueprint/Gameplay nối tiếp sau Chương 1 《Nhà Ba Người》 để mở rộng trọn vẹn 60 chương tiểu thuyết **"Dựa Vào EQ Vượt Phó Bản"** trên Unreal Engine 5.

---

## CHƯƠNG 2: 《CÁ TRONG CHẬU》 *(Cấp B → Tăng Cấp A | Sinh Tồn Đôi & Mini-Game)*
- **Bản đồ 3D:** Làng chài ven biển sáng sủa kiểu đảo nhỏ Địa Trung Hải pha Á Đông (Bến cảng + Nhà dân chài Safezone + Nhà gạch Trưởng Làng có sân chia đôi bức tường + Bãi biển đen).
- **4 Cơ chế UE5 đặc trưng:**
  1. **`BP_SoulLinkBeam` (《Song Hồn Liên Kết》 & 《Một Con Ngựa Đau Cả Tàu Bỏ Cỏ》):**
     - Dùng `Niagara Ribbon Renderer` nối 1 sợi dây lụa ánh sáng pastel giữa `BP_LamChi_FP` và `BP_SoHoangDu` (AI hoặc Player 2 Co-op).
     - Kiểm tra `VectorLength(LocA - LocB) > 5000.0` (50m) mỗi tick → đổi tia sáng sang đỏ nhấp nháy + kéo nhẹ lực hồi về.
     - Gắn sự kiện `OnAnyDamage` chung: 1 người mất máu thì người kia nhận đúng sát thương đó.
  2. **Cơ chế Safezone Bằng EQ (`BP_Hotpot_Safezone`):**
     - Người chơi câu cá bằng **`《Cần Câu Cá》`** ở bờ biển (rơi ngẫu nhiên *Cá Nục* & manh mối hiếm **`Vảy Cá Cổ`**!).
     - Mang cá vào nhà Bác Văn (dân chài) chơi mini-game nấu lẩu cá (QTE cắt rau/nhúng cá vui nhộn) → `Affection >= 60` → mở khóa **Safezone Ban Đêm** vì NPC này ghét giết chóc!
  3. **Mini-Game《Tâm Đầu Ý Hợp》của Tiểu Hắc (`WBP_FingerSignal`):**
     - Bức tường khổng lồ mọc lên tách Lam Chi & Sở Hoằng Du.
     - Trước mắt Lam Chi hiện 2 bức tranh vẽ nguệch ngoạc siêu hài của Tiểu Hắc. Người chơi **nhấn 1–5 ngón tay màu sắc trên bàn tay trái FP** (truyền tín hiệu đau nhẹ qua liên kết *Một Con Ngựa Đau* sang tay Hoằng Du!) → giải 3 câu liên tiếp không cần tốn *Gương Soi*!
  4. **Boss Fight & Hóa Cá Bống:**
     - Khi đội Phù Linh phá xiềng xích → Boss *Mỹ Nhân Ngư Mặc Yên* xuất hiện.
     - Né chiêu **`《Thóa Mạ》`** của Trưởng làng Trần Sinh (dính đòn kích hoạt `BP_FishCurse_Mode` — camera tụt sát đất hóa cá bống!).
     - Ném **`Vảy Cá Cổ`** + để Tiểu Hắc chặn mặt thuyết phục Trần Sinh → hoàn thành 5 sao, nhận **Thiên Linh Cấp A 《Tiểu Hắc》**!

---

## CHƯƠNG 3: 《MA SÓI》 *(Cấp A | Social Deduction + Audio Stealth Trong Đêm)*
- **Bản đồ 3D:** Làng ruộng lúa vàng rực nắng ban ngày (nhà Ông Năm, sân giã gạo, quảng trường bỏ phiếu vòng tròn) — biến thành màn đêm đen kịt 100% lúc tối!
- **3 Cơ chế UE5 đặc trưng:**
  1. **Thẻ Bài `Diễn Viên` (`AC_RoleDisguise`):** Đầu mỗi đêm, người chơi chọn 1 trong 3 thẻ phụ (*Cáo*, *Thợ Săn*, *Quạ*) hoặc **giả mạo role Tiên Tri / Thiên Thần** trong phiên họp sáng. Thanh `Suspicion` (Độ nghi ngờ) của 19 AI người chơi thay đổi theo logic phát ngôn của bạn!
  2. **Gameplay Ban Đêm Định Vị Bằng Âm Thanh 3D (Audio-Only Stealth):**
     - Màn hình tối đen hoàn toàn (`PostProcess Exposure = -8`), chỉ còn sóng âm thanh 3D hình vòng tròn phát sáng ở vị trí có tiếng bước chân/giọng nói (`Unreal Spatial Audio` + `Subsurface Sound Ripple` VFX!).
     - **Manh mối EQ 300 chí mạng:** Khi NPC *Trần Chí Khâm* vô tình khen `"Em cười đẹp thật đó"` giữa đêm tối → Thấu Kính EQ 300 chớp đỏ khoanh tròn câu thoại (**Sói nhìn được trong bóng tối!**).
  3. **Cao Trào Vạch Mặt Sói Trắng Ông Năm & Bỏ Phiếu Chớp Nhoáng:**
     - Sau khi treo cổ Trần Chí Khâm, Ông Năm hóa *Sói Trắng* lao tới tấn công → bấm phím `1` triệu hồi **Tiểu Hắc** dùng **`《Xích Châu Lục》`** trói cứng Ông Năm trong 30 giây để kịp bấm nút bỏ phiếu cuối!
     - Phần thưởng không lộ thẻ bài: Đạo cụ Cấp A **`《Mặt Nạ Diễn Viên》`**!

---

## CHƯƠNG 4: 《TRƯỜNG THCS SAO THỦY》 *(Cấp A+ | Bang Hội 5v5, Gián Điệp & Ký Ức)*
- **Bản đồ 3D:** Ngôi trường cấp 2 tươi sáng với vườn hoa hồng 3 màu (Đỏ, Trắng, Đen), lớp học, hành lang có vết nứt ký ức pastel.
- **3 Cơ chế UE5 đặc trưng:**
  1. **Cơ chế "Chủ Thể Ẩn Mình" (`GM_SubjectHunt`):** Cả 2 phe (Đường Vân 5 người vs Minh Quang 5 người) chạy đua tìm danh tính Chủ Thể; riêng người chơi (Lam Chi) nhận ra **CHÍNH MÌNH LÀ CHỦ THỂ** → phải vừa giữ vẻ vô hại, vừa gài bẫy đánh lạc hướng Minh Quang!
  2. **Hành Động An Ủi Góc Nhìn Thứ Nhất:** Dùng đôi tay Chibi ôm dỗ NPC *Liễu Nhứ* đang hoảng loạn & đưa thanh socola của Sở Hoằng Du cho *Bành Ngư* để mở khóa bảng ghi chép sự thật.
  3. **Mini-Game Phản Gián (Vỏ Bánh Ghi Âm):** Phát hiện thiết bị nghe lén của *Thiên Tài* giấu trong gói bánh quy vs tơ *Phệ Hồn* nghe lén ngược của *Lăng Tiêu*!
  - **Phần thưởng đột phá:** Thức tỉnh Huyết Mạch Cấp S **`《Cỏ Dại Không Chỉ Là Cỏ Dại》`** gắn vĩnh viễn vào Tay Phải Lam Chi!

---

## CHƯƠNG 5: 《SÂN KHẤU HOÀN MỸ》 *(Cấp B | Nhịp Điệu + Diễn Kịch + Cân Bằng 3 Thanh Điểm)*
- **Bản đồ 3D:** Đấu trường ánh đèn neon pastel lộng lẫy + Phòng tập nhảy + Hậu trường ký túc xá.
- **3 Cơ chế UE5 đặc trưng:**
  1. **Hệ Thống 3 Thanh Điểm Đối Nghịch (`WBP_StageJudges`):**
     - 📣 **Khán Giả:** Tăng mạnh khi dùng *Tiểu xảo / Xào couple* với Linh Đan.
     - 💰 **Nhà Đầu Tư (Mạc Cẫn):** Tăng cực nhanh khi tạo *Drama / Độ bàn tán cao* (kể cả gây tranh cãi hoặc giải toán đại học đóng tune!).
     - 🏆 **Ban Giám Khảo (Lưu Khả Linh):** **TRỪ điểm** nếu dùng tiểu xảo/drama, chỉ **CỘNG mạnh** cho tiết mục chân thành nghệ thuật!
  2. **Mini-Game Đàn Piano & Biến Hình Sân Khấu:** Chơi mini-game nhịp điệu 4 phím góc nhìn thứ nhất trên đàn piano; đeo **`《Mặt Nạ Diễn Viên》`** biến cả đội thành **Vịt Con Vàng / Thiên Nga Xám / Thiên Nga Trắng** diễn vở nhạc kịch *Vịt Con Xấu Xí*!
  3. **Thu Phục Thiên Linh Cấp S《Nhà Đầu Tư - Mạc Cẫn》:** Ở vòng Solo cuối, chọn đoạn độc thoại chân thật về nghề viết văn + hát *Giọng Nói Của Ác Ma* + khuyên Mạc Cẫn *"Ông có thể đá sang ngành diễn viên xem?"* → Mở khóa **Thiên Linh Cấp S Mạc Cẫn** (tự ý phá HUD xuất hiện thôi miên NPC!).

---

## CHƯƠNG 6: 《MẶT TRỜI VÀ MỸ NHÂN》 *(Cấp S | Tiên Hiệp Chibi & Đấu Trí 2 Phe)*
- **Bản đồ 3D:** Đỉnh núi Vấn Kiếm Tông bồng bềnh mây hồng pastel, rừng cổ thụ lá vàng rơi, tiểu viện Giang Kiếm Tiên và võ đài tỷ thí tông môn.
- **3 Cơ chế UE5 đặc trưng:**
  1. **Ngự Kiếm Bay Góc Nhìn Thứ Nhất (`BP_FlyingSword`):** Điều khiển đứng trên thanh kiếm bay lơ lửng giữa biển mây pastel lên đỉnh núi gặp Sở Hoằng Du (đang nhập vai sư phụ Giang Đình Phong).
  2. **Mạc Cẫn Phá Đảo Tự Động:** Khi bị Độc Nhãn trưởng lão chặn đường, Mạc Cẫn tự bung từ góc màn hình búng tay hát điệu Siren thôi miên ông lão đưa bạn lên núi!
  3. **Cân Bằng Thanh Kép Boss 《Bách Khuynh Thành》:**
     - Hai thanh chạy song song thời gian thực: **Độ Hảo Cảm (0→100%)** và **Mức Độ Khúc Mắc / Tâm Ma (89% → chạm 100% là đoàn diệt, kéo về 0% là đại thắng!)**.
     - Đấu trí ngăn phe Ma Tu (*La Chí*, *Nhiếp Linh Nguyên*) đẩy hắn nhập ma → cảnh kết kinh điển: Lam Chi thú nhận sự thật bằng EQ chân thành + Sở Hoằng Du nhét **nửa thanh socola** vào miệng Bách Khuynh Thành → **Khúc Mắc tụt thẳng về 0%**, sét độ kiếp nổ rực trời, thu phục **Thiên Linh Cấp SS 《Bách Khuynh Thành》**!

---

## CHƯƠNG KẾT & END-GAME REPLAYABLE
1. **True Ending — 《Nhà Ba Người: Bản Nâng Cấp》 *(Cấp A+)***:
   - Quay lại đúng bản đồ Chương 1 nhưng thời gian tua nhanh qua các mảnh ký ức rạn nứt!
   - Thanh **Độ Hắc Hóa của Trần Linh Đan (Tiểu Dư Nhi)** tăng tốc `50% → 75% → 89% → 97%`!
   - Đấu khẩu trực tiếp chống lại lời xúi giục của chính AI Nhiếp Hồn + phối hợp Tạ Vũ xin lỗi chân thành → kéo Hắc Hóa về `0%` → kích hoạt đoạn cutscene **AI Nhiếp Hồn quá tải bộ nhớ (`//Quá tải bộ nhớ // Lỗi hệ thống // Cần thiết lập lại// — "Đó là nhân tính."`)**!
2. **Hardcore End-Game Mode — 《Tường Quá Cao》 *(Cấp S+)***:
   - Đấu trường 50 người chơi, **KHÓA TOÀN BỘ ĐẠO CỤ & THIÊN LINH CẤP A TRỞ LÊN**.
   - Người chơi phải sống sót hoàn toàn bằng kỹ năng đọc vị **Thấu Kính EQ 300**, thao túng tâm lý đối thoại và đạo cụ cấp thấp (*Cần Câu Cá*, *Bút Ghi Âm*) — chế độ chơi lại vô hạn siêu gây nghiện!
