"""공통 경로, HTTP, 정규화, ICU 데이터셋 사전."""
import json, os, re, time, unicodedata, urllib.parse, urllib.request

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(PROJ, "results", "raw")
DER = os.path.join(PROJ, "results", "derived")
REF = os.path.join(PROJ, "references")
MAILTO = os.environ.get("LITERATURE_REVIEW_EMAIL", "you@example.org")
UA = f"icu-ehr-survival-review/0.1 (mailto:{MAILTO})"
TODAY = time.strftime("%Y%m%d")

def secret_values(env_names, filenames=()):
    """환경변수/파일에서 한 줄씩 secret을 읽어 중복 제거한다. 값은 출력하지 않는다."""
    values = []
    for env_name in env_names:
        raw = os.environ.get(env_name, "").strip()
        if raw:
            values.extend(x.strip() for x in re.split(r"[,\n]", raw) if x.strip())
    for filename in filenames:
        if not os.path.exists(filename):
            continue
        for line in open(filename, encoding="utf-8"):
            value = line.strip()
            if not value or value.startswith("#"):
                continue
            if "=" in value:
                value = value.split("=", 1)[1].strip().strip("\"'")
            # 설명문/URL은 제외하고 한 토큰으로 된 key만 받는다.
            if len(value) >= 16 and not any(ch.isspace() for ch in value):
                values.append(value)
    return list(dict.fromkeys(values))

OPENALEX_API_KEYS = secret_values(
    ("OPENALEX_API_KEYS", "OPENALEX_API_KEY"),
    (os.path.join(PROJ, "OpenAlex-api.txt"),
     os.path.join(os.path.dirname(PROJ), "OpenAlex-api.txt")),
)
OPENALEX_API_KEY = OPENALEX_API_KEYS[0] if OPENALEX_API_KEYS else None
OPENALEX_HEADERS = ({"Authorization": f"Bearer {OPENALEX_API_KEY}"} if OPENALEX_API_KEY else {})

# 약어 오탐 가능성이 큰 PIC는 정식 명칭을 함께 확인하도록 screening에서 별도 처리한다.
DATASET_TERMS = [
    "MIMIC", "Medical Information Mart for Intensive Care",
    "eICU Collaborative Research Database", "eICU-CRD",
    "AmsterdamUMCdb", "Amsterdam University Medical Centers Database",
    "HiRID", "High time-resolution ICU dataset",
    "SICdb", "Salzburg Intensive Care database",
    "Pediatric Intensive Care database",
]

# 검색용 표기는 일반 동사 mimic의 대량 오탐을 피한다. MIMIC 단독은 ICU/EHR 문맥절로만 검색한다.
INDEX_TERMS = [
    "MIMIC-II", "MIMIC-III", "MIMIC-IV", "MIMIC-IV-ED", "MIMIC database", "MIMIC dataset",
    "Medical Information Mart for Intensive Care", "eICU Collaborative Research Database", "eICU-CRD",
    "AmsterdamUMCdb", "Amsterdam University Medical Centers Database", "HiRID",
    "High time-resolution ICU dataset", "SICdb", "Salzburg Intensive Care database",
    "Pediatric Intensive Care database",
]

def get(url, tries=5, raw=False, timeout=90, headers=None):
    h = {"User-Agent": UA}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h)
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                body = resp.read()
                return body if raw else json.loads(body)
        except Exception as exc:
            if i == tries - 1:
                raise
            delay = min(90, 5 * 2 ** i) if getattr(exc, "code", None) == 429 else 3 * (i + 1)
            time.sleep(delay)

def openalex_get(url, raw=False, timeout=90):
    """OpenAlex 요청. 한 key가 429이면 다음 key로 자동 전환한다."""
    if not OPENALEX_API_KEYS:
        return get(url, raw=raw, timeout=timeout)
    last = None
    for key in OPENALEX_API_KEYS:
        try:
            return get(url, tries=1, raw=raw, timeout=timeout,
                       headers={"Authorization": f"Bearer {key}"})
        except Exception as exc:
            last = exc
            if getattr(exc, "code", None) != 429:
                raise
    raise last

def q(value):
    return urllib.parse.quote(value, safe="")

def norm_doi(value):
    if not value:
        return None
    value = re.sub(r"^https?://(dx\.)?doi\.org/", "", value.strip().lower())
    return value or None

def norm_title(value):
    value = unicodedata.normalize("NFKD", value or "").lower()
    value = re.sub(r"<[^>]+>", " ", value)
    value = re.sub(r"[^a-z0-9 ]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()

STOP = {"a", "an", "the", "of", "in", "on", "for", "and", "or", "to", "with", "using",
        "from", "by", "among", "based", "via", "is", "are", "at", "as", "study", "data",
        "analysis", "intensive", "care", "patient", "patients", "prediction", "mortality"}

def bibkey(author, year, title):
    first = (author or "anon").split(" and ")[0].strip()
    if "," in first:
        last = first.split(",")[0]
    else:
        toks = first.split()
        last = toks[0] if len(toks) > 1 and re.fullmatch(r"[A-Z]{1,3}", toks[-1]) else (toks[-1] if toks else "anon")
    last = re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", last).encode("ascii", "ignore").decode().lower()) or "anon"
    word = next((w for w in norm_title(title).split() if w not in STOP and len(w) > 2), "paper")
    return f"{last}{year or 'nd'}{word}"

def dump(obj, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(obj, handle, ensure_ascii=False, indent=1)
    print(f"  saved {os.path.relpath(path, PROJ)}", flush=True)

def load(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)
