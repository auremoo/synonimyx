from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "data" / "fr_word2vec_50k.bin"
TARGET_WORDS_PATH = BASE_DIR / "data" / "target_words.txt"
TOP_N_NEAREST = 1000
SCORE_PRECISION = 2
