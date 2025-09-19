from collections import defaultdict
import math

keyboard_layout = {
    'row1': ['ض','ص','ث','ق','ف','غ','ع','ه','خ','ح','ج','د'],
    'row2': ['ش','س','ي','ب','ل','ا','ت','ن','م','ك','ط'],
    'row3': ['ئ','ء','ؤ','ر','لا','ى','ة','و','ز','ظ']
}


phonetic_groups = {
    1.0: [
        {"ا", "أ", "آ", "إ", "ء"},  # Alef variants
        {"ي", "ى"},                 # Ya variants
    ],
    0.8: [
        {"ت", "ط"},                 # Ta and Tah
        {"س", "ص", "ث"},            # Seen, Sad, and Tha
        {"ز", "ذ", "ظ"},            # Zay, Dhal, Zah
        {"ذ", "ض"},                 # Dhal and Dad
    ],
    0.6: [
        {"ن", "م"},                 # Noon and Meem
        {"ق", "ڨ"},                 # Qaf and its voiced variant
    ],
    0.4: [
        {"ق", "ك"},                 # Qaf and Kaf (moved down from 0.6)
        {"ج", "ق"},                 # Jeem and Qaf
        {"ج", "د"},                 # Jeem and Dal
        {"ب", "پ"},                 # Ba and Pa
        {"ف", "ڥ"},                 # Fa and V
        {"و", "ف"},                 # Waw and Fa
        {"ج", "ش"},                 # Jeem and Sheen
        {"ح", "ه", "ع"},            # Pharyngeal and glottal
    ],
    0.2: [
        {"ي", "ر"},                 # Ya and Ra
        {"ر", "ل"},                 # Ra and Lam
    ],
    0: [
        # Any other letters not in these groups
    ]
}


similarity_groups = {
    'final': {
        1.0: [frozenset(['أ', 'إ', 'آ', 'ا']), frozenset(['ه', 'ة'])],
        0.2: [frozenset(['ك', 'ل'])]
    },
    'initial': {
        0.6: [
            frozenset(['ذ', 'د']), frozenset(['خ', 'ج', 'ح']), frozenset(['ث', 'ن']),
            frozenset(['ت', 'ث']), frozenset(['ب', 'ن']), frozenset(['غ', 'ع']),
            frozenset(['ز', 'ر']), frozenset(['ف', 'ق']), frozenset(['ظ', 'ط']),
            frozenset(['ض', 'ص'])
        ],
        0.4: [
            frozenset(['ب', 'ث']), frozenset(['س', 'ش']),
            frozenset(['ت', 'ي']), frozenset(['ي', 'ث'])
        ]
    },
    'medial': {
        0.6: [
            frozenset(['ذ', 'د']), frozenset(['خ', 'ج', 'ح']), frozenset(['ث', 'ن']),
            frozenset(['ت', 'ث']), frozenset(['ب', 'ن']), frozenset(['غ', 'ع']),
            frozenset(['ز', 'ر']), frozenset(['ف', 'ق']), frozenset(['ظ', 'ط']),
            frozenset(['ض', 'ص'])
        ],
        0.4: [
            frozenset(['ب', 'ث']), frozenset(['س', 'ش']),
            frozenset(['ت', 'ي']), frozenset(['ي', 'ث'])
        ],
        0.2: [frozenset(['ه', 'م'])]
    },
    'position_independent': {
        0.8: [
            frozenset(['أ', 'ء']), frozenset(['ؤ', 'و']),
            frozenset(['ى', 'ئ']), frozenset(['ء', 'آ']),
            frozenset(['ء', 'إ']), frozenset(['ء', 'ا'])
        ]
    }
}


def build_keyboard_similarity(phi=12.0):
    similarity = defaultdict(dict)
    positions = {}
    # Assign positions
    for row_idx, row_name in enumerate(['row1', 'row2', 'row3']):
        for col_idx, char in enumerate(keyboard_layout[row_name]):
            positions[char] = (row_idx, col_idx)

    for char1, pos1 in positions.items():
        for char2, pos2 in positions.items():
            if char1 != char2:
                distance = math.sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2)
                score = 1 - (distance / phi)
                similarity[char1][char2] = max(0, score)  # Ensure non-negative
    return similarity

keyboard_similarity = build_keyboard_similarity(phi=12.0)


def build_bidirectional_similarity_map(groups):
    sim_map = defaultdict(dict)
    for sim, group_list in groups.items():
        for group in group_list:
            for a in group:
                for b in group:
                    if a != b:
                        sim_map[a][b] = sim
                        sim_map[b][a] = sim
    return sim_map

phonetic_similarity_map = build_bidirectional_similarity_map(phonetic_groups)


def build_form_similarity_map(groups_by_position):
    similarity_maps = {}
    for position, groups in groups_by_position.items():
        form_map = defaultdict(dict)
        for sim, group_list in groups.items():
            for group in group_list:
                for letter in group:
                    for other in group:
                        if letter != other:
                            form_map[letter][other] = sim
        similarity_maps[position] = form_map
    return similarity_maps


form_similarity_maps = build_form_similarity_map(similarity_groups)
