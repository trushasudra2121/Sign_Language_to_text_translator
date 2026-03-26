"""
Delete gesture data from collected CSV files.
Usage: python delete_sign.py
"""

import numpy as np
import os
from src.utils import load_labels, save_labels

DATA_DIR = "data/raw"

def list_gestures():
    """Count samples per gesture across all CSV files."""
    if not os.path.exists(DATA_DIR):
        return {}
    counts = {}
    for file in os.listdir(DATA_DIR):
        if file.endswith(".csv"):
            try:
                data = np.loadtxt(os.path.join(DATA_DIR, file), delimiter=",")
                if data.ndim == 1:
                    data = data.reshape(1, -1)
                for row in data:
                    idx = int(row[-1])
                    counts[idx] = counts.get(idx, 0) + 1
            except Exception as e:
                print(f"  Skip {file}: {e}")
    return counts

def delete_gesture(target_idx):
    """Remove all rows with target_idx from all CSV files."""
    removed = 0
    for file in os.listdir(DATA_DIR):
        if not file.endswith(".csv"):
            continue
        path = os.path.join(DATA_DIR, file)
        try:
            data = np.loadtxt(path, delimiter=",")
            if data.ndim == 1:
                data = data.reshape(1, -1)
            mask    = data[:, -1].astype(int) != target_idx
            kept    = data[mask]
            removed += int(np.sum(~mask))
            if len(kept) == 0:
                os.remove(path)
                print(f"  Deleted empty file: {file}")
            else:
                np.savetxt(path, kept, delimiter=",")
        except Exception as e:
            print(f"  Skip {file}: {e}")
    return removed

if __name__ == "__main__":
    print("=== SignSpeak — Delete Gesture Data ===\n")

    counts = list_gestures()
    if not counts:
        print("No data found in data/raw/")
        exit(0)

    labels = load_labels()
    print("Current gestures in dataset:")
    for idx, cnt in sorted(counts.items()):
        name = labels[idx] if idx < len(labels) else f"gesture_{idx}"
        bar  = "█" * (cnt // 10)
        print(f"  [{idx}]  {name:15s}  {cnt:4d} samples  {bar}")

    print()
    print("Enter gesture index to delete, or 'all' to clear everything, or 'q' to quit:")
    choice = input("Your choice: ").strip().lower()

    if choice == "q":
        print("No changes made.")
        exit(0)

    elif choice == "all":
        confirm = input("Delete ALL data? (yes/no): ").strip().lower()
        if confirm == "yes":
            import shutil
            shutil.rmtree(DATA_DIR, ignore_errors=True)
            os.makedirs(DATA_DIR, exist_ok=True)
            print("✓ All data deleted.")
            print("Run collect_data.py to start fresh.")
        else:
            print("Cancelled.")

    elif choice.isdigit():
        idx = int(choice)
        if idx not in counts:
            print(f"Index {idx} not found.")
            exit(1)
        name    = labels[idx] if idx < len(labels) else f"gesture_{idx}"
        confirm = input(f"Delete '{name}' ({counts[idx]} samples)? (yes/no): ").strip().lower()
        if confirm == "yes":
            removed = delete_gesture(idx)
            print(f"✓ Removed {removed} samples for '{name}'")
            print("\nRemaining gestures:")
            remaining = list_gestures()
            for i, cnt in sorted(remaining.items()):
                n = labels[i] if i < len(labels) else f"gesture_{i}"
                print(f"  {n:15s}: {cnt} samples")
            print("\nDon't forget to retrain: python train_model.py")
        else:
            print("Cancelled.")
    else:
        print("Invalid input.")
