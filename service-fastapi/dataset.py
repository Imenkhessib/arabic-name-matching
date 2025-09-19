import torch
from torch.utils.data import Dataset
from torch.nn.utils.rnn import pad_sequence

def collate_fn(batch):
    seq1 = torch.stack([item['seq1'] for item in batch])
    seq2 = torch.stack([item['seq2'] for item in batch])
    edit_features = torch.stack([item['edit_features'] for item in batch])
    labels = torch.stack([item['label'] for item in batch])
    return {
        'seq1': seq1,
        'seq2': seq2,
        'edit_features': edit_features,
        'label': labels
    }


class HybridArabicNameDataset(torch.utils.data.Dataset):
    def __init__(self, data, char_to_idx, edit_distance_func, max_len=32):
        """
        data: list of tuples (name1, name2, label)
        char_to_idx: dictionary mapping characters to indices
        edit_distance_func: function to compute edit similarity/distance
        max_len: maximum sequence length for padding
        """
        self.data = data
        self.char_to_idx = char_to_idx
        self.edit_distance_func = edit_distance_func
        self.max_len = max_len

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        name1, name2, label = self.data[idx]

        # Convert names to sequences of indices with padding
        seq1 = [self.char_to_idx.get(c, self.char_to_idx['<UNK>']) for c in name1]
        seq2 = [self.char_to_idx.get(c, self.char_to_idx['<UNK>']) for c in name2]

        # Pad sequences to max_len
        seq1 = torch.tensor(seq1[:self.max_len] + [0]*(self.max_len - len(seq1)), dtype=torch.long)
        seq2 = torch.tensor(seq2[:self.max_len] + [0]*(self.max_len - len(seq2)), dtype=torch.long)

        edit_similarity, edit_distance = self.edit_distance_func(name1, name2)
        features = self.extract_features(name1, name2, edit_similarity, edit_distance)

        return seq1, seq2, features, label

    @staticmethod
    def extract_features(name1, name2, edit_similarity, edit_distance):
        features = []

        # Edit features
        features.append(edit_similarity)
        features.append(edit_distance)
        features.append(edit_distance / max(1, max(len(name1), len(name2))))

        # Length features
        features.append(len(name1))
        features.append(len(name2))
        features.append(abs(len(name1) - len(name2)))

        # Char set overlap
        set1, set2 = set(name1), set(name2)
        features.append(len(set1 & set2) / max(1, len(set1 | set2)))
        features.append(len(set1 & set2))
        features.append(len(set1 | set2))

        # N-gram similarities
        bigrams1, bigrams2 = set(zip(name1, name1[1:])), set(zip(name2, name2[1:]))
        trigrams1, trigrams2 = set(zip(name1, name1[1:], name1[2:])), set(zip(name2, name2[1:], name2[2:]))
        features.append(len(bigrams1 & bigrams2) / max(1, len(bigrams1 | bigrams2)))
        features.append(len(trigrams1 & trigrams2) / max(1, len(trigrams1 | trigrams2)))

        # Position features
        features.append(int(name1[0] == name2[0]))
        features.append(int(name1[-1] == name2[-1]))

        # Diacritic features
        diacritics = set("ًٌٍَُِّْ")
        features.append(sum(c in diacritics for c in name1))
        features.append(sum(c in diacritics for c in name2))

        return torch.tensor(features, dtype=torch.float)

    @staticmethod
    def num_features():
        # Simply return length of one sample
        dummy = HybridArabicNameDataset.extract_features("a", "b", 0.0, 0.0)
        return len(dummy)



