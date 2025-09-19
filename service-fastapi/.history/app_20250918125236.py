from fastapi import FastAPI
from models import HybridArabicNameMatcher, ArabicNameDatabase
from similarity import custom_edit_distance
import translit_infer
from pydantic import BaseModel
from typing import List
from fastapi import FastAPI
from models import HybridArabicNameMatcher, ArabicNameDatabase
from similarity import custom_edit_distance
import translit_infer
from pydantic import BaseModel
from typing import List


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
    out = []
    for c in req.candidates:
        score, is_match = matcher.predict(req.query, c.name, threshold=req.threshold)
        if is_match:
            out.append({"id": c.id, "name": c.name, "score": float(score)})
    out.sort(key=lambda x: x["score"], reverse=True)
    return out[: req.top_k]    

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
    out = []
    for c in req.candidates:
        score, is_match = matcher.predict(req.query, c.name, threshold=req.threshold)
        if is_match:
            out.append({"id": c.id, "name": c.name, "score": float(score)})
    out.sort(key=lambda x: x["score"], reverse=True)
    return out[: req.top_k]    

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
