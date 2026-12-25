# Voyager 1 | Archived magnetic-field replay

25 December 2026 · Drive3D and Sim36 · Offline simulation

Open **Voyager-Archive.html** and click **Run full test**. The default input begins on 25 February 2012 at hour 16. Change Fine to Coarse and run the test again. The first result is Spike and the second is Steady for both classifiers. The selector includes all 2,288 complete blocks. Play recalls the existing recording, while Run full test replaces the selected track. The CSV includes the incomplete blocks as well.

## Main outcome

Both frozen programs returned identical score lists, labels and abstentions on every replay. On the 2,288 complete fine-scale blocks the 36-bit program averaged 1,609.11 simulated instructions and the 13-byte program 413.11. The difference was 1,196 instructions on average. These are processor simulation counts. They exclude time for conversion, transport, rendering and verification. The existing Sim36 memory accounting gives 175 versus 169 simulated 18-bit words respectively, including code, model, inputs and processor state. The 36-bit payload uses two model words versus six, but its decoder adds ten code words.

| Decision on complete blocks | Fine, both models | Coarse, both models |
|---|---:|---:|
| Steady | 64 | 1,258 |
| Ramp | 274 | 263 |
| Step | 973 | 362 |
| Spike | 741 | 300 |
| Frozen | 5 | 9 |
| Unknown from tied scores | 231 | 96 |

These hourly measurements have no independent truth labels for the five synthetic shape classes. The comparison measures equivalence and sensitivity. It cannot establish classification accuracy, a hardware malfunction or a physical event. Both formats encode the same coefficients. There was no training or tuning.

**The important sensitivity** is that changing the encoder changed 1,487 of 2,288 outcomes (64.99%), including ties. Four varying blocks collapsed to constant values under the coarser encoding. At fine scale, 811 complete blocks exceeded the classifier's internal span limit of 127 counts. The magnitude of this effect varies by year. Inspect the year breakdown and transitions in summary.json. Both encodings are experimental. Before using any event labels, define a physical scale and obtain independent annotations on separate time intervals.

## Records and preprocessing

The lab's cached [NASA SPDF Voyager 1 merged archive](https://spdf.gsfc.nasa.gov/pub/data/voyager/voyager1/merged/) and [hourly dataset entry](https://helio.data.nasa.gov/dataset/Voyager1_MAGandPLS_PT1H) provide processed scientific records. No original tape frames or live telemetry were used. The included provenance.json identifies the source URLs, download dates and local reference hashes. All 10 decompressed annual files and the format guide passed those byte-length and SHA-256 checks. They were not downloaded again. Other lab projects have previously examined these years.

- Years included are 1978, 1979, 1980, 1989, 1999, 2005, 2011, 2012, 2013 and 2024. All 87,672 expected timestamp positions were checked for order. Of these, 46,226 contained a valid value for field 7, the hourly mean of magnetic-field magnitude in nT.
- The source format guide vy1mgd.txt specifies the field and the all-nines gap convention. We converted exactly to integer picotesla and excluded the source sentinel 999.999 nT. No interpolation, concatenation across gaps or extrapolation was used.
- Each day yields three disjoint eight-hour blocks starting at hours 00, 08 and 16. Of 10,959 blocks, 8,671 had at least one gap including 2,194 with no measurements. Both programs rejected every incomplete block. The 2,288 complete blocks yielded 2,057 unique winning labels and 231 ties at fine scale. Gaps are distinct from ties. This complete subset overrepresents early years.
- For each block subtract the smallest present measurement. Divide by the greater of the scale floor and the ceiling of the present span divided by 255, then round half up. Fine has a floor of 1 pT per count, coarse uses 10. No byte overflow. Offsets and scale factors are external metadata. Missing positions carry a zero placeholder and a cleared validity bit. An all-missing block uses offset zero internally.
- Exact transport means the encoded bytes and masks came back unchanged. The original physical measurements are recoverable exactly from bytes with scale and offset in 2,107 complete fine blocks and 1,726 coarse blocks. Otherwise rounding loses precision. This encoding is a test interface, not an archival storage recommendation.

## Validation and reproduction

An ordinary browser cycle used the unmodified Drive3D page on the February 2012 example. The batch runner then used the same page with drawing and status refresh suppressed and a virtual frame clock. In groups of up to seven science blocks, track 8 recorded and replayed their validity masks. Tracks 1–7 recorded, rewound and played the encoded science data. A playback adapter applied the recovered masks before the original decode function. Every payload and mask was checked. Synthetic dropout was off.

All 10,959 primary blocks plus the 2,288 complete-block repeats at the second scale produced 13,247 science replays, plus 1,893 mask-block replays. A separate Python emulator verified each browser result and instruction count using hash-checked ROMs and models. Scalar integer equations independently checked the labels and scores. The viewer was tested separately at both scales, across all year selectors and at phone width. No external browser requests were observed.

To reproduce in the extracted VoyagerLab/ArchiveDrive directory, use Python 3 with assertions enabled, Node.js with Playwright, and Chrome. The HTML itself needs just a modern browser.

1. python prepare.py
2. node bench.cjs
3. python -B check.py
4. python -B viewer.py
5. node test-viewer.cjs

Voyager-replay.csv contains one row per science replay with date, source readings, encoded bytes, mask, scales, model labels, instruction counts and shared scores. Blank readings indicate gaps. The first hour is expressed as YYYY-MM-DDTHH. browser.json retains both independent program outputs. All source data and the original mock drive are included for offline reproduction.
