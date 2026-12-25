# Voyager 1 | Scale comparison

**Keep Direct 107 as the reference.** It preserves all original scores, uses fewer simulated words than either packed model and averages 51.8% fewer instructions than the 13-byte program on the complete fine blocks. The separate Shape 89 candidate improves cross-scale consistency but changes the meaning of the decisions. Test it alongside Direct until an independently labeled evaluation is available.

Open **Voyager-Scale.html** offline. Run full test on the default February 25, 2012 block, select Coarse, and repeat. The original three switch from Spike to Steady. Shape 89 returns Steady twice. Source preview compares the two encodings before playback. Changing the input leaves the last recording on the track until Record or Run full test replaces it. Select a dropout and press Play to verify rejection of incomplete data. Only complete archive windows appear in the selector. The other presets are synthetic.

## Same-drive replay

The ten cached NASA SPDF Voyager 1 hourly merged data files were rechecked against their saved hashes, row counts and timestamp order. See the [archive directory](https://spdf.gsfc.nasa.gov/pub/data/voyager/voyager1/merged/), sources/provenance.json, the included format guide and ArchiveDrive/README.md. Field 7 gives mean magnetic-field magnitude. These are processed measurements. The drive is a teaching simulation. No live telemetry or original flight tape frames were used.

Archive years were 1978, 1979, 1980, 1989, 1999, 2005, 2011, 2012, 2013 and 2024. Windows were reproduced byte-for-byte from the previous experiment. There are 10,959 non-overlapping eight-hour blocks. All four programs rejected all 8,671 incomplete blocks, including 2,194 entirely blank ones. The 2,288 complete blocks were repeated at a second scale for 13,247 science replays per run. The archived years are reused evidence. There are no NASA ground-truth labels for these five shapes.

The first replay added only the verified Direct 107 image. Its scores, ties and decisions matched both previous programs on all blocks. The second replay included Shape 89. The stored readbacks, masks, track numbers and original program outputs matched the first pass. The same Drive3D page performed record, rewind and playback using tracks 1–7 and a validity block on track 8. The benchmark uses a virtual frame clock after an ordinary browser cycle. No remote requests or transport errors were observed. The browser is a front end to an educational 18-bit processor, separate from the mock mechanics.

| Program | Code | Separate parameters | Total words | Mean fine instructions | Mean coarse instructions | Changes out of 2,288 |
|---|---:|---:|---:|---:|---:|---:|
| 13-byte | 137 | 6 | 169 | 413.11 | 407.13 | 1,487 |
| 36-bit | 147 | 2 | 175 | 1,609.11 | 1,603.13 | 1,487 |
| Direct 107 | 81 | 0 | 107 | 199.11 | 193.13 | 1,487 |
| Shape 89 | 63 | 0 | 89 | 175.42 | 175.35 | 116 |

Totals include 9 input words and 17 register and program-counter words. Direct and Shape store rules in code. ROM files serialize opcodes as 16-bit values. Counts exclude host utilities, transport, display, input conversion and scale metadata. Instructions describe simulated work, not elapsed time.

## What changed with scale

For each block, subtract its smallest valid reading in picotesla, then round half up to bytes with a step of max(scale floor, ceiling of span / 255). Fine starts at 1 pT and coarse at 10 pT. The floor can increase to fit the block. Input rounding can erase information. A cleared validity bit preserves gaps, distinct from legitimate zeros.

- Original three changed decisions on 64.99% of pairs. Shape 89 changed on 5.07%, a 92.20% relative reduction. It stabilized 1,390 previously changing cases and introduced 19 new changes. Both changed on 97 pairs and both stayed stable on 782.
- Excluding pairs with an original tie at either scale leaves 1,984 pairs. Direct still changed 1,206 times versus 100 for Shape. The new rule makes a definite decision on every complete block.
- Shape disagreed with Direct on 1,514 fine blocks (66.17%). In particular it called 684 of Direct's 741 Spike cases Steady. Fine counts for Shape were 1,326 Steady, 470 Ramp, 413 Step, 74 Spike and 5 Frozen. Stability cannot identify which interpretation is physically correct.
- 94 of Shape's 116 changes occurred when the coarse span was at most two counts. Four varying blocks became constant. The viewer flags low range without changing any result. This warning is descriptive and outside the 89-word budget.
- For all 1,472 nonconstant fine blocks that could safely be doubled, x → 2x + 1 and x → 255 − 2x each changed 180 Direct labels and zero Shape labels. These transformations introduce no new rounding.

## Shape 89 rules

The program uses integer comparisons and byte samples only. Let S be span, D absolute endpoint displacement, T sum of absolute adjacent changes, P largest absolute adjacent change and Q largest absolute change between adjacent signed differences. It applies these rules in order.

1. Reject a missing sample as Unknown. A constant input is Frozen.
2. A dominant reversal with 3Q > max(2T, 4S) is Spike.
3. If 5D < 2T, return Steady.
4. If 2P > S, return Step. Otherwise return Ramp.

With exact affine input changes and nonzero gain, each magnitude scales by the same absolute gain. This preserves every comparison when the resulting bytes are exact. The largest comparison operand is at most 2 × 7 × 255 = 3,570. The program avoids division and the original 127-count feature clipping. This argument does not apply to lossy quantization, saturation or missing points. Shape is a new decision rule with no output score vector. Its thresholds were informed by development signals with seed 72021. No coefficients were fitted to NASA outcomes.

## Separate synthetic test

The ROM and source hashes were locked before assessment. A fresh stored seed generated 1,000 examples per class using the lab's existing level-1 noise generator. These are new draws from familiar rules. Repeated byte patterns are possible. Every transform uses the same 5,000 labels and preserves the original target even when rounding makes the pattern ambiguous.

| Input | Direct 107 | Shape 89 |
|---|---:|---:|
| Original | 4,961 (99.22%) | 4,830 (96.60%) |
| Triple gain after subtracting the minimum, plus 8 | 3,978 (79.56%) | 4,830 (96.60%) |
| Halved and rounded | 4,760 (95.20%) | 4,796 (95.92%) |
| Quartered and rounded | 3,658 (73.16%) | 4,689 (93.78%) |

Shape missed 49 of 1,000 native synthetic spikes, all labeled Steady. Direct missed zero. The next useful test is a blinded review of disagreements, especially Spike versus Steady, with explicit duration and amplitude definitions. Do not use agreement or fewer flips as a proxy for detection accuracy.

## Audit and reproduction

All 52,988 machine outputs from the four-way pass were checked in Python against separately executed ROMs and direct scalar equations. All 255 incomplete masks were exercised on every program. The final viewer reproduced all 4,576 complete configurations and passed fine, coarse and dropout browser cycles. It needs no dependencies to open.

The CSV lists both encodings, source readings, encoded bytes, mask, four labels and instruction counts. comparison.json includes per-year and range breakdowns and synthetic confusion matrices. Matrix rows are Steady, Ramp, Step, Spike and Frozen, with Unknown appended as the last prediction column. Browser files three.json and four.json are separate runs of the same records. The controls are for simulation only.

To reproduce, extract the full package, keep its folder layout and run inside VoyagerLab/ScaleDrive with Python 3, NumPy, Node.js, Playwright and Chrome available. Use assertions enabled. Preserve the existing shape-lock.json. The commands regenerate experiment files inside the extracted copy.

1. python -B prepare_run.py
2. node replay.cjs
3. python -B baseline.py
4. python -B shape.py
5. python -B prepare_run.py --shape
6. node replay.cjs
7. python -B validate.py
8. python -B display.py
9. node test-display.cjs

