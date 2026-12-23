# SRAM PUF on the ATmega328P

An SRAM physical unclonable function (PUF) uses the power-up state of
uninitialized memory as a fingerprint. Tiny manufacturing differences make
most SRAM cells settle to the same value every time a chip powers on, and
that pattern differs from chip to chip.

## Setup
- 3 Elegoo ATmega328P boards (A, B, C), plugged straight into USB
- Firmware dumps 1 KB of `.noinit` SRAM over serial at power-up
- `collect.py` logs each read; boards were unplugged 10+ s before every read
- 51 cold-boot reads per board, 153 total (8,192 bits each)

## Results
| Measure | Result |
| --- | --- |
| Same-board fractional Hamming distance | mean 1.6%, worst 2.2% |
| Different-board fractional Hamming distance | mean 46.2%, closest 45.5% |
| Share of 1s | 61.6–63.2% |
| Stable bits (same in all 51 reads) | 93.2–93.4% |
| Identification of 30 held-out reads | 30/30 (100%) |

![Hamming distance histogram](hamming_hist.png)
*Bit differences between pairs of power-up reads: same-board pairs (blue) differ by about 1.6%, different-board pairs (orange) by about 46%, with no overlap.*


![Board fingerprints](fingerprints.png)
*Each board's reference fingerprint: the majority value of each of the 8,192 bits across 41 power-ups (white = 1, black = 0).*

## What I noticed
All three chips were biased toward 1 (about 62%). For independent bits
that predicts a cross-board distance of 2p(1-p) = 0.47, which explains most
of why the measured 0.462 sits below the ideal 0.5.

## Next steps
- Repeat at different temperatures and supply voltages
- Keep only stable bits and test identification with error correction
- Measure data remanence with short power-off times

## Run it
```
pip install pyserial numpy matplotlib
python collect.py <port> <board>   # e.g. COM5 A
python analyze.py
```
