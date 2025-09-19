from fastapi import FastAPI
from models import HybridArabicNameMatcher, ArabicNameDatabase
from similarity import custom_edit_distance
from config import phonetic_similarity_map, form_similarity_maps, keyboard_similarity

app = FastAPI()
print("Phonetic map:", list(phonetic_similarity_map.items())[:3])
print("Form maps:", {k: list(v.items())[:3] for k,v in form_similarity_maps.items()})
print("Keyboard similarity:", list(keyboard_similarity.items())[:3])


# Initialize matcher and load model once
matcher = HybridArabicNameMatcher(
    custom_edit_distance_func=lambda n1, n2: custom_edit_distance(
        n1, n2,
        phonetic_map=phonetic_similarity_map,
        form_maps=form_similarity_maps,
        keyboard_map=keyboard_similarity
    )
)
matcher.load_model("saved_models/best_hybrid_arabic_matcher1.pth")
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

if __name__ == "__main__":
    test_names = [
        ("أحمد علي محمد", "احمد علي محمد"),
        ("سارة فاطمة علي", "سارة فاطمه علي"),
        ("خالد بن يوسف", "خالد بن يوسف"),
        ("نور الدين محمود", "نورالدين محمود"),
        ("محمد سعيد علي", "محمد سعید علي")
    ]

    for n1, n2 in test_names:
        sim, _ = custom_edit_distance(n1, n2,
                                     phonetic_map=phonetic_similarity_map,
                                     form_maps=form_similarity_maps,
                                     keyboard_map=keyboard_similarity)
        match = sim > 0.69
        print(f"{n1} vs {n2} => similarity: {sim:.6f}, match: {match}")