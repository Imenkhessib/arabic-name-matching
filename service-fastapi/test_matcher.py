from app import matcher  # reuse the matcher you already set up

# Hard test cases
test_pairs = [
    ("أحمد", "احمد"),
    ("خالد", "خالـد"),
    ("علي", "عليّ"),
    ("أمينة", "امين"),
    ("سعيد", "سعید"),
    ("نور", "نورالدين"),
    ("محمد", "محمّد"),
    ("فاطمة", "فاطمه"),
    ("يوسف", "يوسف"),
    ("زينب", "زيناب"),
]

# Run the matcher
for name1, name2 in test_pairs:
    score, is_match = matcher.predict(name1, name2, threshold=0.69)
    print(f"{name1} vs {name2} => similarity: {score:.6f}, match: {is_match}")
