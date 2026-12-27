# Tape V4 | Can a shape classifier warn of a failed read?

Open **Voyager-Tape-V4.html** offline. Choose Weak + noisy and run a full test. Compare V3 one pass, V4 same speed and V4 slow retries using Play without changing the seed. Each animation summarizes all passes. V2 fixed faults disable retries. The four science classifiers still operate on accepted data. The separate forecasting benchmark runs in predict.cjs.

## What worked

On the same 25,600,224 decompressed NASA SPDF bytes as V3, both adaptive policies recovered all 204,801,792 payload bits and reproduced all ten original SHA-256 digests. The stress condition uses 42% retained amplitude and 22% head noise from V3. The same first-pass seeds and pack positions reproduce V3 error counts. Nominal playback had zero errors in both versions.

| Stress policy | Wrong bits | Erased bits | Rejected frames |
|---|---:|---:|---:|
| V3 single pass | 294,885 | 15,004,005 | 3,193,709 |
| V4 up to 3 passes, either rate | 1,563 | 0 | 1,964 |
| V4 up to 7 passes, either rate | 0 | 0 | 0 |

Of 3,200,028 blocks, 6,319 passed on read one, 3,191,745 first passed on read three, 1,963 on read five and one on read seven at the slow retry setting. That took 9,591,376 frame reads. The first read uses the V3 hard decoder. On rejection, sum the signed voltage differences of each complementary cell pair across passes, including the first. Check CRC after three, five and seven reads. The reference bytes never choose the result. The interactive QA display additionally gates classification on reference equality. Soft combining uses host memory beyond Shape 89's budget.

Changing the retry rate from 21.6 to 7.2 kbps yielded no extra recovery. V3 has speed-dependent startup but no assumed noise reduction for slow reading. The slow rate costs three times as much transfer time per retry, excluding repositioning. The new decoder and fresh noise draws both matter. On 13,247 stress replays of the encoded archive, repeating identical noise with the paired decoder left 5,445 rejections versus eight with fresh noise after three reads. This simulation does not demonstrate recovery of permanently destroyed tape or actual Voyager hardware performance. CRC collisions remain possible.

## Forecasting is a different task

We repurposed the frozen 63-instruction Shape ROM plus 26 state/input words. The inputs are counts of cells below 0.22 absolute voltage for the eight preceding frames. The target is next-frame V3 rejection. Ramp, Step and Spike trigger warnings. Compare the mean weak count ≥8 and previous rejection. These are exploratory rules. Neither the history nor a ground-truth answer leaks forward from the target frame. Each scenario resets at the start of each encoding and excludes eight warmup frames per encoding. The 13,247 blocks repeat the earlier 10,959 fine and 2,288 coarse benchmark. Their simulated order is not a historical spacecraft operating timeline.

| Warning on varying signal | Caught / 2,745 | False alarms | Recall | Precision |
|---|---:|---:|---:|---:|
| Shape 89 | 338 | 2,104 | 12.3% | 13.8% |
| Mean count | 2,496 | 1,699 | 90.9% | 59.5% |
| Prior rejection | 1,647 | 1,099 | 60.0% | 60.0% |

Varying retention follows 0.68 + 0.25 cos(2πn/512), updated every 32 blocks, with 17% noise. The predictable schedule can favor history-based warnings. Proactive slow playback on Shape warnings did not reduce first-pass rejections. Prefer CRC-triggered same-speed retries. The forecast requires new validation on independent physical traces before use.

## Reproduction

From this folder run node raw.cjs and node predict.cjs, then python -B verify.py. Use Node 26 and Python 3. Browser rebuild and tests use python build.py and node test.cjs with Chrome and Playwright. Read raw.json for byte-level metrics and digests, predictions.csv for individual forecasts, and predictions.json for the three scenarios. The verifier compares hashes against the source manifest and separately recomputes all 39,693 forecast labels in Python. The experiment uses the sibling TapeV2, TapeV3, ScaleDrive, ArchiveDrive and sources folders. See the V3 documentation for assumptions and credits. No flight connection or physical testing.
