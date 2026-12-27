"""
NHIẾP HỒN: EQ 300! — BẢN CHƠI THỬ TƯƠNG TÁC CHƯƠNG 1: 《NHÀ BA NGƯỜI》
======================================================================
Chạy trực tiếp ngay trên máy yếu bằng Python (0đ, 0 thư viện ngoài!):
    python play_ch1_nhabanguoi.py

Mục đích:
- Kiểm thử trực tiếp luồng hội thoại, độ cuốn của "Thấu Kính EQ 300",
  hệ thống 2 thanh chỉ số Hảo Cảm / Độ Căm Thù và điều kiện đạt 5 SAO
  đọc thẳng từ các file DataTable CSV dùng cho Unreal Engine 5!
"""

import csv
import os
import sys

BASE_DIR = r"C:\Users\PC\.gemini\antigravity\scratch\NiepHon_EQ300_StarterPack\04_UE5_DataTables"
DLG_CSV = os.path.join(BASE_DIR, "DT_Ch1_NhaBaNguoi_Dialogue.csv")
CLUE_CSV = os.path.join(BASE_DIR, "DT_Ch1_Clues.csv")

# Enable ANSI colors on Windows console
os.system("")

CYAN = "\033[96m"
MAGENTA = "\033[95m"
YELLOW = "\033[93m"
GREEN = "\033[92m"
RED = "\033[91m"
BOLD = "\033[1m"
DIM = "\033[2m"
RESET = "\033[0m"


def load_csv(path):
    rows = {}
    with open(path, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rows[row["---"]] = row
    return rows


def render_bar(label, value, color):
    clamped = max(0, min(100, value))
    filled = clamped // 5
    bar = "█" * filled + "░" * (20 - filled)
    return f"{color}{label}: [{bar}] {clamped}%{RESET}"


def main():
    dlgs = load_csv(DLG_CSV)
    clues_db = load_csv(CLUE_CSV)

    affection = 10
    hatred = 0
    eq_vision = False
    found_clues = set()
    applied_nodes = set()
    cur_id = "DLG_001"

    print(f"\n{CYAN}{BOLD}" + "=" * 68)
    print("  NHIẾP HỒN: EQ 300! — PROTOTYPE KIỂM THỬ CHƯƠNG 1 《NHÀ BA NGƯỜI》")
    print("=" * 68 + RESET)
    print(f"{DIM}Chỉ số Lam Chi: IQ=70 | STR=40 | Sắc Đẹp=50 | {MAGENTA}EQ=300 (MAX){RESET}")
    print(f"{YELLOW}Mẹo: Bấm [Q] bất cứ lúc nào để BẬT/TẮT Thấu Kính EQ 300 soi ác ý & lời nói dối!")
    print(f"     Bấm [C] để xem sổ tay Manh Mối đã thu thập.{RESET}\n")

    while True:
        node = dlgs[cur_id]
        if cur_id not in applied_nodes:
            applied_nodes.add(cur_id)
            affection = max(0, min(100, affection + int(node["DeltaAffection"] or 0)))
            hatred = max(0, min(100, hatred + int(node["DeltaHatred"] or 0)))

            clue_id = node["UnlockClueID"].strip()
            if clue_id and clue_id not in found_clues:
                found_clues.add(clue_id)
                cinfo = clues_db.get(clue_id)
                if cinfo:
                    print(f"{YELLOW}★ [MANH MỐI MỚI]: {cinfo['ClueName']} — {cinfo['SummaryText']}{RESET}")

        # HUD Status
        print("-" * 68)
        vis_str = f"{MAGENTA}[THẤU KÍNH EQ 300: ĐANG BẬT]{RESET}" if eq_vision else f"{DIM}[Thấu Kính EQ 300: Tắt - bấm Q để bật]{RESET}"
        print(f"{render_bar('Hảo Cảm NPC', affection, GREEN)}   {render_bar('Độ Căm Thù', hatred, RED)}")
        print(f"{vis_str}   {YELLOW}Manh mối: {len(found_clues)}/{len(clues_db)}{RESET}")
        print("-" * 68)

        speaker = node["Speaker"]
        tone = node["Tone"]
        text = node["DialogueText"]
        is_lie = node["IsGlitchLie"].lower() == "true"

        if speaker == "System_NiepHon":
            print(f"\n{CYAN}{BOLD}{text}{RESET}")
        else:
            tag = f" ({tone})" if tone not in ("NPC", "System") else ""
            if is_lie and eq_vision:
                print(f"\n{BOLD}{speaker}{tag}:{RESET} {MAGENTA}[~GLITCH NÓI DỐI~] {text}{RESET}")
            else:
                print(f"\n{BOLD}{speaker}{tag}:{RESET} {text}")

        if eq_vision and node["EQ300_HiddenOverlay"]:
            print(f"  {MAGENTA}👁️ {node['EQ300_HiddenOverlay']}{RESET}")

        nxt = node["NextOptions"].strip()
        if nxt in ("FINISH_CH1", "RETRY", "RETRY_OR_FINISH"):
            print(f"\n{CYAN}{BOLD}=== KẾT THÚC LƯỢT CHƠI THỬ CHƯƠNG 1 ==={RESET}")
            again = input("Bạn có muốn chơi lại để thử nhánh khác không? (y/n): ").strip().lower()
            if again == "y":
                affection, hatred, found_clues, applied_nodes, cur_id = 10, 0, set(), set(), "DLG_001"
                continue
            break

        options = [o for o in nxt.split("|") if o]
        if len(options) == 1:
            cmd = input(f"\n{DIM}[Enter] Tiếp tục | [Q] Thấu kính EQ | [C] Xem manh mối: {RESET}").strip().lower()
            if cmd == "q":
                eq_vision = not eq_vision
                continue
            if cmd == "c":
                print(f"\n{YELLOW}--- SỔ TAY MANH MỐI ---{RESET}")
                for cid in found_clues:
                    ci = clues_db[cid]
                    print(f" • {BOLD}{ci['ClueName']}{RESET}: {ci['SummaryText']}")
                if not found_clues:
                    print(" (Chưa có manh mối nào)")
                # Bonus exploration check if in house
                if affection >= 30 and "Clue_03_PhotoCabinet" not in found_clues and eq_vision:
                    found_clues.add("Clue_03_PhotoCabinet")
                    found_clues.add("Clue_04_MedicalReport")
                    print(f"{MAGENTA}👁️ [THẤU KÍNH EQ PHÁT HIỆN TRONG TỦ PHÒNG MẸ]: Bức ảnh cũ có Anh Cả & Giấy xét nghiệm Bệnh Bạch Cầu!{RESET}")
                continue
            cur_id = options[0]
        else:
            print(f"\n{BOLD}Chọn hướng xử lý của Lam Chi:{RESET}")
            for i, opt_id in enumerate(options, 1):
                opt = dlgs[opt_id]
                if opt_id.startswith("END_"):
                    labels = {
                        "END_Wrong_Brother": "Trả lời: Anh cả hoặc Em út là đứa trẻ thực sự",
                        "END_3Star_LogicOnly": "Trả lời: Em gái Lâm Nhiên (Cốt truyện: Mẹ & em gái quá đau lòng nên mơ hồ — kiểu Sở Hoằng Du)",
                        "END_5Star_TrueEQ": "Trả lời: Em gái Lâm Nhiên (Cốt truyện EQ 300: Em gái KHÔNG đau lòng — uất ức vì bị lấy máu cuống rốn nên sát hại anh & em út; phó bản là giấc mộng!)",
                    }
                    print(f"  [{i}] {labels.get(opt_id, opt_id)}")
                else:
                    print(f"  [{i}] [{opt['Tone']}] {opt['DialogueText'][:95]}...")
            cmd = input(f"\nChọn số (1-{len(options)}) | [Q] Bật/tắt EQ 300 | [C] Manh mối: ").strip().lower()
            if cmd == "q":
                eq_vision = not eq_vision
                continue
            if cmd == "c":
                print(f"\n{YELLOW}--- SỔ TAY MANH MỐI ---{RESET}")
                for cid in found_clues:
                    ci = clues_db[cid]
                    print(f" • {BOLD}{ci['ClueName']}{RESET}: {ci['SummaryText']}")
                continue
            if cmd.isdigit() and 1 <= int(cmd) <= len(options):
                cur_id = options[int(cmd) - 1]
            else:
                print(f"{RED}Lựa chọn không hợp lệ, thử lại nhé!{RESET}")


if __name__ == "__main__":
    main()
