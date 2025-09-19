def run_training():
    hybrid_matcher = HybridArabicNameMatcher(custom_edit_distance)
    pairs, labels, vocab_size = hybrid_matcher.prepare_data(df3, 'name1', 'name2', 'label')

    train_loader, val_loader, test_loader = hybrid_matcher.create_data_loaders(pairs, labels, batch_size=64)

    hybrid_matcher.train(train_loader, val_loader, vocab_size, epochs=25, lr=0.0005)

    return hybrid_matcher, test_loader, labels



def plot_training_curves(matcher, save_path='training_curves.png'):
    epochs = range(1, len(matcher.train_losses) + 1)

    plt.figure(figsize=(12, 5))

    # Plot loss
    plt.subplot(1, 2, 1)
    plt.plot(epochs, matcher.train_losses, label='Train Loss', marker='o')
    plt.plot(epochs, matcher.val_losses, label='Val Loss', marker='o')
    plt.title('Loss over Epochs')
    plt.xlabel('Epoch')
    plt.ylabel('Loss')
    plt.legend()
    plt.grid(True)

    # Plot accuracy
    plt.subplot(1, 2, 2)
    plt.plot(epochs, matcher.train_accuracies, label='Train Acc', marker='o')
    plt.plot(epochs, matcher.val_accuracies, label='Val Acc', marker='o')
    plt.title('Accuracy over Epochs')
    plt.xlabel('Epoch')
    plt.ylabel('Accuracy')
    plt.legend()
    plt.grid(True)

    plt.tight_layout()
    plt.savefig(save_path)
    print(f"Training curves saved to {save_path}")
    plt.show()
