"""
Script de preparation du modele Word2Vec francais.

Telecharge les vecteurs fastText francais, filtre les 50 000 mots les plus
courants, et sauvegarde un modele compact.

Usage:
    python scripts/prepare_model.py
"""

import re
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
OUTPUT_PATH = DATA_DIR / "fr_word2vec_50k.bin"
FASTTEXT_URL = "https://dl.fbaipublicfiles.com/fasttext/vectors-crawl/cc.fr.300.vec.gz"
MAX_WORDS = 50000


def is_valid_word(word: str) -> bool:
    """Filtre les mots valides pour le jeu."""
    if len(word) < 2 or len(word) > 25:
        return False
    # Only alphabetic + accented chars, hyphens
    if not re.match(r"^[a-zàâäéèêëïîôùûüÿçœæ]+(?:-[a-zàâäéèêëïîôùûüÿçœæ]+)*$", word):
        return False
    return True


def main():
    import gensim.downloader as api
    from gensim.models import KeyedVectors
    import numpy as np

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    print("Telechargement du modele fastText francais...")
    print("(Cela peut prendre plusieurs minutes la premiere fois)")

    # Try to load from gensim's downloader first (smaller model)
    # If not available, fall back to loading from file
    try:
        print("Tentative de chargement via gensim-data (word2vec-google-news)...")
        print("On va plutot telecharger directement les vecteurs fastText francais.")
        raise Exception("Skip gensim-data, use fastText directly")
    except Exception:
        pass

    # Download fastText French vectors
    import urllib.request
    import gzip
    import tempfile

    gz_path = DATA_DIR / "cc.fr.300.vec.gz"

    if not gz_path.exists():
        print(f"Telechargement depuis {FASTTEXT_URL}...")
        print("(~1.2 Go, patience...)")
        urllib.request.urlretrieve(FASTTEXT_URL, str(gz_path), reporthook=_progress)
        print("\nTelechargement termine !")
    else:
        print(f"Fichier deja present: {gz_path}")

    print("Chargement et filtrage des vecteurs...")

    # Read the gz file and extract top N valid French words
    words = []
    vectors = []
    dim = None

    with gzip.open(str(gz_path), "rt", encoding="utf-8") as f:
        header = f.readline()
        parts = header.strip().split()
        total_words = int(parts[0])
        dim = int(parts[1])
        print(f"Modele source: {total_words} mots, {dim} dimensions")

        count = 0
        for line in f:
            if len(words) >= MAX_WORDS:
                break
            parts = line.rstrip().split(" ")
            word = parts[0].lower()
            if is_valid_word(word) and word not in {w for w in words}:
                try:
                    vec = np.array([float(x) for x in parts[1:]], dtype=np.float32)
                    if len(vec) == dim:
                        words.append(word)
                        vectors.append(vec)
                except ValueError:
                    continue
            count += 1
            if count % 100000 == 0:
                print(f"  Parcourus: {count}, retenus: {len(words)}")

    print(f"Mots retenus: {len(words)}")

    # Create KeyedVectors
    kv = KeyedVectors(vector_size=dim)
    kv.add_vectors(words, np.array(vectors))

    # Save
    kv.save(str(OUTPUT_PATH))
    print(f"Modele sauvegarde: {OUTPUT_PATH}")
    print(f"Taille: {OUTPUT_PATH.stat().st_size / 1024 / 1024:.1f} Mo")

    # Generate target words list (common, mid-length words, exclude grammar words)
    stop_words = {
        "dans", "pour", "avec", "plus", "tout", "fait", "bien", "aussi", "mais",
        "comme", "encore", "entre", "depuis", "avant", "apres", "quel", "cette",
        "autre", "sans", "sous", "vers", "chez", "donc", "alors", "leurs",
        "notre", "votre", "auquel", "duquel", "lequel", "dont", "quand",
        "parce", "ceux", "cela", "ceci", "sera", "sont", "avoir", "etre",
        "faire", "dire", "voir", "aller", "venir", "pouvoir", "vouloir",
        "devoir", "falloir", "savoir", "mettre", "prendre", "donner",
        "passer", "reste", "petit", "grand", "trois", "quatre", "cinq",
        "moins", "tres", "meme", "tant", "trop", "assez", "quelque",
        "chaque", "plusieurs", "certain", "aucun", "tous", "toute",
    }
    target_words = [w for w in words[:5000] if 4 <= len(w) <= 10 and w not in stop_words]
    target_path = DATA_DIR / "target_words.txt"
    with open(target_path, "w", encoding="utf-8") as f:
        for w in target_words:
            f.write(w + "\n")
    print(f"Mots cibles generes: {len(target_words)} mots -> {target_path}")


def _progress(block_num, block_size, total_size):
    downloaded = block_num * block_size
    pct = min(100, downloaded * 100 / total_size)
    mb = downloaded / 1024 / 1024
    total_mb = total_size / 1024 / 1024
    sys.stdout.write(f"\r  {mb:.0f}/{total_mb:.0f} Mo ({pct:.1f}%)")
    sys.stdout.flush()


if __name__ == "__main__":
    main()
