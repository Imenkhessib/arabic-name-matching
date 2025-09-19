from dataset import HybridArabicNameDataset, collate_fn
import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import List, Dict, Tuple, Optional


class HybridSiameseNameMatcher(nn.Module):
    def __init__(self, vocab_size, num_handcrafted_features, embedding_dim=128,
                 hidden_dim=128, num_layers=2, dropout=0.5):  # Increased dropout
        super(HybridSiameseNameMatcher, self).__init__()

        self.embedding = nn.Embedding(vocab_size, embedding_dim, padding_idx=0)

        self.lstm = nn.LSTM(
            embedding_dim, hidden_dim, num_layers,
            batch_first=True, bidirectional=True, dropout=dropout
        )

        self.attention = nn.MultiheadAttention(hidden_dim * 2, num_heads=8, dropout=dropout)
        self.attn_layernorm = nn.LayerNorm(hidden_dim * 2)  # Stabilize attention output

        self.deep_feature_extractor = nn.Sequential(
            nn.Linear(hidden_dim * 2, hidden_dim),
            nn.ReLU(),
            nn.LayerNorm(hidden_dim),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.ReLU(),
            nn.LayerNorm(hidden_dim // 2),
            nn.Dropout(dropout)
        )

        self.handcrafted_processor = nn.Sequential(
            nn.Linear(num_handcrafted_features, 64),
            nn.ReLU(),
            nn.LayerNorm(64),
            nn.Dropout(dropout),
            nn.Linear(64, 32),
            nn.ReLU(),
            nn.LayerNorm(32),
            nn.Dropout(dropout)
        )

        deep_features_size = (hidden_dim // 2) * 4 + 1
        total_features_size = deep_features_size + 32

        self.final_classifier = nn.Sequential(
            nn.Linear(total_features_size, 128),
            nn.ReLU(),
            nn.LayerNorm(128),
            nn.Dropout(dropout),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.LayerNorm(64),
            nn.Dropout(dropout),
            nn.Linear(64, 1),
            nn.Sigmoid()
        )

    def encode_sequence(self, sequence):
        embedded = self.embedding(sequence)
        lstm_out, _ = self.lstm(embedded)

        lstm_out_t = lstm_out.transpose(0, 1)
        attn_out, _ = self.attention(lstm_out_t, lstm_out_t, lstm_out_t)
        attn_out = self.attn_layernorm(attn_out.transpose(0, 1))  # Added LayerNorm

        mask = (sequence != 0).unsqueeze(-1).float()
        pooled = (attn_out * mask).sum(dim=1) / mask.sum(dim=1).clamp(min=1)

        deep_features = self.deep_feature_extractor(pooled)
        return deep_features

    def forward(self, seq1, seq2, handcrafted_features):
        features1 = self.encode_sequence(seq1)
        features2 = self.encode_sequence(seq2)

        diff = torch.abs(features1 - features2)
        prod = features1 * features2
        concat = torch.cat([features1, features2], dim=1)
        cosine_sim = ((torch.cosine_similarity(features1, features2, dim=1, eps=1e-8) + 1) / 2).unsqueeze(1)

        deep_combined = torch.cat([diff, prod, concat, cosine_sim], dim=1)
        processed_handcrafted = self.handcrafted_processor(handcrafted_features)
        all_features = torch.cat([deep_combined, processed_handcrafted], dim=1)

        similarity = self.final_classifier(all_features)
        return similarity



class HybridArabicNameMatcher:
    def __init__(self, custom_edit_distance_func):
        self.custom_edit_distance = custom_edit_distance_func
        self.model = None
        self.char_to_idx = None
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.num_handcrafted_features = HybridArabicNameDataset.num_features()  # Based on extract_features method
        self.dropout = 0.5  # Increased dropout

    def build_vocabulary(self, names):
        all_chars = set()
        for name in names:
            all_chars.update(name)
        vocab = ['<PAD>', '<UNK>'] + sorted(list(all_chars))
        self.char_to_idx = {char: idx for idx, char in enumerate(vocab)}
        return len(vocab)

    def prepare_data(self, df, name_col1, name_col2, label_col):
        pairs = list(zip(df[name_col1].values, df[name_col2].values))
        labels = df[label_col].values
        all_names = list(df[name_col1]) + list(df[name_col2])
        vocab_size = self.build_vocabulary(all_names)
        return pairs, labels, vocab_size

    def create_data_loaders(self, pairs, labels, batch_size=32):
        # First split: train (60%) and temp (40%)
        pairs_train, pairs_temp, labels_train, labels_temp = train_test_split(
            pairs, labels, test_size=0.4, stratify=labels, random_state=42
        )
        # Second split: val (20%) and test (20%) from temp
        pairs_val, pairs_test, labels_val, labels_test = train_test_split(
            pairs_temp, labels_temp, test_size=0.5, stratify=labels_temp, random_state=42
        )

        # Datasets
        train_dataset = HybridArabicNameDataset(
            pairs_train, labels_train, self.char_to_idx, self.custom_edit_distance
        )
        val_dataset = HybridArabicNameDataset(
            pairs_val, labels_val, self.char_to_idx, self.custom_edit_distance
        )
        test_dataset = HybridArabicNameDataset(
            pairs_test, labels_test, self.char_to_idx, self.custom_edit_distance
        )

        # DataLoaders
        train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, collate_fn=collate_fn)
        val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False, collate_fn=collate_fn)
        test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=False, collate_fn=collate_fn)


        return train_loader, val_loader, test_loader

    def train(self, train_loader, val_loader, vocab_size, epochs=100, lr=0.001):
        self.model = HybridSiameseNameMatcher(
            vocab_size, self.num_handcrafted_features, dropout=self.dropout
        ).to(self.device)

        criterion = nn.BCELoss()
        optimizer = torch.optim.AdamW(self.model.parameters(), lr=lr, weight_decay=1e-4)
        scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
            optimizer, mode='min', factor=0.7, patience=7, verbose=True
        )

        self.train_losses = []
        self.val_losses = []
        self.train_accuracies = []
        self.val_accuracies = []

        best_val_loss = float('inf')
        patience_counter = 0

        for epoch in range(epochs):
            start_time = time.perf_counter()
            self.model.train()
            train_loss, train_correct, train_total = 0.0, 0, 0

            for batch in train_loader:
                seq1 = batch['seq1'].to(self.device)
                seq2 = batch['seq2'].to(self.device)
                edit_features = batch['edit_features'].to(self.device)
                labels = batch['label'].to(self.device)

                optimizer.zero_grad()
                outputs = self.model(seq1, seq2, edit_features)
                smoothing = 0.05  # You can tune this
                smooth_labels = labels * (1 - smoothing) + 0.5 * smoothing
                loss = criterion(outputs, labels)
                loss.backward()
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
                optimizer.step()

                train_loss += loss.item()
                predicted = (outputs > 0.5).float()
                train_correct += (predicted == labels).sum().item()
                train_total += labels.size(0)

            self.model.eval()
            val_loss, val_correct, val_total = 0.0, 0, 0

            with torch.no_grad():
                for batch in val_loader:
                    seq1 = batch['seq1'].to(self.device)
                    seq2 = batch['seq2'].to(self.device)
                    edit_features = batch['edit_features'].to(self.device)
                    labels = batch['label'].to(self.device)

                    outputs = self.model(seq1, seq2, edit_features)
                    smooth_labels = labels * (1 - smoothing) + 0.5 * smoothing
                    loss = criterion(outputs, smooth_labels)
                    loss = criterion(outputs, labels)

                    val_loss += loss.item()
                    predicted = (outputs > 0.5).float()
                    val_correct += (predicted == labels).sum().item()
                    val_total += labels.size(0)

            avg_train_loss = train_loss / len(train_loader)
            avg_val_loss = val_loss / len(val_loader)
            train_acc = train_correct / train_total
            val_acc = val_correct / val_total

            self.train_losses.append(avg_train_loss)
            self.val_losses.append(avg_val_loss)
            self.train_accuracies.append(train_acc)
            self.val_accuracies.append(val_acc)

            end_time = time.perf_counter()
            duration = end_time - start_time

            print(f'Epoch {epoch+1}/{epochs}:')
            print(f'  Train Loss: {avg_train_loss:.4f}, Train Acc: {train_acc:.4f}')
            print(f'  Val Loss: {avg_val_loss:.4f}, Val Acc: {val_acc:.4f}')
            print(f"  ⏱ Duration: {duration:.2f} seconds")

            scheduler.step(avg_val_loss)

            if avg_val_loss < best_val_loss:
                best_val_loss = avg_val_loss
                patience_counter = 0
                self.save_model('/content/drive/MyDrive/internship/best_hybrid_arabic_matcher.pth')
            else:
                patience_counter += 1
                if patience_counter >= 15:
                    print("Early stopping triggered!")
                    break

    def predict(self, name1, name2, threshold=0.69, verbose=False):
        if self.model is None:
            raise ValueError("Model not trained or loaded!")

        self.model.eval()

    # Add a dummy label (0) for the single pair
        temp_dataset = HybridArabicNameDataset(
            [(name1, name2, 0)],
            self.char_to_idx,
            max_len=50,  # or whatever max_len your dataset expects
            edit_distance_func=self.custom_edit_distance
        )

        sample = temp_dataset[0]
        seq1 = sample[0].unsqueeze(0).to(self.device)          # name1 tensor
        seq2 = sample[1].unsqueeze(0).to(self.device)          # name2 tensor
        edit_features = sample[2].unsqueeze(0).to(self.device) # extracted features

        with torch.no_grad():
            similarity_score = self.model(seq1, seq2, edit_features).item()

        prediction = similarity_score > threshold

        if verbose:
            print(f"Testing: '{name1}' vs '{name2}'")
            print(f"Edit features: {sample[2]}")
            print(f"Final score: {similarity_score}, Prediction: {prediction}")

        return similarity_score, prediction



    def find_best_matches(self, query_name, candidate_names, top_k=5, threshold=0.3, verbose=False):
        matches = []
        for candidate in candidate_names:
            similarity_score, prediction = self.predict(query_name, candidate, threshold=threshold, verbose=verbose)
            if similarity_score >= threshold:
                matches.append({
                    'name': candidate,
                    'similarity_score': similarity_score,
                    'is_match': prediction,
                    'confidence': 'High' if similarity_score > 0.8 else 'Medium' if similarity_score > 0.6 else 'Low'
                })
        matches.sort(key=lambda x: x['similarity_score'], reverse=True)
        if verbose:
            print(f"\nTop {top_k} matches for '{query_name}':")
            for i, match in enumerate(matches[:top_k], 1):
                print(f"{i}. {match['name']} - Score: {match['similarity_score']:.4f}, "
                  f"Prediction: {match['is_match']}, Confidence: {match['confidence']}")
        return matches[:top_k]

    def create_test_loader(self, pairs, labels, batch_size=64):
        test_dataset = HybridArabicNameDataset(
          pairs, labels, self.char_to_idx, self.custom_edit_distance
        )
        test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=False, collate_fn=collate_fn)
        return test_loader

    def batch_predict(self, name_pairs, batch_size=64):
        if self.model is None:
            raise ValueError("Model not trained or loaded!")

        self.model.eval()
        results = []

        dataset = HybridArabicNameDataset(
            name_pairs, [0] * len(name_pairs), self.char_to_idx, self.custom_edit_distance
        )
        dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=False, collate_fn=collate_fn)

        with torch.no_grad():
            for batch in dataloader:
                seq1 = batch['seq1'].to(self.device)
                seq2 = batch['seq2'].to(self.device)
                edit_features = batch['edit_features'].to(self.device)

                outputs = self.model(seq1, seq2, edit_features)
                similarities = outputs.cpu().numpy().flatten()
                predictions = (similarities > 0.5).astype(int)

                for sim, pred in zip(similarities, predictions):
                    results.append({'similarity_score': float(sim), 'is_match': bool(pred)})

        return results

    def save_model(self, path):
        torch.save({
            'model_state_dict': self.model.state_dict(),
            'char_to_idx': self.char_to_idx,
            'vocab_size': len(self.char_to_idx),
            'num_handcrafted_features': self.num_handcrafted_features,
            'dropout': self.dropout
        }, path)
        print(f"Model saved to {path}")

    def load_model(self, path):
        checkpoint = torch.load(path, map_location=self.device)
        self.char_to_idx = checkpoint['char_to_idx']
        vocab_size = checkpoint['vocab_size']
        self.num_handcrafted_features = checkpoint['num_handcrafted_features']
        self.dropout = checkpoint.get('dropout', 0.3)

        self.model = HybridSiameseNameMatcher(
            vocab_size, self.num_handcrafted_features, dropout=self.dropout
        ).to(self.device)
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.model.eval()
        print(f"Model loaded from {path}")


class ArabicNameDatabase:
    """Database class for efficient name matching and retrieval"""

    def __init__(self, matcher: HybridArabicNameMatcher):
        self.matcher = matcher
        self.names_db = []
        self.name_embeddings = {}

    def add_names(self, names: List[str]):
        """Add names to the database"""
        self.names_db.extend(names)
        print(f"Added {len(names)} names to database. Total: {len(self.names_db)}")

    def search(self, query_name: str, top_k: int = 10, threshold: float = 0.4):
        """Search for similar names in the database"""
        if not self.names_db:
            return []

        matches = self.matcher.find_best_matches(
            query_name, self.names_db, top_k=top_k, threshold=threshold
        )

        return matches

    def exact_match(self, query_name: str):
        """Find exact matches (for optimization)"""
        exact_matches = [name for name in self.names_db if name == query_name]
        return exact_matches

    def fuzzy_search_with_categories(self, query_name: str, categories: Dict[str, List[str]] = None):
        """Search within specific categories if provided"""
        if categories is None:
            return self.search(query_name)

        all_matches = []
        for category_name, category_names in categories.items():
            matches = self.matcher.find_best_matches(query_name, category_names, top_k=5)
            for match in matches:
                match['category'] = category_name
                all_matches.append(match)

        # Sort all matches by similarity score
        all_matches.sort(key=lambda x: x['similarity_score'], reverse=True)
        return all_matches[:10]
