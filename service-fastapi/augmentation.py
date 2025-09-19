#generate typo (swap, repeat, delete characters)
def generate_typo(name):
  #if name is less than two characters or unknown it's useless to generate a typo
    if len(name) <= 1:
        return name
    #if the name contains multiple words we divide them and apply the typo on only one part
    #so that the name doesn't become distorted
    parts = name.split()
    if len(parts) > 1:
        # Multi‑word: only typo one part
        idx = random.randrange(len(parts))
        parts[idx] = generate_typo(parts[idx])
        return ' '.join(parts)

    typo_type = random.choice(['swap', 'repeat', 'delete'])
    # Pick pos from 1 .. len(name)-1, never 0
    #Ensures that the swap does not occur at the last character (to avoid out-of-range errors).
    pos = random.randrange(1, len(name))

    if typo_type == 'swap' and pos < len(name) - 1:
        # swap character at pos and pos+1
        return name[:pos] + name[pos+1] + name[pos] + name[pos+2:]

    if typo_type == 'repeat':
        # repeat the character at pos
        return name[:pos] + name[pos] + name[pos] + name[pos+1:]

    # delete character at pos
    return name[:pos] + name[pos+1:]


# -------------------- Keyboard Similarity --------------------







def generate_keyboard_variants(word, threshold=0.9, max_variants=5):
    variants = set()
    for i, char in enumerate(word):
        if char in keyboard_similarity and len(variants) < max_variants:
            replacements = [(sim_char, score) for sim_char, score in keyboard_similarity[char].items() if score >= threshold]
            if replacements:
                scores = [score for _, score in replacements]
                sim_char = random.choices([sim_char for sim_char, _ in replacements], weights=scores, k=1)[0]
                variant = word[:i] + sim_char + word[i+1:]
                variants.add(variant)
    return variants




def generate_phonetic_variants(word, similarity_map, threshold=0.8):
    variants = set()
    for i, char in enumerate(word):
        if char in similarity_map:
            for similar_char, cost in similarity_map[char].items():
                if cost >= threshold:
                    variant = word[:i] + similar_char + word[i+1:]
                    variants.add(variant)
    return variants



# Generate form variants based on the similarity map
def generate_form_variants(word, similarity_maps, threshold=0.8):
    variants = set()
    for i, char in enumerate(word):
        # Determine position
        if i == 0:
            position = 'initial'
        elif i == len(word) - 1:
            position = 'final'
        else:
            position = 'medial'

        # Check position-independent similarities first
        pos_maps = similarity_maps.get(position, {})
        independent_map = similarity_maps.get('position_independent', {})

        # Merge similarities
        all_similarities = defaultdict(float)
        all_similarities.update(pos_maps.get(char, {}))
        for other_char, sim in independent_map.get(char, {}).items():
            if sim > all_similarities.get(other_char, 0):
                all_similarities[other_char] = sim

        for similar_char, sim in all_similarities.items():
            if sim >= threshold:
                variant = word[:i] + similar_char + word[i+1:]
                variants.add(variant)
    return variants


def generate_character_substitutions(name: str) -> List[str]:
    """Generate names with strategic character substitutions"""
    substitutions = []

    confusion_pairs = [
        ('ي', 'ى'), ('ة', 'ه'), ('أ', 'ا'), ('إ', 'ا'),
        ('ؤ', 'و'), ('ئ', 'ي'), ('آ', 'ا'), ('ض', 'ظ'),
        ('س', 'ص'), ('ت', 'ط'), ('ذ', 'ز'), ('ث', 'س')
    ]

    for old_char, new_char in confusion_pairs:
        if old_char in name:
            new_name = name.replace(old_char, new_char, 1)
            if new_name != name:
                substitutions.append(new_name)

    return substitutions


def generate_diacritic_error(name):
    """Generate variants by randomly adding or removing diacritics"""
    diacritics = ['َ', 'ً', 'ُ', 'ٌ', 'ِ', 'ٍ', 'ّ', 'ْ']

    parts = name.split()
    if len(parts) > 1:
        # Multi-word: only modify one part
        idx = random.randrange(len(parts))
        parts[idx] = generate_diacritic_error(parts[idx])
        return ' '.join(parts)

    action = random.choice(['add', 'remove'])

    if action == 'add' and len(name) > 0:
        # Add a random diacritic
        pos = random.randrange(len(name))
        diacritic = random.choice(diacritics)
        return name[:pos+1] + diacritic + name[pos+1:]

    # Try to find and remove a diacritic if present
    diacritic_positions = [i for i, c in enumerate(name) if c in diacritics]
    if diacritic_positions:
        pos = random.choice(diacritic_positions)
        return name[:pos] + name[pos+1:]

    return name


def generate_spacing_variants(name: str) -> str:
    """
    Create spacing variations:
    - Remove spaces
    - Add extra spaces
    - Collapse multiple spaces
    """
    name = name.strip()
    parts = name.split()

    if len(parts) < 2:
        return name  # nothing to modify if single word

    choice = random.choice(["remove", "extra", "collapse"])

    if choice == "remove":
        return "".join(parts)  # remove all spaces
    elif choice == "extra":
        return "  ".join(parts)  # double spaces between words
    elif choice == "collapse":
        return " ".join(parts)  # normalize to single space
    return name


def generate_variants_enhanced(
    name: str,
    count: int = 5,
    difficulty_level: str = 'mixed',
    generate_typo: Callable[[str], Union[str, Iterable[str]]] = None,
    generate_diacritic_error: Callable[[str], Union[str, Iterable[str]]] = None,
    generate_phonetic_variants: Callable[[str, dict], Union[str, Iterable[str]]] = None,
    generate_form_variants: Callable[[str, dict], Union[str, Iterable[str]]] = None,
    generate_keyboard_variants: Callable[[str], Union[str, Iterable[str]]] = None,
    generate_inversion: Callable[[str], str] = None,
    generate_spacing_variants: Callable[[str], str] = generate_spacing_variants,
    **kwargs
) -> List[str]:

    if not name or name == 'Unknown':
        return [name]

    clean_name = normalize_names(name)
    variants = set()

    typo_src      = generate_typo              or globals().get('generate_typo')
    diacritic_src = generate_diacritic_error   or globals().get('generate_diacritic_error')
    keyboard_src  = generate_keyboard_variants or globals().get('generate_keyboard_variants')
    phonetic_src  = generate_phonetic_variants or globals().get('generate_phonetic_variants')
    form_src      = generate_form_variants     or globals().get('generate_form_variants')

    def default_generate_inversion(n: str) -> str:
        parts = n.strip().split()
        if len(parts) >= 2:
            return " ".join(parts[::-1])
        return n


    inversion_src = generate_inversion or default_generate_inversion
    spacing_src   = generate_spacing_variants or globals().get('generate_spacing_variants')

    def _apply_gen(gen_callable, n: str, *gargs, **gkwargs) -> str:
        if gen_callable is None:
            return n
        try:
            out = gen_callable(n, *gargs, **gkwargs)
        except TypeError:
            out = gen_callable(n)
        if out is None:
            return n
        if isinstance(out, (list, tuple, set)):
            out_list = list(out)
            return random.choice(out_list) if out_list else n
        return str(out)

    def phonetic_func(n: str) -> str:
        return _apply_gen(phonetic_src, n, phonetic_similarity_map) if phonetic_src else n

    def form_func(n: str) -> str:
        return _apply_gen(form_src, n, form_similarity_maps) if form_src else n

    def keyboard_func(n: str) -> str:
        return _apply_gen(keyboard_src, n) if keyboard_src else n

    def typo_func(n: str) -> str:
        return _apply_gen(typo_src, n) if typo_src else n

    def diacritic_func(n: str) -> str:
        return _apply_gen(diacritic_src, n) if diacritic_src else n

    def inversion_func(n: str) -> str:
        return _apply_gen(inversion_src, n)

    def spacing_func(n: str) -> str:
        return _apply_gen(spacing_src, n)

    if difficulty_level == 'easy':
        generators = [
            (diacritic_func, 0.3),
            (typo_func,       0.4),
            (spacing_func,    0.3),
        ]
    elif difficulty_level == 'medium':
        generators = [
            (typo_func,       0.25),
            (diacritic_func,  0.2),
            (phonetic_func,   0.2),
            (form_func,       0.15),
            (spacing_func,    0.1),
            (inversion_func,  0.1),
        ]
    elif difficulty_level == 'hard':
        generators = [
            (lambda n: typo_func(typo_func(n)), 0.15),
            (phonetic_func,                     0.25),
            (keyboard_func,                     0.25),
            (form_func,                         0.15),
            (spacing_func,                      0.1),
            (inversion_func,                    0.1),
        ]
    else:  # mixed
        generators = [
            (typo_func,       0.18),
            (diacritic_func,  0.15),
            (phonetic_func,   0.18),
            (form_func,       0.12),
            (keyboard_func,   0.12),
            (spacing_func,    0.12),
            (inversion_func,  0.13),
        ]

    attempts, max_attempts = 0, max(50, count * 8)
    while len(variants) < count and attempts < max_attempts:
        gen = random.choices(
            [g[0] for g in generators],
            weights=[g[1] for g in generators],
            k=1
        )[0]
        new_var = gen(clean_name)
        if new_var:
            new_var = normalize_names(str(new_var))
            if new_var and new_var != clean_name:
                variants.add(new_var)
        attempts += 1

    return list(variants)


def get_phonetically_similar_names(name: str, name_frequencies: Dict[str, int],
                                 edit_distance_calc=None) -> List[str]:
    """Find phonetically similar but different names from the dataset"""
    similar_names = []
    name_clean = normalize_names(name)

    for other_name in name_frequencies.keys():
        if other_name != name_clean and len(other_name) > 0:
            if edit_distance_calc:
                try:
                    similarity = edit_distance_calc.phonetic_similarity(name_clean, other_name)
                    if 0.4 <= similarity <= 0.7:  # Similar but not too similar
                        similar_names.append(other_name)
                except:
                    pass
            else:
                # Fallback: simple character overlap
                overlap = len(set(name_clean) & set(other_name)) / len(set(name_clean) | set(other_name))
                if 0.3 <= overlap <= 0.6:
                    similar_names.append(other_name)

    return similar_names[:10]


def get_structurally_similar_names(name: str, name_frequencies: Dict[str, int]) -> List[str]:
    """Find names with similar structure but different content"""
    similar_names = []
    name_len = len(name)

    def similar_structure(name1: str, name2: str) -> bool:
        arabic_vowels = set('اويةىأإآؤئ')

        def get_pattern(name):
            return ''.join(['V' if c in arabic_vowels else 'C' for c in name])

        pattern1, pattern2 = get_pattern(name1), get_pattern(name2)
        return abs(len(pattern1) - len(pattern2)) <= 1

    for other_name in name_frequencies.keys():
        if other_name != name and abs(len(other_name) - name_len) <= 2:
            if similar_structure(name, other_name):
                similar_names.append(other_name)

    return similar_names[:10]



def generate_hard_negatives(
    name: str,
    all_names: List[str],
    count: int = 5,
    difficulty_level: str = 'mixed',
    # Add the generator function parameters
    generate_typo=None,
    generate_diacritic_error=None,
    generate_phonetic_variants=None,
    generate_form_variants=None,
    generate_keyboard_variants=None
) -> List[str]:
    """Generate negatives that look deceptively close but are not the same entity."""
    negatives = set()
    clean_name = normalize_names(name)

    # Pick unrelated names from the pool
    unrelated_names = [n for n in all_names if normalize_names(n) != clean_name]

    # Use variant generation on unrelated names to make them look closer
    attempts = 0
    max_attempts = count * 3

    while len(negatives) < count and unrelated_names and attempts < max_attempts:
        base = random.choice(unrelated_names)

        # Pass the generator functions to ensure consistency
        variants = generate_variants_enhanced(
            base,
            count=1,
            difficulty_level=difficulty_level,
            generate_typo=generate_typo,
            generate_diacritic_error=generate_diacritic_error,
            generate_phonetic_variants=generate_phonetic_variants,
            generate_form_variants=generate_form_variants,
            generate_keyboard_variants=generate_keyboard_variants
        )

        if variants:
            var = variants[0]
            if var != clean_name:
                negatives.add(var)

        attempts += 1

    return list(negatives)


def calculate_edit_features(name1: str, name2: str, edit_distance_calc=None) -> Dict:
    """Calculate edit distance features"""
    if edit_distance_calc:
        try:
            return {
                'phonetic_similarity': edit_distance_calc.phonetic_similarity(name1, name2),
                'form_similarity': edit_distance_calc.form_similarity(name1, name2),
                'keyboard_similarity': edit_distance_calc.keyboard_similarity(name1, name2),
                'combined_score': edit_distance_calc.combined_similarity(name1, name2)
            }
        except:
            pass

    # Fallback: dummy features
    return {
        'phonetic_similarity': random.uniform(0.1, 0.9),
        'form_similarity': random.uniform(0.1, 0.9),
        'keyboard_similarity': random.uniform(0.1, 0.9),
        'combined_score': random.uniform(0.1, 0.9)
    }


def generate_positive_pairs(data: pd.DataFrame, count: int, difficulty: str = 'mixed',
                          edit_distance_calc=None,
                          generate_typo=None, generate_diacritic_error=None,
                          generate_phonetic_variants=None, generate_form_variants=None,
                          generate_keyboard_variants=None) -> List[Tuple]:
    """Generate positive (matching) pairs with specified difficulty"""
    pairs = []
    sampled_rows = data.sample(n=min(count * 2, len(data)), replace=True, random_state=42)

    variants_per_name = 3 if difficulty == 'hard' else 2

    for _, row in sampled_rows.iterrows():
        if len(pairs) >= count:
            break

        first = str(row['First Name']).strip()
        last = str(row['Last Name']).strip()

        if not first or not last or first == 'Unknown' or last == 'Unknown':
            continue

        full_original = f"{first} {last}"

         # Generate variants for first and last separately
        first_variants = generate_variants_enhanced(
            name=first,
            count=variants_per_name,
            difficulty_level=difficulty,
            generate_typo=generate_typo,
            generate_diacritic_error=generate_diacritic_error,
            generate_phonetic_variants=generate_phonetic_variants,
            generate_form_variants=generate_form_variants,
            generate_keyboard_variants=generate_keyboard_variants
        )
        last_variants = generate_variants_enhanced(
            name=last,
            count=variants_per_name,
            difficulty_level=difficulty,
            generate_typo=generate_typo,
            generate_diacritic_error=generate_diacritic_error,
            generate_phonetic_variants=generate_phonetic_variants,
            generate_form_variants=generate_form_variants,
            generate_keyboard_variants=generate_keyboard_variants
        )

        # Create pairs
        for f_var in first_variants[:2]:
            for l_var in last_variants[:2]:
                if len(pairs) >= count:
                    break

                full_variant = f"{f_var} {l_var}"
                edit_features = calculate_edit_features(full_original, full_variant, edit_distance_calc)

                pairs.append((full_original, full_variant, edit_features, 1))

    return pairs[:count]



def generate_hard_negative_pairs(data: pd.DataFrame, count: int,
                               name_frequencies: Dict[str, int] = None,
                               edit_distance_calc=None,
                               difficulty_level: str = 'mixed',
                               generate_typo=None,
                               generate_diacritic_error=None,
                               generate_phonetic_variants=None,
                               generate_form_variants=None,
                               generate_keyboard_variants=None) -> List[Tuple]:
    """Generate hard negative pairs - different people with some similarity"""
    pairs = []

    # Extract all names if not provided
    if name_frequencies is None:
        name_frequencies = calculate_name_frequencies(data)

    all_names = []
    for _, row in data.iterrows():
        first = str(row['First Name']).strip()
        last = str(row['Last Name']).strip()
        if first and last and first != 'Unknown' and last != 'Unknown':
            all_names.append(f"{first} {last}")

    attempts = 0
    max_attempts = count * 4

    while len(pairs) < count and attempts < max_attempts:
        # Pick a base name
        if not all_names:
            break

        n1 = random.choice(all_names)

        # Generate deceptive variants using other names
        negs = generate_hard_negatives(
            n1, all_names, count=1, difficulty_level=difficulty_level,
            generate_typo=generate_typo,
            generate_diacritic_error=generate_diacritic_error,
            generate_phonetic_variants=generate_phonetic_variants,
            generate_form_variants=generate_form_variants,
            generate_keyboard_variants=generate_keyboard_variants
        )

        if negs:
            n2 = negs[0]
            edit_features = calculate_edit_features(n1, n2, edit_distance_calc)
            score = edit_features.get('combined_score', 0)

            # Keep only moderately similar pairs (hard negatives)
            if 0.3 <= score <= 0.75:
                pairs.append((n1, n2, edit_features, 0))  # Consistent 4-tuple format

        attempts += 1

    return pairs


def generate_easy_negative_pairs(data: pd.DataFrame, count: int, edit_distance_calc=None) -> List[Tuple]:
    """Generate easy negative pairs (clearly different names)"""
    pairs = []

    attempts = 0
    max_attempts = count * 3  # More attempts to ensure we get enough pairs

    while len(pairs) < count and attempts < max_attempts:
        sample_rows = data.sample(n=2, replace=True)
        row1, row2 = sample_rows.iloc[0], sample_rows.iloc[1]

        name1 = f"{str(row1['First Name']).strip()} {str(row1['Last Name']).strip()}"
        name2 = f"{str(row2['First Name']).strip()} {str(row2['Last Name']).strip()}"

        if name1 == name2 or 'Unknown' in name1 or 'Unknown' in name2:
            attempts += 1
            continue

        # Add normalization check to ensure they're different after processing
        if normalize_names(name1) == normalize_names(name2):
            attempts += 1
            continue

        edit_features = calculate_edit_features(name1, name2, edit_distance_calc)

        # Only include if clearly different
        if edit_features and edit_features.get('combined_score', 1) < 0.4:
            pairs.append((name1, name2, edit_features, 0))

        attempts += 1

    return pairs


def ensure_target_count(generator_fn, target_count, data, max_retries=3, **kwargs):
    """
    Enhanced version with retry limit to prevent infinite loops
    """
    results = []
    retry_count = 0

    while len(results) < target_count and retry_count < max_retries:
        needed = target_count - len(results)

        try:
            new_batch = generator_fn(data, count=needed, **kwargs)

            if not new_batch:
                print(f"Generator {generator_fn.__name__} returned empty batch on retry {retry_count}")
                retry_count += 1
                continue

            # Filter out duplicates
            unique_batch = []
            existing_pairs = {(r[0], r[1]) for r in results}

            for item in new_batch:
                if (item[0], item[1]) not in existing_pairs:
                    unique_batch.append(item)
                    existing_pairs.add((item[0], item[1]))

            results.extend(unique_batch)

            if len(unique_batch) == 0:
                retry_count += 1
            else:
                retry_count = 0  # Reset if we got some results

        except Exception as e:
            print(f"Error in {generator_fn.__name__}: {e}")
            retry_count += 1

    if len(results) < target_count:
        print(f"Warning: Only got {len(results)} out of {target_count} from {generator_fn.__name__}")

    return results[:target_count]                


def create_balanced_dataset(data: pd.DataFrame,
                            target_size: int = 60000,
                            positive_ratio: float = 0.5,
                            hard_negative_ratio: float = 0.3,
                            difficulty_distribution: Dict[str, float] = None,
                            edit_distance_calc=None,
                            generate_typo=None,
                            generate_diacritic_error=None,
                            generate_phonetic_variants=None,
                            generate_form_variants=None,
                            generate_keyboard_variants=None) -> Tuple[List, List, List]:
    """
    Create a balanced dataset for Arabic name matching - FIXED VERSION
    """

    if difficulty_distribution is None:
        difficulty_distribution = {'easy': 0.1, 'medium': 0.2, 'hard': 0.7}

    # Calculate target numbers
    num_positives = int(target_size * positive_ratio)
    num_negatives = target_size - num_positives
    num_hard_negatives = int(num_negatives * hard_negative_ratio)
    num_easy_negatives = num_negatives - num_hard_negatives

    print(f"Generating dataset with:")
    print(f"  - Positive pairs: {num_positives}")
    print(f"  - Hard negative pairs: {num_hard_negatives}")
    print(f"  - Easy negative pairs: {num_easy_negatives}")
    print(f"  - Total: {target_size}")

    # Calculate name frequencies
    name_frequencies = calculate_name_frequencies(data)

    dataset = []

    # Generate positive pairs with different difficulties
    positive_counts = {
        level: int(num_positives * ratio)
        for level, ratio in difficulty_distribution.items()
    }

    # Adjust for rounding errors
    total_assigned = sum(positive_counts.values())
    if total_assigned < num_positives:
        positive_counts['medium'] += num_positives - total_assigned

    for difficulty, count in positive_counts.items():
        print(f"Generating {count} positive pairs with difficulty: {difficulty}")
        pairs = ensure_target_count(
            generate_positive_pairs,
            count,
            data,
            difficulty=difficulty,
            edit_distance_calc=edit_distance_calc,
            generate_typo=generate_typo,
            generate_diacritic_error=generate_diacritic_error,
            generate_phonetic_variants=generate_phonetic_variants,
            generate_form_variants=generate_form_variants,
            generate_keyboard_variants=generate_keyboard_variants
        )
        dataset.extend(pairs)

    # Generate hard negatives with consistent parameters
    print(f"Generating {num_hard_negatives} hard negative pairs")
    hard_negatives = ensure_target_count(
        generate_hard_negative_pairs,
        num_hard_negatives,
        data,
        name_frequencies=name_frequencies,
        edit_distance_calc=edit_distance_calc,
        difficulty_level='mixed',  # Add this parameter
        generate_typo=generate_typo,
        generate_diacritic_error=generate_diacritic_error,
        generate_phonetic_variants=generate_phonetic_variants,
        generate_form_variants=generate_form_variants,
        generate_keyboard_variants=generate_keyboard_variants
    )
    dataset.extend(hard_negatives)

    # Generate easy negatives
    print(f"Generating {num_easy_negatives} easy negative pairs")
    easy_negatives = ensure_target_count(
        generate_easy_negative_pairs,
        num_easy_negatives,
        data,
        edit_distance_calc=edit_distance_calc
    )
    dataset.extend(easy_negatives)

    # Shuffle dataset
    random.shuffle(dataset)

    # Separate components - all should be 4-tuples now
    name_pairs = [(item[0], item[1]) for item in dataset]
    edit_features = [item[2] for item in dataset]
    labels = [item[3] for item in dataset]

    # Print statistics
    positive_count = sum(labels)
    negative_count = len(labels) - positive_count

    print(f"\nDataset Statistics:")
    print(f"Total pairs: {len(labels)}")
    print(f"Positive pairs: {positive_count} ({positive_count / len(labels) * 100:.1f}%)")
    print(f"Negative pairs: {negative_count} ({negative_count / len(labels) * 100:.1f}%)")

    return name_pairs, edit_features, labels




