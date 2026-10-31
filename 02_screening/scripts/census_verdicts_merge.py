"""results/derived/review/verdict_*.json을 권위 판정파일 verdicts.json에 누적 병합한다."""
import glob, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import *

def main():
    target = os.path.join(DER, "verdicts.json")
    merged = load(target) if os.path.exists(target) else {}
    files = sorted(glob.glob(os.path.join(DER, "review", "verdict_*.json")))
    changed = 0
    for path in files:
        rows = load(path)
        if not isinstance(rows, list):
            raise ValueError(f"verdict batch must be a list: {path}")
        for row in rows:
            uid = row.pop("uid")
            if uid not in merged or merged[uid] != row:
                merged[uid] = row; changed += 1
    dump(merged, target)
    print(f"  판정 배치 {len(files)}개 · 누적 {len(merged)}건 · 변경 {changed}건")

if __name__ == "__main__": main()

