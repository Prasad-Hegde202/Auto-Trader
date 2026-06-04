"""Convert pickle files to be compatible with current pandas version."""
import os
import pandas as pd

data_dir = "data_daily"
count = 0
for fname in os.listdir(data_dir):
    if fname.endswith(".pkl"):
        path = os.path.join(data_dir, fname)
        try:
            df = pd.read_pickle(path)
            # Re-save with current pandas version
            df.to_pickle(path)
            count += 1
        except Exception as e:
            print(f"Failed to convert {fname}: {e}")

print(f"Successfully re-saved {count} pickle files.")
