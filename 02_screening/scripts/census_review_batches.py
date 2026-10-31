"""미판정 후보를 사람이 검토할 수 있는 JSON 배치로 나눈다."""
import os, re, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *

def main():
    size = int(sys.argv[sys.argv.index("--size") + 1]) if "--size" in sys.argv else 40
    tag = sys.argv[sys.argv.index("--tag") + 1] if "--tag" in sys.argv else TODAY
    tiers = (sys.argv[sys.argv.index("--tiers") + 1] if "--tiers" in sys.argv else "T1,T2").split(",")
    corpus = {x["uid"]: x for x in load(os.path.join(DER, "corpus.json"))["records"]}
    screen = load(os.path.join(DER, "screen.json"))["rows"]
    verdict_path = os.path.join(DER, "verdicts.json")
    verdicts = load(verdict_path) if os.path.exists(verdict_path) else {}
    outdir = os.path.join(DER, "review"); os.makedirs(outdir, exist_ok=True)
    # 판정이 늘어 배치 수가 줄 때 오래된 마지막 배치가 남지 않도록 파생 배치만 재생성한다.
    for filename in os.listdir(outdir):
        if filename.startswith(f"batch_{tag}_") and filename.endswith(".json"):
            os.remove(os.path.join(outdir, filename))
    total_batches = 0
    for tier in tiers:
        rows = [x for x in screen if x["tier"] == tier and x["uid"] not in verdicts]
        rows.sort(key=lambda x: (-(x.get("year") or 0), -(x.get("cited") or 0), x["uid"]))
        for start in range(0, len(rows), size):
            batch = []
            for hit in rows[start:start + size]:
                row = corpus[hit["uid"]]
                abstract = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", row.get("abstract") or "")).strip()
                batch.append({"uid": hit["uid"], "tier": tier, "datasets": hit["datasets"],
                              "outcome_terms": hit["outcomes"], "ml_terms": hit["ml"],
                              "prediction_terms": hit["prediction"], "temporal_terms": hit["temporal"],
                              "year": row.get("year"), "journal": row.get("journal"), "title": row.get("title"),
                              "abstract": abstract[:5000] or None, "keywords": (row.get("keywords") or [])[:20],
                              "sources": row.get("sources"), "epmc_layer": row.get("epmc_layer")})
            number = start // size + 1
            dump(batch, os.path.join(outdir, f"batch_{tag}_{tier}_{number:03d}.json")); total_batches += 1
        print(f"  {tier}: {len(rows)}건, {(len(rows)+size-1)//size}배치")
    print(f"  총 {total_batches}배치")

if __name__ == "__main__": main()
