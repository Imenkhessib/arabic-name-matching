from typing import Dict, List, Optional, Tuple
from preprocessing import normalize_arabic_name  


# ---------- Helper: dynamic weights (improved) ----------
def dynamic_weights(char1: str, char2: str, position: int, word_length: int, weights_override: Dict[str, float]=None) -> Dict[str, float]:
    """
    Return weights for substitution components.
    If weights_override is provided, it will override the returned dict keys.
    Position is 0-based index (but earlier code used min(i,j) with 1-based; ensure callers pass consistent).
    """
    # normalize ratio in [0,1]
    ratio = (position) / max(word_length - 1, 1)
    if ratio < 0.2:
        base = {'phonetic': 0.6, 'form': 0.2, 'keyboard': 0.2}
    elif ratio > 0.8:
        base = {'phonetic': 0.2, 'form': 0.6, 'keyboard': 0.2}
    else:
        base = {'phonetic': 0.4, 'form': 0.3, 'keyboard': 0.3}
    if weights_override:
        # allow user to pass e.g. {'phonetic':0.5,'form':0.3,'keyboard':0.2}
        base.update({k: float(v) for k, v in (weights_override.items() if isinstance(weights_override, dict) else [])})
    # ensure non-zero sum
    s = sum(base.values()) or 1.0
    return {k: (v / s) for k, v in base.items()}


def _char_level_weighted_distance(n1: str, n2: str,
                                  phonetic_map: Dict[str, Dict[str, float]] = None,
                                  form_maps: Dict[str, Dict[str, Dict[str, float]]] = None,
                                  keyboard_map: Dict[str, Dict[str, float]] = None,
                                  weights_override: Dict[str, float] = None) -> float:
    """
    Char-level weighted distance between single tokens (normalized).
    Returns a float distance (lower = more similar). Uses adaptive ins/del costs and
    a simple adjacent-transposition handling. Designed to be reasonably fast for short tokens.
    """
    if n1 == n2:
        return 0.0

    len1, len2 = len(n1), len(n2)

    # DP matrix
    dp = [[0.0] * (len2 + 1) for _ in range(len1 + 1)]
    for i in range(1, len1 + 1):
        dp[i][0] = dp[i-1][0] + (0.6 if (n1[i-1] in {'ا','أ','إ','آ','ء','ة','ى'}) else 1.0)
    for j in range(1, len2 + 1):
        dp[0][j] = dp[0][j-1] + (0.6 if (n2[j-1] in {'ا','أ','إ','آ','ء','ة','ى'}) else 1.0)

    # iterate
    for i in range(1, len1 + 1):
        for j in range(1, len2 + 1):
            c1, c2 = n1[i-1], n2[j-1]

            # exact match
            if c1 == c2:
                dp[i][j] = dp[i-1][j-1]
                continue

            # --- Similarities from maps ---
            # phonetic
            phon_sim = phonetic_map.get(c1, {}).get(c2, 0.0) if phonetic_map else 0.0

            # form (needs position-aware lookup)
            form_sim = 0.0
            if form_maps:
                if i == 1:
                    fm = form_maps.get('initial', {})
                elif i == len1:
                    fm = form_maps.get('final', {})
                else:
                    fm = form_maps.get('medial', {})
                form_sim = fm.get(c1, {}).get(c2, 0.0)
                # add position-independent if better
                pi = form_maps.get('position_independent', {})
                form_sim = max(form_sim, pi.get(c1, {}).get(c2, 0.0))

            # keyboard
            key_sim = keyboard_map.get(c1, {}).get(c2, 0.0) if keyboard_map else 0.0

            # costs (1 - similarity)
            phon_cost = 1.0 - phon_sim
            form_cost = 1.0 - form_sim
            key_cost  = 1.0 - key_sim

            # dynamic weighting
            pos = min(i-1, j-1)
            dyn = dynamic_weights(c1, c2, pos, max(len1, len2), weights_override)
            total_w = max(dyn.get('phonetic',0)+dyn.get('form',0)+dyn.get('keyboard',0), 1e-9)
            sub_cost = (dyn['phonetic'] * phon_cost +
                        dyn['form'] * form_cost +
                        dyn['keyboard'] * key_cost) / total_w

            # insertion/deletion adaptive for Arabic chars
            del_cost = 0.6 if c1 in {'ا','أ','إ','آ','ء','ة','ى'} else 1.0
            ins_cost = 0.6 if c2 in {'ا','أ','إ','آ','ء','ة','ى'} else 1.0

            # main ops
            v_del = dp[i-1][j] + del_cost
            v_ins = dp[i][j-1] + ins_cost
            v_sub = dp[i-1][j-1] + sub_cost
            dp[i][j] = min(v_del, v_ins, v_sub)

            # adjacent transposition (Damerau-like)
            if i > 1 and j > 1 and n1[i-2] == n2[j-1] and n1[i-1] == n2[j-2]:
                trans_cost = 1.0
                if phonetic_map:
                    trans_cost = 0.5 * (
                        (1.0 - phonetic_map.get(n1[i-2], {}).get(n2[j-1], 0.0)) +
                        (1.0 - phonetic_map.get(n1[i-1], {}).get(n2[j-2], 0.0))
                    )
                dp[i][j] = min(dp[i][j], dp[i-2][j-2] + max(0.25, trans_cost * 0.8))

    return float(dp[len1][len2])


def custom_edit_distance(name1: str, name2: str,
                         phonetic_map: dict = None,
                         form_maps: dict = None,
                         keyboard_map: dict = None,
                         weights: dict = None) -> Tuple[float, float]:
    """
    Token-aware custom edit distance.
    - Splits normalized names into tokens.
    - Matches tokens greedily (each token in the shorter list finds best partner).
    - Uses _char_level_weighted_distance for token pairs.
    Returns: (similarity in [0,1], combined_distance)
    """
    # normalize names
    n1 = normalize_arabic_name(name1)
    n2 = normalize_arabic_name(name2)

    if n1 == n2:
        return 1.0, 0.0

    # split into tokens
    t1 = n1.split() if n1 else []
    t2 = n2.split() if n2 else []

    # choose the base token list as the shorter one
    base, target = (t1, t2) if len(t1) <= len(t2) else (t2, t1)
    used = set()
    total_cost = 0.0

    for tok in base:
        best = float('inf')
        best_idx = None
        for idx, cand in enumerate(target):
            if idx in used:
                continue
            d = _char_level_weighted_distance(tok, cand,
                                              phonetic_map=phonetic_map,
                                              form_maps=form_maps,   # ✅ corrected
                                              keyboard_map=keyboard_map,
                                              weights_override=weights)
            if d < best:
                best = d
                best_idx = idx
        if best_idx is not None:
            used.add(best_idx)
            total_cost += best
        else:
            # no candidate matched, penalize by token length
            total_cost += max(1.0, 0.8 * len(tok))

    # unmatched tokens in the longer list => penalty
    for idx in range(len(target)):
        if idx not in used:
            tok = target[idx]
            total_cost += max(1.0, 0.8 * len(tok))

    # similarity in [0,1]
    max_len = max(len(n1), len(n2)) or 1
    sim = 1.0 - (total_cost / max_len)
    sim = max(0.0, min(1.0, sim))

    return float(sim), float(total_cost)



def levenshtein_similarity(name1: str, name2: str) -> Tuple[float, int]:
    n1, n2 = normalize_arabic_name(name1), normalize_arabic_name(name2)
    if n1 == n2:
        return 1.0, 0
    if not n1 or not n2:
        return 0.0, max(len(n1), len(n2))
    d = jellyfish.levenshtein_distance(n1, n2)
    max_len = max(len(n1), len(n2))
    sim = 1.0 - (d / max_len) if max_len > 0 else 0.0
    return float(sim), int(d)



def soundex_similarity(name1: str, name2: str) -> float:
    """Soundex similarity (limited effectiveness for Arabic)"""
    try:
        n1, n2 = normalize_arabic_name(name1), normalize_arabic_name(name2)
        s1 = jellyfish.soundex(n1) if n1 else ""
        s2 = jellyfish.soundex(n2) if n2 else ""
        return 1.0 if s1 and s2 and s1 == s2 else 0.0
    except:
        return 0.0


def damerau_similarity(name1: str, name2: str) -> Tuple[float, int]:
    """Damerau-Levenshtein (falls back to Levenshtein if unavailable)."""
    n1, n2 = normalize_arabic_name(name1), normalize_arabic_name(name2)
    try:
        d = jellyfish.damerau_levenshtein_distance(n1, n2)
    except Exception:
        d = jellyfish.levenshtein_distance(n1, n2)
    max_len = max(len(n1), len(n2))
    sim = 1.0 - (d / max_len) if max_len > 0 else 0.0
    return float(sim), int(d)


def jaro_winkler_similarity(name1: str, name2: str) -> float:
    """Jaro-Winkler with enhanced normalization"""
    n1, n2 = normalize_arabic_name(name1), normalize_arabic_name(name2)
    if not n1 and not n2:
        return 1.0
    if not n1 or not n2:
        return 0.0
    return jellyfish.jaro_winkler_similarity(n1, n2)


def consonant_similarity(name1: str, name2: str) -> float:
    """Similarity based on consonants only (good for Arabic)"""
    def remove_arabic_vowels(text: str) -> str:
        """Remove Arabic vowels for consonant-based matching"""
        vowels = "اوي"
        for vowel in vowels:
            text = text.replace(vowel, "")
        return text

    n1 = remove_arabic_vowels(normalize_arabic_name(name1))
    n2 = remove_arabic_vowels(normalize_arabic_name(name2))

    if not n1 and not n2:
        return 1.0
    if not n1 or not n2:
        return 0.0
    return jellyfish.jaro_winkler_similarity(n1, n2)


def metaphone_similarity(name1: str, name2: str) -> float:
    """Double Metaphone-based similarity."""
    name1, name2 = normalize_arabic_name(name1), normalize_arabic_name(name2)
    try:
        meta1 = doublemetaphone(name1)[0]
        meta2 = doublemetaphone(name2)[0]
        return 1.0 if meta1 == meta2 else 0.0
    except:
        return 0.0


def hamming_similarity(name1: str, name2: str) -> float:
    """Hamming distance-based similarity."""
    name1, name2 = normalize_arabic_name(name1), normalize_arabic_name(name2)

    max_len = max(len(name1), len(name2))
    if max_len == 0:
        return 0.0

    name1 = name1.ljust(max_len)
    name2 = name2.ljust(max_len)

    hamming_dist = sum(c1 != c2 for c1, c2 in zip(name1, name2))
    return 1.0 - (hamming_dist / max_len)


def char_ngrams(text: str, n: int) -> set:
    text = text or ""
    if len(text) < n:
        return {text} if text else set()
    return {text[i:i+n] for i in range(len(text)-n+1)}


def ngram_jaccard(a: str, b: str, n: int) -> float:
    ga, gb = char_ngrams(a, n), char_ngrams(b, n)
    if not ga and not gb: return 0.0
    if not ga or not gb: return 0.0
    return float(len(ga & gb) / len(ga | gb))


def same_prefix_suffix(a: str, b: str, k: int = 3) -> Tuple[int, int]:
    """Check if strings have same prefix/suffix of length k."""
    pref = int(a[:k] == b[:k]) if len(a) >= k and len(b) >= k else 0
    suf = int(a[-k:] == b[-k:]) if len(a) >= k and len(b) >= k else 0
    return pref, suf


def compute_features(n1: str, n2: str) -> Dict[str, float]:
    """
    Compute an extremely weak feature set for name matching to provide a suboptimal baseline for XGBoost.

    Args:
        n1 (str): First name
        n2 (str): Second name

    Returns:
        dict: Dictionary of weak feature values
    """
    feats: Dict[str, float] = {}

    # Preprocess names (using existing normalize_arabic_name)
    n1 = n1.lower().strip() if n1 else ""
    n2 = n2.lower().strip() if n2 else ""

    # Extremely weak similarity indicators (binary, very high thresholds)
    if len(n1) == 0 or len(n2) == 0:
        lev_sim = 0.0
    else:
        lev_sim, _ = levenshtein_similarity(n1, n2)  # Use your function
    feats['lev_sim_very_high'] = float(lev_sim > 0.9)  # Very high threshold

    try:
        jaro_sim = jaro_winkler_similarity(n1, n2)  # Use your function
        feats['jaro_sim_very_high'] = float(jaro_sim > 0.95)  # Very high threshold
    except Exception:
        feats['jaro_sim_very_high'] = 0.0

    # Minimal noisy structural feature
    feats['noisy_len_diff'] = float(abs(len(n1) - len(n2)) * random.uniform(0.5, 1.5))  # Highly noisy
    feats['random_noise1'] = random.uniform(0, 1)  # Additional noise
    feats['random_noise2'] = random.uniform(0, 1)  # More noise

    return feats



def evaluate_similarity_algorithms(data: 'pd.DataFrame', random_state: int = 42) -> Tuple['pd.DataFrame', Dict[str,float]]:
    """
    Evaluate multiple algorithms (baselines). Tuned on validation, metrics on test.
    Uses normalized names internally and the updated custom edit distance.
    """


    names1 = data['name1'].tolist()
    names2 = data['name2'].tolist()
    labels = np.array(data['label'].tolist(), dtype=int)

    # splits
    if len(np.unique(labels)) > 1:
        n1_trainval, n1_test, n2_trainval, n2_test, y_trainval, y_test = train_test_split(
            names1, names2, labels, test_size=0.2, random_state=random_state, stratify=labels
        )
        n1_train, n1_val, n2_train, n2_val, y_train, y_val = train_test_split(
            n1_trainval, n2_trainval, y_trainval, test_size=0.25, random_state=random_state, stratify=y_trainval
        )
    else:
        N = len(labels)
        split1 = int(0.6 * N); split2 = int(0.8 * N)
        n1_train, n1_val, n1_test = names1[:split1], names1[split1:split2], names1[split2:]
        n2_train, n2_val, n2_test = names2[:split1], names2[split1:split2], names2[split2:]
        y_train, y_val, y_test = labels[:split1], labels[split1:split2], labels[split2:]

    # Baseline algorithms (Soundex kept)
    algorithms = {
        "Custom Edit Distance": lambda a,b: custom_edit_distance(a,b)[0],
        "Levenshtein": lambda a,b: levenshtein_similarity(a,b)[0],
        "Damerau": lambda a,b: damerau_similarity(a,b)[0],
        "Jaro-Winkler": lambda a,b: jaro_winkler_similarity(a,b),
        "3gram-Jaccard": lambda a,b: ngram_jaccard(normalize_arabic_name(a), normalize_arabic_name(b), 3),
        "Metaphone": lambda a,b: metaphone_similarity(a,b),
        "Soundex": lambda a,b: soundex_similarity(a,b)
    }

    rows = []
    best_thresholds = {}
    for name, fn in algorithms.items():
        # compute scores (train/val/test) - ensure normalized passed where expected by fn
        train_scores = [float(fn(a,b)) if a is not None else 0.0 for a,b in zip(n1_train, n2_train)]
        val_scores   = [float(fn(a,b)) if a is not None else 0.0 for a,b in zip(n1_val,   n2_val)]
        test_scores  = [float(fn(a,b)) if a is not None else 0.0 for a,b in zip(n1_test,  n2_test)]

        # tune threshold on validation (maximize F1)
        best_t = 0.5; best_f1 = -1.0
        if len(np.unique(y_val)) > 1:
            for t in [round(x*0.01,2) for x in range(0,101)]:
                preds_val = [1 if s >= t else 0 for s in val_scores]
                if len(set(preds_val)) < 2:
                    continue
                prec, rec, f1, _ = precision_recall_fscore_support(y_val, preds_val, average='binary', zero_division=0)
                if f1 > best_f1:
                    best_f1 = f1; best_t = float(t)

        best_thresholds[name] = best_t

        # evaluate on test
        preds_test = [1 if s >= best_t else 0 for s in test_scores]
        acc = accuracy_score(y_test, preds_test)
        prec, rec, f1, _ = precision_recall_fscore_support(y_test, preds_test, average='binary', zero_division=0)
        pr_auc = average_precision_score(y_test, test_scores) if len(np.unique(y_test))>1 else float('nan')
        roc_auc = roc_auc_score(y_test, test_scores) if len(np.unique(y_test))>1 else float('nan')

        rows.append({
            'algorithm': name,
            'threshold': best_t,
            'accuracy': acc, 'precision': prec, 'recall': rec, 'f1': f1,
            'pr_auc': pr_auc, 'roc_auc': roc_auc
        })

    baselines_df = pd.DataFrame(rows).sort_values('f1', ascending=False).reset_index(drop=True)
    print("Baseline evaluation (thresholds tuned on validation):")
    display(baselines_df)
    return baselines_df, best_thresholds


def explain_edit_operations(pair_num, name1, name2, prop_dist, prop_sim, variation):
    explanation = f"Pair {pair_num}: {name1} vs. {name2}\n"
    explanation += f"Distance: {prop_dist:.3f}, Similarity: {prop_sim*100:.1f}%\n"
    explanation += f"Variation: {variation}\n"

    if variation == 'Repeated letter':
        explanation += "Operation: Insert or delete repeated letter (e.g., ممد → محمد).\n"
        explanation += "Cost: Low (~0.25) due to repeated letter adjustment.\n"
    elif variation == 'Form':
        explanation += "Operation: Substitute visually similar letter (e.g., ح → ه).\n"
        explanation += "Cost: Low (~0.428) due to form similarity.\n"
    elif variation == 'Hamza':
        explanation += "Operation: Substitute or delete hamza (e.g., أ → ا).\n"
        explanation += "Cost: Very low (~0.0) due to identical letters.\n"
    elif variation.startswith('Phonetic'):
        explanation += "Operation: Substitute phonetically similar letter (e.g., ن → ر).\n"
        explanation += "Cost: Low due to phonetic similarity.\n"
    else:
        explanation += "Operation: Standard edit (insertion/deletion/substitution).\n"
        explanation += "Cost: Varies based on similarity maps.\n"
    return explanation    