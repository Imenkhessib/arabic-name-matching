# translit_infer.py
import pickle
import numpy as np
from pathlib import Path
from tensorflow.keras.preprocessing.sequence import pad_sequences

# Paths relative to project root
BASE = Path(__file__).resolve().parent
MODEL_PATH = BASE / "saved_models" / "transliteration" / "seq2seq_finetuned.keras"
LATIN_TOK_PATH = BASE / "saved_models" / "transliteration" / "latin_tokenizer.pkl"
ARABIC_TOK_PATH = BASE / "saved_models" / "transliteration" / "arabic_tokenizer.pkl"

# Globals for lazy loading
_model = None
latin_tokenizer = None
arabic_tokenizer = None
id2word = None
START_TOKEN = None
END_TOKEN = None

def _ensure_loaded():
    global _model, latin_tokenizer, arabic_tokenizer, id2word, START_TOKEN, END_TOKEN
    if _model is not None:
        return

    from tensorflow.keras.models import load_model
    _model = load_model(MODEL_PATH)

    with open(LATIN_TOK_PATH, "rb") as f:
        latin_tokenizer = pickle.load(f)
    with open(ARABIC_TOK_PATH, "rb") as f:
        arabic_tokenizer = pickle.load(f)

    id2word = {v: k for k, v in arabic_tokenizer.word_index.items()}
    id2word[0] = "<PAD>"

    START_TOKEN = arabic_tokenizer.word_index.get("§", 2)
    END_TOKEN = arabic_tokenizer.word_index.get("¤", 3)

def greedy_decode(name: str, max_len: int = 30) -> str:
    _ensure_loaded()
    seq = latin_tokenizer.texts_to_sequences([name])
    seq = pad_sequences(seq, maxlen=30, padding="post")
    enc_input = np.array(seq)
    dec_input = np.array([[START_TOKEN]])
    preds = []
    for _ in range(max_len):
        output = _model.predict([enc_input, dec_input], verbose=0)
        next_id = np.argmax(output[0, -1, :])
        if next_id == END_TOKEN:
            break
        preds.append(next_id)
        dec_input = np.hstack([dec_input, [[next_id]]])
    return "".join(id2word.get(i, "") for i in preds if i in id2word).strip()

def transliterate(name: str, use_dummy: bool = False) -> str:
    if use_dummy:
        return name
    return greedy_decode(name)
