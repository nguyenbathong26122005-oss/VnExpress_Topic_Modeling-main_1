import pandas as pd
import numpy as np
import gensim
from pathlib import Path
from underthesea import word_tokenize


BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "lda" / "lda_model.model"
DICT_PATH = BASE_DIR / "models" / "lda" / "id2word.dictionary"
DATA_PATH = BASE_DIR / "data" / "processed" / "clean_data.csv"


print("Đang tải dữ liệu & mô hình...")
df = pd.read_csv(DATA_PATH)
lda_model = gensim.models.LdaModel.load(str(MODEL_PATH))
dictionary = gensim.corpora.Dictionary.load(str(DICT_PATH))


def cosine_similarity(vec_a, mat_b):
    """
    Tính cosine similarity giữa 1 vector và ma trận vector.
    vec_a: np.ndarray (1, n)
    mat_b: np.ndarray (m, n)
    return: np.ndarray (m,)
    """
    vec_a = np.asarray(vec_a)
    mat_b = np.asarray(mat_b)

    a_norm = np.linalg.norm(vec_a)
    b_norm = np.linalg.norm(mat_b, axis=1)
    dot = np.dot(mat_b, vec_a)
    return dot / (b_norm * a_norm + 1e-10)


def get_topic_vector(text):
    if not isinstance(text, str) or not text.strip():
        return np.zeros(lda_model.num_topics)
    tokens = word_tokenize(text.lower(), format="text").split()
    bow = dictionary.doc2bow(tokens)
    topic_dist = lda_model.get_document_topics(bow, minimum_probability=0)
    return np.array([prob for _, prob in topic_dist])

print("Đang tính vector chủ đề cho toàn bộ bài viết...")
df["topic_vector"] = df["clean_text"].apply(get_topic_vector)

def recommend_articles(input_text, df, top_n=5):
    input_vec = get_topic_vector(input_text)
    matrix = np.vstack(df["topic_vector"].to_numpy())
    sims = cosine_similarity(input_vec, matrix)
    top_idx = np.argsort(sims)[::-1][:top_n]
    return df.iloc[top_idx][["title", "category", "clean_text"]], sims[top_idx]

if __name__ == "__main__":
    print("\n=== GỢI Ý BÀI VIẾT TƯƠNG TỰ (LDA + NumPy) ===")
    text_input = input("Nhập nội dung hoặc tiêu đề bài báo: ").strip()

    recs, scores = recommend_articles(text_input, df, top_n=5)

    print("\nCác bài viết tương tự nhất:\n")
    for i, (row, score) in enumerate(zip(recs.itertuples(), scores), start=1):
        print(f"{i}. [{row.category}] {row.title}  ({score:.2%})")