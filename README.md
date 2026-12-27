# VoyagerLab

## Latest release | Tape V6

[Offline 3D drive](VoyagerLab/TapeV6/Voyager-Tape-V6.html) | [V6 results and limits](VoyagerLab/TapeV6/README.md) | [V5 benchmark](VoyagerLab/TapeV5/README.md)

Download and extract the repository to run the viewer. Watch 43 matches the previous predictor in replay. Single-copy parity recovered all ten archived files under a simulated single-bit fault per frame.

## Tape V4

Open [Voyager-Tape-V4.html](VoyagerLab/TapeV4/Voyager-Tape-V4.html) after extracting the repository. Choose **Weak + noisy** and compare single-pass playback with same-speed and slower retries. Both adaptive policies restored all ten archived file hashes in this simulated stress test. Slowing down gave no additional recovery. Shape 89 caught only 12.3% of next-frame failures in the varying-signal experiment.

[Results and reproduction](VoyagerLab/TapeV4/README.md) · [V3 transport model](VoyagerLab/TapeV3/README.md) · [V2 magnetic tape](VoyagerLab/TapeV2/README.md)

## Original comparison

An offline 3D tape recorder and four small signal classifiers running on a simulated 18-bit processor. Try the same eight hours of Voyager 1 magnetic-field measurements at two resolutions, then compare the decisions and instruction counts.

## Try the recorder

Download the repository with **Code → Download ZIP**, extract it, then open [Voyager-Scale.html](VoyagerLab/ScaleDrive/Voyager-Scale.html) in a modern browser. The page contains the model, measurements and interpreter. It needs no server or installation.

1. Choose **Run full test** on the default February 25, 2012 block.
2. Change **Fine** to **Coarse** and run the test again. The original three programs switch from Spike to Steady. Shape 89 returns Steady twice.
3. Set **Playback dropout** to sample 4. Press **Play** to check how each program handles a missing reading. Turn dropout off and replay to recover the original recording.

## Results from the archive

The simulator replayed 10,959 eight-hour windows from ten selected years. All four programs declined the 8,671 incomplete windows. The remaining 2,288 windows ran at both resolutions. A change means that the program assigned a different label after the same measurements were encoded more coarsely.

| Program | Total 18-bit words | Mean instructions at fine scale | Changed labels |
|---|---:|---:|---:|
| 13-byte baseline | 169 | 413.11 | 1,487 |
| 36-bit payload | 175 | 1,609.11 | 1,487 |
| Direct 107 | 107 | 199.11 | 1,487 |
| Shape 89 | 89 | 175.42 | 116 |

**Direct 107** reproduced every original score and decision. **Shape 89** changed fewer labels across resolutions, but disagreed with Direct on 1,514 fine-scale blocks. The archive supplies no ground truth for these five shape classes. On a separate 5,000-example synthetic test, Direct scored 99.22% and Shape scored 96.60% at native scale. Tripling the gain produced 79.56% and 96.60%, respectively.

## Reproduce and inspect

- [Experimental method and reproduction commands](VoyagerLab/ScaleDrive/README.md)
- [Per-window readbacks and predictions](VoyagerLab/ScaleDrive/Archive-comparison.csv) and [summary with confusion matrices](VoyagerLab/ScaleDrive/comparison.json)
- [Shape 89 program](VoyagerLab/ScaleDrive/shape.py) and [independent checks](VoyagerLab/ScaleDrive/validate.py)
- [Archive processing](VoyagerLab/ArchiveDrive/README.md), [input provenance](VoyagerLab/sources/provenance.json) and [file checksums](SHA256SUMS.txt)

The simulated memory totals include code, parameters, inputs and processor state. Graphics, storage, host software and signal conversion are outside that budget. The mock drive and processor are educational approximations. No flight software, live spacecraft access or hardware compatibility is implied.

## Acknowledgements

We thank NASA’s Space Physics Data Facility, its [Coordinated Heliospheric Observations archive](https://spdf.gsfc.nasa.gov/pub/data/voyager/voyager1/merged/) and the [Voyager magnetometer team led by principal investigator Norman Ness](https://cdaweb.gsfc.nasa.gov/istp_public/data/voyager/documents/vgrmag_website/investigator.html) for the measurements. The original 3D illustration draws on the [NASA/JPL-Caltech Voyager recorder photograph](https://science.nasa.gov/image-detail/voyager-digital-recorder/). This is an independent project.
