# NHIẾP HỒN: EQ 300! — HƯỚNG DẪN KHỞI CHẠY TRÊN MÁY MẠNH (GIGABYTE AERO X16)

Chào mừng bạn đến với ngày đầu tiên dựng game trên **Unreal Engine 5 (RTX 5060 + 32GB RAM + Ryzen AI 7)**! Toàn bộ nguyên liệu làm sẵn trên máy yếu đã nằm gọn trong thư mục `NiepHon_EQ300_StarterPack`. Bạn chỉ cần làm đúng **5 bước sau** là có ngay nền móng game Chibi 3D góc nhìn thứ nhất sáng rực:

---

## BƯỚC 1: Cấu Hình Máy AERO X16 Chuẩn Dev UE5 (Mất 3 phút)
1. **Cắm sạc** và kê thoáng đáy máy; mở phần mềm của GIGABYTE chuyển quạt/hiệu năng sang **Performance / Creator**.
2. Ép UE5 & Blender chạy bằng **NVIDIA RTX 5060** (không chạy nhầm Radeon 860M):
   - Mở `Windows Settings` → `System` → `Display` → `Graphics`.
   - Thêm `UnrealEditor.exe` (trong thư mục `UE_5.x\Engine\Binaries\Win64\`) và `blender.exe` → Chọn **High Performance (NVIDIA GeForce RTX 5060 Laptop GPU)**.
3. Cài phần mềm 0đ:
   - **Epic Games Launcher** → cài **Unreal Engine 5.4 hoặc 5.5+** (tick giữ lại *Starter Content*, có thể bỏ chọn *Android/iOS/Linux* cho nhẹ ổ cứng!).
   - **Blender 4.x** (từ blender.org).

---

## BƯỚC 2: Tạo Project UE5 & Bật Stencil Cho Thấu Kính EQ 300
1. Tạo project mới: `Games` → **First Person** → **Blueprint** → đặt tên `NiepHon_EQ300`.
2. Vào **Edit → Project Settings**:
   - Tìm `Custom Depth-Stencil Pass` → đổi thành **`Enabled with Stencil`** *(bắt buộc cho viền Chibi và Thấu Kính EQ 300!)*.
   - Tìm `Dynamic Global Illumination Method` → chắc chắn đang là **`Lumen`**.
   - Tìm `Auto Exposure` → tắt **Extend default luminance range** (hoặc khóa trong PostProcessVolume).

---

## BƯỚC 3: Sinh 3D Chibi Trong 2 Giây Bằng Blender Script
1. Mở **Blender** → chuyển sang tab **`Scripting`** ở thanh trên cùng.
2. Mở file `05_Blender_3D_Scripts/build_chibi_starter_kit.py` → bấm **Run Script (▶)**.
   - *Lưu ý:* Nếu bạn copy thư mục sang ổ đĩa khác trên máy mới, nhớ sửa lại 2 dòng `PALETTE_PATH` và `FACES_PATH` ở đầu script cho đúng đường dẫn!
3. Bạn sẽ thấy 4 Collection xuất hiện ngay lập tức:
   - `01_SK_Chibi_Base` (nhân vật Chibi tỉ lệ 1:2 + tấm mặt cong `Chibi_FacePlate_4x4`)
   - `02_SK_LamChi_FPArms` (đôi tay First-Person của Lam Chi)
   - `03_SM_Signature_Props` (*Cần Câu Cá*, *Khoai Ăn Dở*, *Thanh Socola*, *Khung Ảnh Gia Đình*)
   - `04_SM_WildGrass_Niagara` (3 cụm cỏ hoa Chibi cho hiệu ứng *Cỏ Dại Không Chỉ Là Cỏ Dại*)
4. Xuất từng nhóm bằng **File → Export → FBX** (tick `Selected Objects`, `Apply Transform`) rồi kéo thả vào UE5!
   - *Mẹo nâng cấp animation 0đ:* Gộp các phần thân trong `01_SK_Chibi_Base` (`Ctrl+J`), export `.fbx` và upload lên **mixamo.com** → tải miễn phí anim *Idle, Walk, Run, Talk, Wave, Angry, Cry* về import vào UE5!

---

## BƯỚC 4: Import Toàn Bộ Assets 0đ Vào UE5 Content Browser
Tạo thư mục `/Content/Soulsnatch/` và kéo thả các gói đã làm sẵn:

1. **Textures (`02_UE5_Textures/`):**
   - Kéo toàn bộ 7 file `.png` vào `/Content/Soulsnatch/Textures/`.
   - **Quan trọng với `T_Chibi_PastelPalette_256`:** Double-click mở lên → đổi `Filter` thành **`Nearest`**, tắt `Mip Gen Settings` thành **`NoMipmaps`** (để các ô màu pastel sắc nét tuyệt đối không bị lem viền!).
   - **Quan trọng với `T_Chibi_Faces_4x4_1024`:** Giữ nguyên `sRGB = True`, chắc chắn kênh Alpha hiển thị trong suốt.
2. **Audio SFX (`03_UE5_Audio_SFX/`):**
   - Kéo cả 10 file `.wav` vào `/Content/Soulsnatch/Audio/` → dùng ngay cho thông báo `//Nhiếp Hồn//`, Thấu Kính EQ, Xóa sổ mã code và 5 sao!
3. **DataTables (`04_UE5_DataTables/`):**
   - Trước khi kéo 4 file `.csv` vào UE5, tạo trước 4 Blueprint **Structure** (`Right-Click → Blueprint → Structure`) khớp đúng tên cột trong file `03_Ch1_NhaBaNguoi_LevelDesign_And_Blueprints.md`.
   - Kéo `.csv` vào UE5 → chọn Structure tương ứng → toàn bộ hội thoại, 8 manh mối, 17 đạo cụ/Thiên Linh và bảng chỉ số 9 nhân vật có sẵn ngay lập tức!

---

## BƯỚC 5: Cân Ánh Sáng "Kẹo Ngọt Lumen" Trong 2 Phút
1. Kéo 1 **`PostProcessVolume`** vào màn chơi, bật **`Infinite Extent (Unbound)`**.
2. Chỉnh chính xác các thông số sau:
   - **Exposure → Metering Mode:** `Manual` | `Exposure Compensation` = `10.5` *(hoặc để Auto nhưng khóa `Min EV100 = 0.0`, `Max EV100 = 0.0`)*.
   - **Color Grading → Global → Saturation:** `1.15`.
   - **Film → Toe:** `0.38` *(giảm độ tối gắt, làm màu Chibi trong trẻo ngọt mắt!)*.
   - **Bloom → Intensity:** `0.45`, **Threshold:** `1.1`.
   - **Directional Light (Mặt trời):** màu vàng kem nhẹ `#FFF3DC`, cường độ `5.5`.
   - **Sky Light:** `Real Time Capture = True`, màu tint xanh trời nhạt `#D6ECFF` để vùng bóng dưới cằm Chibi ửng xanh pastel!

👉 Sau khi xong 5 bước trên, mở file **`02_UE5_Shaders_HLSL_And_Niagara_Cookbook.md`** để nối 3 shader đỉnh cao và 4 hiệu ứng Niagara!
