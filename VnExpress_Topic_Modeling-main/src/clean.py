import pandas as pd
import re
from pathlib import Path
from underthesea import word_tokenize
from tqdm import tqdm

CURRENT_DIR = Path(__file__).resolve().parent
BASE_DIR = CURRENT_DIR.parent if CURRENT_DIR.name == "src" else CURRENT_DIR.parent.parent

INPUT_FILE = BASE_DIR / "data" / "raw" / "data_rss.csv"
OUTPUT_DIR = BASE_DIR / "data" / "processed"
OUTPUT_FILE = OUTPUT_DIR / "clean_data.csv"

STOPWORDS_FILE = BASE_DIR / "src" / "utils" / "vn_stopwords.txt"


def load_stopwords(path):
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            return set(line.strip().replace(" ", "_") for line in f if line.strip())
    else:
        print(f"Cảnh báo: Không tìm thấy file stop words tại {path}")
        return set()

STOPWORDS = load_stopwords(STOPWORDS_FILE)

def clean_text(text):
    if not isinstance(text, str):
        return ""

    text = text.lower()
    text = re.sub(r"http\S+|www\S+", "", text)
    text = word_tokenize(text, format="text")
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\d+", " ", text)
    words = [w for w in text.split() if w not in STOPWORDS and len(w) > 1]
    return " ".join(words)


if __name__ == "__main__":
    if not INPUT_FILE.exists():
        print(f"Lỗi: Không tìm thấy file tại {INPUT_FILE}")
        exit()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(INPUT_FILE)
    print(f"\nKích thước ban đầu: {df.shape}")

    df = df.dropna(subset=["category", "title", "content"])
    df.drop_duplicates(subset=["title", "content"], inplace=True)
    df = df[df["content"].str.strip().str.len() > 20]

    df["full_text"] = df["title"].fillna("") + " " + df["description"].fillna("") + " " + df["content"]

    tqdm.pandas(desc="Đang làm sạch dữ liệu")

    df["clean_text"] = df["full_text"].progress_apply(clean_text)
    df = df[df["clean_text"].str.len() > 10]

    df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")

    print(f"\nHoàn thành! Số lượng sau khi lọc: {df.shape}")
    print(f"File lưu tại: {OUTPUT_FILE}")