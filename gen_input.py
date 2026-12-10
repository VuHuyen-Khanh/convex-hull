import os
import random
import sys

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'codePY'))
from dLTest import GENERATORS

if __name__ == "__main__":
    if len(sys.argv) < 4 or sys.argv[2] not in GENERATORS:
        print("Cách dùng: python gen_input.py <n> <random|disk|circle> <file_ra> [seed]")
        sys.exit(1)
    n = int(sys.argv[1])
    loai = sys.argv[2]
    file_ra = sys.argv[3]
    random.seed(int(sys.argv[4]) if len(sys.argv) > 4 else 2026)   # seed cố định -> tạo lại được

    diem = GENERATORS[loai](n)
    thu_muc = os.path.dirname(file_ra)
    if thu_muc:
        os.makedirs(thu_muc, exist_ok=True)
    with open(file_ra, 'w', encoding='utf-8') as f:
        f.write(f"{n}\n")
        f.write("\n".join(f"{x} {y}" for x, y in diem))
        f.write("\n")
    print(f"Đã sinh {n} điểm loại '{loai}' vào {file_ra}")