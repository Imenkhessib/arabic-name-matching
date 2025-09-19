from collections import defaultdict
from fastapi.testclient import TestClient
from app import app   # <-- import your FastAPI app here

client = TestClient(app)
DEFAULT_THRESHOLD = 0.69

def predict_pair(n1, n2, threshold=DEFAULT_THRESHOLD):
    params = {"name1": n1, "name2": n2}
    if threshold is not None:
        params["threshold"] = threshold
    r = client.get("/predict", params=params)
    r.raise_for_status()
    return r.json()

# Same TESTS dict as before...
TESTS = {
    "diacritics_and_forms": [
        ("فاطمة", "فاطمه", 1),
        ("إبراهيم", "ابراهيم", 1),
        ("أسماء", "اسماء", 1),
        ("يحيى", "يحيا", 0),
        ("آمنة", "امنة", 1),
    ],
    # ... keep the rest unchanged ...
}

def main():
    results = []
    for bucket, pairs in TESTS.items():
        print(f"\n=== {bucket} ===")
        for n1, n2, label in pairs:
            res = predict_pair(n1, n2)
            score = res["similarity_score"]
            is_match = res["is_match"]
            print(f"{n1!r} vs {n2!r} -> score={score:.4f}, match={is_match}, label={label}")
            results.append((n1, n2, score, is_match, label))

    # compute metrics
    labeled = [r for r in results if r[4] is not None]
    if labeled:
        import numpy as np
        from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, confusion_matrix

        y_true = np.array([r[4] for r in labeled], dtype=int)
        y_pred = np.array([1 if r[3] else 0 for r in labeled], dtype=int)

        acc = accuracy_score(y_true, y_pred)
        f1  = f1_score(y_true, y_pred)
        pr  = precision_score(y_true, y_pred)
        rc  = recall_score(y_true, y_pred)
        cm  = confusion_matrix(y_true, y_pred)

        print("\n--- Overall labeled metrics ---")
        print(f"Accuracy: {acc:.3f} | Precision: {pr:.3f} | Recall: {rc:.3f} | F1: {f1:.3f}")
        print("Confusion Matrix:\n", cm)

if __name__ == "__main__":
    main()
