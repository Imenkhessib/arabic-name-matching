from fastapi import FastAPI
from models import HybridArabicNameMatcher, ArabicNameDatabase
from similarity import custom_edit_distance
import translit_infer
from pydantic import BaseModel
from typing import List
import math


from config import phonetic_similarity_map, form_similarity_maps, keyboard_similarity

app = FastAPI()

# Initialize matcher and load model once
matcher = HybridArabicNameMatcher(
    custom_edit_distance_func=lambda n1, n2: custom_edit_distance(
        n1, n2,
        phonetic_map=phonetic_similarity_map,
        form_maps=form_similarity_maps,
        keyboard_map=keyboard_similarity
    )
)
matcher.load_model("saved_models/best_hybrid_arabic_matcher.pth")
db = ArabicNameDatabase(matcher)
db.add_names(["علي", "أحمد", "أمينة"])

@app.get("/predict")
def predict(name1: str, name2: str, threshold: float = 0.69):
    score, is_match = matcher.predict(name1, name2, threshold=threshold)
    return {"name1": name1, "name2": name2, "similarity_score": score, "is_match": is_match}

@app.get("/search")
def search(query: str, top_k: int = 5, threshold: float = 0.3):
    results = db.search(query, top_k=top_k, threshold=threshold)
    return results

# ---------------- NEW CODE ----------------
class Candidate(BaseModel):
    id: int | None = None
    name: str | None = None

class RankRequest(BaseModel):
    query: str
    candidates: List[Candidate]
    top_k: int = 10
    threshold: float = 0.3

class RankedItem(BaseModel):
    id: int
    name: str
    score: float

@app.post("/api/rank", response_model=List[RankedItem])
def rank(req: RankRequest):
    out: list[dict] = []
    print(f"[rank] q='{req.query}' candidates={len(req.candidates)} top_k={req.top_k} thr={req.threshold}")

    # >>> choose how to interpret the model output:
    MODEL_RETURNS = "distance"   # change to "similarity" if your logs show it's already similarity

    for idx, c in enumerate(req.candidates[:300]):
        nm = (c.name or "").strip()
        if not nm:
            continue

        try:
            raw, _ignored = matcher.predict(req.query, nm, threshold=1.0)  # NO gating by model
            raw_f = float(raw)
        except Exception as e:
            print("[rank] skip:", nm, "err:", e)
            continue

        # Log a few samples so we see what the model returns
        if idx < 10:
            print(f"  raw_score={raw_f} for '{nm}'")

        # ---- convert to similarity in [0..1]
        if MODEL_RETURNS == "distance":
            # common cases: distance is 0..1 or 0..100
            if 0.0 <= raw_f <= 1.0:
                sim = 1.0 - raw_f
            elif 0.0 <= raw_f <= 100.0:
                sim = 1.0 - (raw_f / 100.0)
            else:
                # unknown scale: clamp after a naive invert
                sim = 1.0 - raw_f
        else:  # MODEL_RETURNS == "similarity"
            # if model already returns similarity
            if 0.0 <= raw_f <= 1.0:
                sim = raw_f
            elif 0.0 <= raw_f <= 100.0:
                sim = raw_f / 100.0
            else:
                sim = raw_f

        # clamp and filter by threshold
        if not math.isfinite(sim):
            sim = 0.0
        sim = max(0.0, min(1.0, sim))

        if sim >= req.threshold:
            out.append({"id": c.id, "name": nm, "score": sim})

    out.sort(key=lambda x: x["score"], reverse=True)
    return out[: max(1, min(req.top_k, len(out)))]


if __name__ == "__main__":
    test_names = [
        ("أحمد علي محمد", "احمد علي محمد"),
        ("سارة فاطمة علي", "سارة فاطمه علي"),
        ("خالد بن يوسف", "خالد بن يوسف"),
        ("نور الدين محمود", "نورالدين محمود"),
        ("محمد سعيد علي", "محمد سعید علي")
    ]

    for n1, n2 in test_names:
        sim, match = matcher.predict(n1, n2, threshold=0.69)
        print(f"{n1} vs {n2} => similarity: {sim:.4f}, match: {match}")

@app.get("/transliterate")
def transliterate_endpoint(name: str):
    arabic_name = translit_infer.transliterate(name)
    return {"latin_name": name, "arabic_name": arabic_name}
