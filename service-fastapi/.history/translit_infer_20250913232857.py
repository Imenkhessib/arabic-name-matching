# translit_infer.py
import numpy as np
import pickle
from pathlib import Path

# Optional: keep TF imports inside the loader so the module can be imported even if TF isn't installed
_model = None
_latin_tokenizer = None
_arabic_tokenizer = None
_id2word = None
_START_TOKEN = None
_END_TOKEN = None

# Local relative paths
ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "models" / "seq2seq_finetuned.keras"
LATIN_TOK_PATH = ROOT / "models" / "latin_tokenizer.pkl"
ARABIC_TOK_PATH = ROOT / "models" / "arabic_tokenizer.pkl"

def _ensure_loaded():
    global _model, _latin_tokenizer, _arabic_tokenizer, _id2word, _START_TOKEN, _END_TOKEN
    if _model is not None:
        return
    # Delayed imports for faster app startup
    from tensorflow.keras.models import load_model
    from tensorflow.keras.preprocessing.sequence import pad_sequences

    # Load model & tokenizers
    _model = load_model(str(MODEL_PATH))
    with open(LATIN_TOK_PATH, "rb") as f:
        _latin_tokenizer = pickle.load(f)
    with open(ARABIC_TOK_PATH, "rb") as f:
        _arabic_tokenizer = pickle.load(f)

    _id2word = {v: k for k, v in _arabic_tokenizer.word_index.items()}
    _id2word[0] = "<PAD>"
    _START_TOKEN = _arabic_tokenizer.word_index.get("§", 2)
    _END_TOKEN   = _arabic_tokenizer.word_index.get("¤", 3)

def greedy_decode(name: str, max_len: int = 30) -> str:
    _ensure_loaded()
    from tensorflow.keras.preprocessing.sequence import pad_sequences

    seq = _latin_tokenizer.texts_to_sequences([name])
    seq = pad_sequences(seq, maxlen=30, padding='post')
    enc_input = np.array(seq)
    dec_input = np.array([[_START_TOKEN]], dtype=np.int32)

    preds = []
    for _ in range(max_len):
        output = _model.predict([enc_input, dec_input], verbose=0)
        next_id = int(np.argmax(output[0, -1, :]))
        if next_id == _END_TOKEN:
            break
        preds.append(next_id)
        # append next_id to decoder input (teacher-forcing style greedy)
        dec_input = np.hstack([dec_input, [[next_id]]])

    return "".join(_id2word.get(i, "") for i in preds if i in _id2word).strip()

def transliterate(name: str) -> str:
    """Public API: Latin -> Arabic transliteration."""
    return greedy_decode(name)
