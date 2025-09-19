import requests
from collections import defaultdict

BASE = "http://localhost:8000/predict"
DEFAULT_THRESHOLD = 0.69  # None = let server/model pick best_threshold; set a float to override

def predict_pair(n1, n2, threshold=DEFAULT_THRESHOLD):
    params = {"name1": n1, "name2": n2}
    if threshold is not None:
        params["threshold"] = threshold
    r = requests.get(BASE, params=params, timeout=10)
    r.raise_for_status()
    return r.json()

TESTS = {
    "diacritics_and_forms": [
        ("فاطمة", "فاطمه", 1),
        ("إبراهيم", "ابراهيم", 1),
        ("أسماء", "اسماء", 1),
        ("يحيى", "يحيا", 0),
        ("آمنة", "امنة", 1),
    ],
    "hamza_alef_variants": [
        ("رؤوف", "روف", 0),
        ("مسؤول", "مسئول", 1),
        ("أحمد", "احمد", 1),
        ("إيمان", "ايمان", 1),
        ("آلاء", "الاء", 1),
    ],
    "taa_marbuta_haa": [
        ("خديجة", "خديجه", 1),
        ("حسنات", "حسنه", 0),
        ("ثمره", "ثمرة", 1),
    ],
    "spacing_and_order": [
        ("عبد الله", "عبدالله", 1),
        ("عبدالرحمن", "عبد الرحمن", 1),
        ("نور الدين", "نورالدين", 1),
        ("محمد علي", "علي محمد", 0),
        ("أحمد بن يوسف", "أحمد يوسف", 1),
    ],
    "prefixes_titles_particles": [
        ("أبو بكر", "ابوبكر", 1),
        ("ابن سينا", "ابن سينا", 1),
        ("السيد أحمد", "أحمد", 1),
        ("عبد القادر", "عبدالقادر", 1),
        ("بنت حسين", "حسين", 0),
    ],
    "keyboard_typos": [
        ("محمد", "محمد", 1),
        ("سارة", "ساره", 1),
        ("عبدالرحمن", "عبدالرحمان", 1),
        ("علي", "علئ", 1),
    ],
    "compound_vs_simple": [
        ("محمد أحمد", "محمد", 0),
        ("محمد أحمد علي", "محمد أحمد", 1),
        ("طارق بن زياد", "طارق زياد", 1),
    ],
    "clear_non_matches": [
        ("يوسف علي", "محمد حسن", 0),
        ("هند", "خالد", 0),
        ("ليلى", "سعاد", 0),
    ]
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

    # Optional: compute simple metrics on the labeled pairs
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
