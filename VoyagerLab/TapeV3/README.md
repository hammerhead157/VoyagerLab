# Voyager Tape V3 | Offline transport sensitivity study

Open Voyager-Tape-V3.html and click Run full test. Set Weak + noisy, then Play. Return to Nominal and Play to repeat the same recording with the original channel. Use the tape position slider to compare pack sizes. The 3D flanges keep their outside dimensions. The two circles show wound media. The eight interactive tracks retain one V2 test frame each in memory.

## Documentary basis

[NASA launch press kit 77-136, data storage subsystem, p. 27](https://epizodsspace.airbase.ru/bibl/inostr-yazyki/nasa/1977/NASA_Press_Kit_Voyagers_1_and_2_%28Release-No_77-136%29_04-08-1977.pdf#page=31) describes a belt transport, 328 m of half-inch tape, eight sequential tracks and approximately 536 million bits. Record choices are 115.2 and 7.2 kbps. Playback choices are 57.6, 33.6, 21.6 and 7.2 kbps. These are design options, not a statement about current operating modes. [NASA NTRS, Voyager 2 Uranus encounter, pp. 66–67](https://ntrs.nasa.gov/api/citations/19910073731/downloads/19910073731.pdf#page=74) documents a subset on the sister ship. No exact mechanical or analog calibration was found in those documents.

## Assumptions and boundaries

Dividing usable capacity evenly across full track length implies 67 million bits per track and 4.896 micrometres per bit. Derived linear speeds exclude gaps and leader. V2 laboratory frames retain 64 payload bits, eight validity bits, CRC-8 and two cells per bit. This is an experimental code. The speed and capacity estimates treat all 80 bits as using this nominal pitch.

Estimated pack radius squared equals hub radius squared plus wound length times thickness divided by pi. Default 22 mm hub radius, 12 micrometre effective thickness, 1,400 kg/m³ density, zero air gap. Flange diameter unknown. Each spool uses annular inertia plus 0.000020 kg m² hardware. Rotor inertia 0.000008 kg m², drive radius 10 mm, torque limit 0.012 N m. Equivalent belt mass sums inertia divided by squared radius. A one millisecond speed controller models startup, linear drag and a first-order take-up tension estimate around 0.45 N. The sweep changes one parameter at a time except combined stress.

The read channel applies retained signal, a tension-dependent contact factor, adjacent-cell mixing from startup lag and normalized additive approximate Gaussian noise. Nominal amplitude retention 95%, noise RMS 6.5% of unit amplitude. Weak 42%, noisy 22%, loose 0.09 N. Equal seeds give repeatable noise. These are deliberately chosen test inputs. Retention is a signal-loss proxy with no mapping to age. No measured sensor spectrum, belt elasticity, actual magnetic transition response, flight framing or ground-truth spacecraft error rates are modeled. The speed response is evaluated at 400 ms for readback effects. Animation time and reel travel are enlarged. Write and read startup are evaluated together at playback. Cells retain V2 polarity. Changing noise affects readback without physically damaging stored cells.

## Runs

In TapeV3 run node compare.cjs and node sweep.cjs. Build with python build.py and test with node test.cjs using Node, Playwright and Chrome. The HTML requires only a browser. Input files are the previous experiment's data. See sources/provenance.json for NASA SPDF COHO sources and hashes. Credit to the Voyager MAG team and Norman Ness. These are hourly merged ASCII products, not original telemetry.

The 13,247-block run matches the previous four-model inputs and replays V2 and V3 with identical post-channel faults. It includes 10,959 fine windows and 2,288 complete coarse repeats. The pack position is swept across the tape every 32 frames for sensitivity. Source gaps are encoded with a validity mask. Channel acceptance does not establish scientific completeness. The raw pass streams all 10 files in eight-byte blocks across four virtual passes, alternating direction, recalculating pack parameters every 4,096 frames and at track boundaries. Raw V2 comparison uses the saved V2 baseline. Each frame is independently aligned. The 24 sweep rows use the same 2,288 complete fine inputs at three positions with paired seeds.

See results.json and sweep.csv. Wrong bits exclude erased bits. Counts concern payload only. Rejections can also be caused by validity or CRC damage. Silent counts accepted payload or mask errors. No silent errors observed in the main run does not guarantee universal detection. The model does not correct corrupted data. These tests compare transport integrity, not classifier accuracy.
