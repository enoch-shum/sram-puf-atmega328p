import itertools, pathlib
import numpy as np
import matplotlib.pyplot as plt

def load(board_dir):
    reads = []
    for f in sorted(board_dir.glob("read_*.txt")):
        raw = bytes.fromhex(f.read_text().strip())
        reads.append(np.unpackbits(np.frombuffer(raw, dtype=np.uint8)))
    return np.array(reads)                      # shape: (reads, 8192 bits)

boards = {d.name: load(d) for d in sorted(pathlib.Path("data").iterdir()) if d.is_dir()}
fhd = lambda a, b: np.mean(a != b)

# 1. Reliability: pairs of reads from the SAME board
intra = [fhd(r[i], r[j]) for r in boards.values()
         for i, j in itertools.combinations(range(len(r)), 2)]

# 2. Uniqueness: every read vs every read from DIFFERENT boards
inter = [fhd(a, b) for x, y in itertools.combinations(boards, 2)
         for a in boards[x] for b in boards[y]]

print(f"Same board:      mean {np.mean(intra):.3f}  worst {np.max(intra):.3f}")
print(f"Different board: mean {np.mean(inter):.3f}  closest {np.min(inter):.3f}")

# 3. Bias and stable bits
for name, r in boards.items():
    p1 = r.mean(axis=0)                         # how often each bit powers up as 1
    stable = np.mean((p1 == 0) | (p1 == 1))
    print(f"Board {name}: {len(r)} reads, share of 1s {r.mean():.3f}, stable bits {stable:.1%}")

# 4. Identification: build a reference from earlier reads, test on the last 10
HOLD = 10
refs = {k: (r[:-HOLD].mean(axis=0) > 0.5).astype(np.uint8) for k, r in boards.items()}
correct = total = 0
for k, r in boards.items():
    for read in r[-HOLD:]:
        guess = min(refs, key=lambda ref: fhd(read, refs[ref]))
        correct += guess == k
        total += 1
print(f"Identified {correct}/{total} held-out reads correctly")

# Plot: the gap between the two histograms is the whole result
from matplotlib.ticker import PercentFormatter

bins = np.linspace(0, 0.5, 101)          # same bins for both groups
fig, ax = plt.subplots(figsize=(7, 4))
ax.hist(intra, bins=bins, alpha=0.8, label=f"Same board (mean {np.mean(intra):.1%})")
ax.hist(inter, bins=bins, alpha=0.8, label=f"Different boards (mean {np.mean(inter):.1%})")
ax.axvline(0.5, ls="--", c="gray", lw=1)
ax.text(0.505, ax.get_ylim()[1] * 0.5, "random = 50%", rotation=90,
        va="center", color="gray")
ax.xaxis.set_major_formatter(PercentFormatter(1.0))
ax.set_xlabel("Fractional Hamming distance (bits that differ)")
ax.set_ylabel("Number of read pairs")
ax.set_title("SRAM PUF: 3 ATmega328P boards, 153 power-up reads")
ax.legend()
plt.savefig("hamming_hist.png", dpi=200, bbox_inches="tight")
plt.close()
# Picture of each board's fingerprint (64 x 128 bits)
fig, axes = plt.subplots(1, len(refs), figsize=(4 * len(refs), 2.5))
for ax, (k, ref) in zip(np.atleast_1d(axes), refs.items()):
    ax.imshow(ref.reshape(64, 128), cmap="gray", interpolation="nearest")
    ax.set_title(f"Board {k}")
    ax.axis("off")
plt.savefig("fingerprints.png", dpi=200, bbox_inches="tight")