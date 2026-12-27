# Tape V6 | Watch 43 and single-copy correction

Open Voyager-Tape-V6.html offline. Record an archive window with Run full test, select a single flipped bit and play. Compare a byte dropout. The pink cells carry parity. The forecast uses completed plays across tracks after eight warmups. The animation illustrates a frame computed at playback start. The viewer uses derived windows and an external expected-data check to block wrong results. The batch test uses the same codec without that check for recovery.

## Budget

28 instructions + 10 input words + four registers + PC = 43 simulated 18-bit words on a reduced register machine. The ROM occupies 56 file bytes as 16-bit instructions. With all 16 registers reserved the total is 55 words. V5 used 60. The thresholds are unchanged. All 13,680 archived V5 forecast decisions matched in JS and Python. These are replay checks, not new accuracy estimates. Warnings are advisory.

Host code handles sampling, correction and retries outside that budget. Recovery alone allocates 176 double voltages, 88 double accumulators and 176 signed bytes (2,288 bytes), plus decoder buffers, frame state, tables and runtime. No flight implementation or whole-system sub-50-word claim.

64 data + 8 validity + 8 CRC + 7 Hamming + overall parity = 88 bits or 176 paired cells. This adds 10% vs one V5 frame and saves 45% vs two before external metadata. Shortened extended Hamming corrects one bad bit or one known erasure and detects double flips. Tests cover 88 singles and 3,828 doubles on one frame. Larger faults can be rejected or silently miscorrected despite CRC. Preserve independent source hashes.

## Replay

NASA archive bytes supply content. All faults and transport parameters are simulated. No measured Voyager hardware failures. Compare single-copy V5 with retries against V6. V5's separate mirrored guard in ../TapeV5/guard.json is excluded. No second copy or source hash participates in V6 decoding.

| Scenario | V5 rejected | V6 rejected on first pass | V6 exact after retries |
|---|---:|---:|---:|
| Nominal |0|0|2280|
| Stress |0|2264|2280|
| Drift |0|183|2280|
| Bursts |0|566|2280|
| Permanent |568|0|2280|
| Random |579|0|2280|

See paired.json and V5 for seeds and conditions. The same 2,280 scored windows recur across scenarios. Separately, raw.json covers all ten decompressed files (25,600,224 bytes). Both formats receive a persistent inversion of zero-based bit 24 in every block under nominal conditions. V5 rejected 3,200,028 blocks after retries. V6 matched every byte on one pass with and without damage. All ten damaged-run output hashes match. This fault is within the code's design limit. Test correlated bursts and parity damage next.

From this directory run node build.cjs, python display.py, node bench.cjs and python -B audit.py. Browser regression uses node test.cjs with Playwright and Chrome. Python checks the recorded hashes against the archives and independently executes the predictor. Node performs the byte comparison.
