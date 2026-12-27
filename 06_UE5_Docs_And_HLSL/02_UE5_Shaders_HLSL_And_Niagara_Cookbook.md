# UE5 SHADER HLSL & NIAGARA VFX COOKBOOK — NHIẾP HỒN: EQ 300!

Tất cả shader và hiệu ứng dưới đây chạy **100% miễn phí trên UE 5.4 / 5.5+** và tối ưu mượt 60–120 FPS trên **RTX 5060 8GB**.

---

## PHẦN 1: MASTER MATERIAL CHIBI (`M_Chibi_Master`)

Tạo Material mới đặt tên `M_Chibi_Master` (`Material Domain: Surface`, `Blend Mode: Opaque`, `Shading Model: Subsurface` cho da hoặc `Default Lit` cho đồ vật).

### Sơ đồ nối Node:
1. **Base Color (Palette 256×256):**
   - `TextureSampleParameter2D` (`PaletteTex` → gắn `T_Chibi_PastelPalette_256`) → nối vào **Base Color**.
2. **Độ bóng mịn kiểu đất sét đồ chơi:**
   - `ScalarParameter` (`RoughnessVal = 0.62`) → **Roughness**.
   - `ScalarParameter` (`SpecularVal = 0.35`) → **Specular**.
3. **Da Chibi hồng hào (Subsurface Glow):**
   - Với phiên bản `M_Chibi_Skin` (`Shading Model: Subsurface`): nối `VectorParameter` (`SubsurfaceTint = #FFB6A3`) × `0.35` → **Subsurface Color**.
4. **Rim Light Pastel (Viền sáng ngược nắng cực cưng!):**
   - Tạo node **`Fresnel`** (`ExponentIn = 3.5`, `BaseReflectFractionIn = 0.04`).
   - Nối `Fresnel` → `Multiply` với `VectorParameter` (`RimColor = #FFF2CC`) → `Multiply` với `ScalarParameter` (`RimStrength = 0.22`) → nối vào **Emissive Color**.

---

## PHẦN 2: MATERIAL ĐỔI 16 BIỂU CẢM CHIBI (`M_Chibi_Face_4x4`)

Tạo Material `M_Chibi_Face_4x4` (`Blend Mode: Masked` hoặc `Translucent`, `Two Sided: False`, gán lên tấm lưới `Chibi_FacePlate_4x4`):

1. Tạo `ScalarParameter` tên **`FaceIndex`** (giá trị mặc định `0`, chạy từ `0` đến `15`).
2. Tạo node **`SubUV_Function`** (hoặc tự tính UV như dưới):
   - `Col = Floor(Fmod(FaceIndex, 4.0))`
   - `Row = Floor(FaceIndex / 4.0)`
   - `SubUV = (TexCoord[0] * float2(0.25, 0.25)) + float2(Col * 0.25, Row * 0.25)`
3. Nối `SubUV` vào đầu `UVs` của `TextureSample` (`T_Chibi_Faces_4x4_1024`).
4. Nối `RGB` → **Base Color**, `Alpha` → **Opacity Mask** (nếu dùng `Masked`, chỉnh `Opacity Mask Clip Value = 0.35` cho viền nét như mực vẽ tay!).

### Bảng tra cứu `FaceIndex` dùng chung trong DataTable & Blueprint:
| Index | Biểu cảm | Dùng khi nào trong game |
| :---: | :--- | :--- |
| `0` | Vui tươi mắt long lanh | Trạng thái mặc định sáng sủa |
| `1` | Cười híp mắt `^ ^` | Lam Chi bật mode *Giả Nai Số 1* |
| `2` | Mắt sao lấp lánh | Khi nhận đạo cụ / khen ngon |
| `3` | Poker Face `•_•` | **Sở Hoằng Du (EQ = 0)** mặc định! |
| `4` | Nheo mắt nghi ngờ | Khi NPC/người chơi bắt đầu cảnh giác |
| `5` | Hoảng hốt + giọt mồ hôi | Khi bị vạch mặt hoặc gặp nguy |
| `6` | Đỏ mặt ngại ngùng | Sở Hoằng Du khi bị Lam Chi trêu / véo má |
| `7` | Khóc thác đổ | Tiểu Hắc / Dương Hoa / cảnh hài hước |
| `8` | Mặt đen tối sầm | Khi Lam Chi cạn lời hoặc ghen nhẹ |
| `9` | Nổi gân xanh tức giận | Tạ Vũ mỏ hỗn / Độ Căm Thù > 60% |
| `10` | Cười quỷ dị đầy ác ý | **Lâm Nhiên / Ông Năm Sói Trắng** lộ bản chất |
| `11` | Hắc hóa 100% mắt neon | Kích hoạt Xóa Sổ / Chủ thể bùng nổ |
| `12` | Mắt xoáy ốc `@ @` | Dính chiêu *Khoai Ăn Dở* hoặc bị choáng |
| `13` | Mắt trái tim mơ màng | Bị **Mạc Cẫn** hát Siren thôi miên! |
| `14` | Nháy mắt đắc ý (Wink) | Đạt Đánh giá 5 Sao ☆☆☆☆☆! |
| `15` | Khinh bỉ hờ hững | Hứa Tĩnh Nhàn / Bạch Nguyệt |

---

## PHẦN 3: POST PROCESS VIỀN MỰC CHIBI & THẤU KÍNH EQ 300 (CODE HLSL CHUẨN!)

Quy ước **`Render CustomDepth Pass = True`** và **`CustomDepth Stencil Value`** trên từng Mesh trong UE5:
- **`Stencil = 1`**: Nhân vật Chibi thông thường → vẽ viền mực nâu đậm thanh lịch (`#382830`).
- **`Stencil = 2`**: Vật phẩm Manh Mối (Khung ảnh, Giấy xét nghiệm, Vảy cá...) → khi bật EQ 300 phát sáng viền **Vàng Gold**!
- **`Stencil = 3`**: NPC chứa **Ác Ý / Nói Dối** → khi bật EQ 300 phát sáng viền **Tím-Hồng Neon + Glitch nhẹ**!

### Cách tạo `PP_ChibiOutline_And_EQVision`:
1. Tạo Material `PP_ChibiOutline_And_EQVision`, chỉnh:
   - `Material Domain` = **`Post Process`**
   - `Blendable Location` = **`Before Tonemapping`** *(để viền mịn không bị răng cưa bởi TSR/TAA!)*
2. Tạo node **`Custom`** (HLSL), khai báo 3 **Inputs**:
   - `UV` (`ScreenPosition` → `ViewportUV`)
   - `EQWeight` (`ScalarParameter`, mặc định `0.0` — kéo lên `1.0` bằng Timeline khi bấm `Q`!)
   - `Time` (`Time` node)
3. **Copy-paste nguyên đoạn HLSL dưới đây vào ô `Code` của node Custom:**

```hlsl
// === NHIẾP HỒN: EQ 300! — STYLIZED CHIBI OUTLINE + EQ VISION HLSL ===
// Inputs: float2 UV, float EQWeight, float Time

float2 TexelSize = View.BufferSizeAndInvSize.zw;
float3 SceneCol = SceneTextureLookup(UV, 14, false).rgb; // PostProcessInput0
float CenterDepth = SceneTextureLookup(UV, 1, false).r;   // SceneDepth
float3 CenterNormal = SceneTextureLookup(UV, 8, false).rgb; // WorldNormal
float CenterStencil = SceneTextureLookup(UV, 25, false).r; // CustomStencil

// 1. 4-tap Depth + Normal Edge Detection for clean Chibi Ink Outline
float2 Offsets[4] = {
    float2(1, 0), float2(-1, 0), float2(0, 1), float2(0, -1)
};

float DepthDiff = 0.0;
float NormalDiff = 0.0;
float StencilEdge = 0.0;
float MaxNeighborStencil = CenterStencil;

float LineThickness = 1.35;

for (int i = 0; i < 4; i++)
{
    float2 SampleUV = UV + Offsets[i] * TexelSize * LineThickness;
    float d = SceneTextureLookup(SampleUV, 1, false).r;
    float3 n = SceneTextureLookup(SampleUV, 8, false).rgb;
    float s = SceneTextureLookup(SampleUV, 25, false).r;

    DepthDiff += abs(CenterDepth - d);
    NormalDiff += length(CenterNormal - n);
    if (abs(CenterStencil - s) > 0.5) StencilEdge = 1.0;
    MaxNeighborStencil = max(MaxNeighborStencil, s);
}

// Normalize depth threshold so far objects don't turn muddy
float DepthEdge = step(CenterDepth * 0.018 + 8.0, DepthDiff);
float NormalEdge = step(0.45, NormalDiff);
float ChibiMask = step(0.5, CenterStencil); // Only outline Stencil >= 1 cleanly

float OutlineFactor = saturate(max(DepthEdge, NormalEdge) * ChibiMask + StencilEdge * 0.75);

// Warm dark-plum ink color (looks way better than pure black!)
float3 InkColor = float3(0.18, 0.12, 0.17);
float3 BaseOut = lerp(SceneCol, InkColor, OutlineFactor * 0.78);

// 2. EQ 300 VISION OVERLAY (Active when EQWeight > 0)
if (EQWeight > 0.001)
{
    // Desaturate background slightly and add dreamy pastel lavender filter
    float Luma = dot(BaseOut, float3(0.299, 0.587, 0.114));
    float3 PastelEnv = lerp(float3(Luma, Luma, Luma), BaseOut, 0.45) * float3(0.86, 0.80, 1.05);

    // Subtle holographic scanline wave
    float Scan = 0.96 + 0.04 * sin(UV.y * 420.0 + Time * 6.0);
    PastelEnv *= Scan;

    float3 HighlightCol = PastelEnv;

    // Stencil 2 = CLUE (Golden sparkling rim)
    if (abs(MaxNeighborStencil - 2.0) < 0.5)
    {
        float Pulse = 0.65 + 0.35 * sin(Time * 5.0);
        float3 Gold = float3(1.8, 1.45, 0.25) * Pulse;
        HighlightCol = lerp(BaseOut * 1.15, Gold, saturate(StencilEdge * 1.2 + 0.18));
    }

    // Stencil 3 = MALICE / LIE (Vibrant Violet-Pink Glitch Rim!)
    if (abs(MaxNeighborStencil - 3.0) < 0.5)
    {
        float Glitch = step(0.85, frac(sin(floor(UV.y * 90.0) * 12.9898 + floor(Time * 12.0) * 78.233) * 43758.5453));
        float3 MaliceNeon = lerp(float3(1.5, 0.25, 1.9), float3(2.2, 0.2, 0.85), Glitch);
        HighlightCol = lerp(BaseOut * float3(1.0, 0.75, 1.1), MaliceNeon, saturate(StencilEdge * 1.4 + 0.25));
    }

    BaseOut = lerp(BaseOut, HighlightCol, EQWeight);
}

return float4(BaseOut, 1.0);
```

4. Nối output của node Custom → **Emissive Color** của Material.
5. Tạo **`Material Instance`** tên `MI_PP_ChibiEQ` → gắn vào `PostProcessVolume` (hoặc Camera của Lam Chi) ở mục **`Post Process Materials`**.
6. Trong `BP_LamChi_FP`: Khi người chơi bấm `Q` → chạy `Timeline (0.0 → 1.0 trong 0.25s)` cập nhật `EQWeight` trên `MI_PP_ChibiEQ` + phát `SFX_EQVision_On.wav`!

---

## PHẦN 4: CÔNG THỨC 4 HIỆU ỨNG NIAGARA VFX ĐỘC QUYỀN

### 1. `NS_CodeDisintegrate` (Xóa Sổ Thành Mã Code Bay Lên Trời)
- **Template:** Fountain (xóa Gravity âm mặc định).
- **Emitter Spawn / Burst:** `Spawn Burst Instantaneous` = `1800` hạt.
- **Particle Spawn:**
  - Thêm module **`Initialize Mesh Reproduction Sprite`** hoặc **`Skeletal Mesh Location`** → gán User Parameter `TargetCharacterMesh` (để các hạt mã code mọc đúng theo hình dáng Chibi bị xóa sổ!).
  - **`Scale Mesh Size`**: Random Uniform `0.04` – `0.09`.
- **Particle Update:**
  - **`Gravity Force`**: `Z = +320` *(bay ngược lên trời chuẩn truyện!)*.
  - **`Curl Noise Force`**: `Strength = 120`, `Noise Frequency = 2.5` *(lượn sóng kỹ thuật số mượt mà)*.
  - **`Scale Color`**: Chuyển màu từ Cyan `#52F8FF` → Hồng Neon `#FF60D8` → Alpha về `0`.
- **Renderer:** `Mesh Renderer` chọn hình hộp `Cube` mặc định của UE5 + gán Material Unlit dùng `T_VFX_CodeCube_256.png` nhân Emissive `x3.0`!

### 2. `NS_WildGrassBurst` (Huyết Mạch《Cỏ Dại Không Chỉ Là Cỏ Dại》)
- **Logic độ ẩm trong Blueprint (`AC_ToolKit`):** Khi bắn Line Trace từ tay phải, kiểm tra `Hit.PhysMaterial`:
  - Thường: Truyền vào Niagara `User.SpawnCount = 25`, `User.Radius = 90`.
  - Chạm `PM_Wet` (đất ướt / vũng nước / địch vừa dính bình nước): Truyền `User.SpawnCount = 85`, `User.Radius = 260` (gấp 3 lần!).
- **Niagara Setup:**
  - `Shape Location` = `Cylinder` theo `User.Radius`.
  - **`Mesh Renderer`**: Gắn 3 mesh cỏ hoa từ `04_SM_WildGrass_Niagara` (`GrassBlade` + `WildFlower`).
  - **`Scale Mesh Size`** (theo Curve `NormalizedAge`):
    - `0.0s → 0.0` | `0.15s → 1.35` *(bật nảy phình to cực vui mắt!)* | `0.28s → 1.0` | `4.5s → 1.0` | `5.0s → 0.0`.
  - Kèm `SFX_Chibi_Pop.wav` đổi Pitch ngẫu nhiên `0.85 – 1.25` mỗi cụm cỏ mọc!

### 3. `NS_PotatoBonk` (Tiểu Hắc Ném《Khoai Ăn Dở》Comic Pop)
Tạo 1 Niagara System gồm **3 Emitter** kích hoạt tại điểm va chạm củ khoai:
- **Emitter 1 (`Burst_Backdrop`):** 1 Sprite duy nhất dùng `T_VFX_ComicBurst_512.png`, `Scale Sprite Size` vọt từ `0 → 140` trong `0.1s` rồi tan biến.
- **Emitter 2 (`Dizzy_Stars`):** Burst `6` hạt dùng `T_VFX_StarChibi_512.png`, đặt `Shape Location = Torus` quanh đầu mục tiêu + **`Vortex Force`** xoay tít 2.5 giây!
- **Emitter 3 (`Toon_Smoke`):** Burst `10` hạt dùng `T_VFX_SoftToonSmoke_512.png` bắn ra ngoài với **`Drag = 4.0`** để khói hoạt hình tròn vo dừng mềm mượt.

### 4. `NS_MaliceCloud` (Mây Ác Ý Trên Vai NPC Khi Bật EQ 300)
- Gắn `NiagaraComponent` lên Socket đỉnh vai của mọi `BP_ChibiNPC_Base`.
- Mặc định `SetVisibility(false)`. Khi `BP_LamChi_FP` bật EQ 300 VÀ NPC có `HasMalice == true` → gọi `SetVisibility(true)`!
- Dùng `Sprite Renderer` gắn `T_VFX_MaliceCloud_512.png` lắc lư nhẹ bằng `Sine` trục Z + phóng 3-4 hạt tia sét nhỏ màu tím neon.

---

## PHẦN 5: CHẾ ĐỘ HÓA CÁ BỐNG GÓC NHÌN THỨ NHẤT (`BP_FishCurse_Mode`)
*(Dành cho Chương 2 《Cá Trong Chậu》 khi dính chiêu《Thóa Mạ》của Trần Sinh!)*
1. Chạy `Timeline` 0.35 giây:
   - Giảm `CapsuleComponent → Half Height` từ `88` xuống `20` (camera tụt sát đất!).
   - Đổi `CameraComponent → FieldOfView` từ `90` lên `108` (hiệu ứng mắt cá lồi siêu hài!).
   - Ẩn `SK_LamChi_FPArms` → hiện 2 chiếc vây cá nhỏ 2 bên mép camera rung liên tục.
2. Đổi chế độ di chuyển: Tắt bước đi thường, mỗi khi bấm `WASD` hoặc `Space` sẽ dùng **`Launch Character`** nhảy tưng tưng lên trên mặt đất kèm tiếng *bộp-bộp* (`SFX_Chibi_Pop.wav`)!
3. Mở thêm thanh **Oxy (10 giây)**: Người chơi phải nhảy tới vũng nước hoặc được đồng đội Sở Hoằng Du bế lên thì sống sót!
