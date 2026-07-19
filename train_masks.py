# train_masks.py

import torch
from sklearn.model_selection import train_test_split


def create_masks(data,
                 train_ratio=0.7,
                 val_ratio=0.15):

    n = data["repo"].num_nodes

    idx = torch.arange(n)

    train_idx, temp_idx = train_test_split(
        idx.numpy(),
        train_size=train_ratio,
        stratify=data["repo"].y.numpy(),
        random_state=42,
    )

    val_size = val_ratio / (1 - train_ratio)

    val_idx, test_idx = train_test_split(
        temp_idx,
        train_size=val_size,
        stratify=data["repo"].y.numpy()[temp_idx],
        random_state=42,
    )

    train_mask = torch.zeros(n, dtype=torch.bool)
    val_mask = torch.zeros(n, dtype=torch.bool)
    test_mask = torch.zeros(n, dtype=torch.bool)

    train_mask[train_idx] = True
    val_mask[val_idx] = True
    test_mask[test_idx] = True

    data["repo"].train_mask = train_mask
    data["repo"].val_mask = val_mask
    data["repo"].test_mask = test_mask

    return data