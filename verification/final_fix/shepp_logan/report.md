# Spoiled GRE simulation results

TR 100 ms and nominal TE 10 ms. The phantom is shepp_logan with table2 material values on a 960 × 960 grid at 0.25 mm. The run manifest records measured timing and material provenance. [Run manifest](run_manifest.json)

## Uniform-phantom verification

At 5° and after 103 dummy repetitions, the mean CSF signal was 0.07130 versus the predicted 0.07074. Absolute relative error was 0.80% and image nonuniformity was 0.00%.

## Scenario 1 and hypothesis H1

The largest sampled WM–GM separation occurred at 45°. Local interpolation estimated the peak at 51.7° (analytical 47.8°). The interpolated crossover was 15.6° (analytical 15.6°). The largest sampled relative WM–GM contrast occurred at 60°.

The simulated peak estimates use local quadratic interpolation between sampled angles.

| Tissue | Analytical Ernst angle | Estimated simulated peak | True T1 (ms) | Fitted T1 (ms) | Error |
| --- | ---: | ---: | ---: | ---: | ---: |
| WM | 27.5° | 29.5° | 832 | 830 | -0.3% |
| GM | 21.9° | 23.3° | 1331 | 1336 | +0.4% |
| CSF | 12.3° | 13.7° | 4300 | 3460 | -19.5% |

The largest absolute ROI signal error across all angles and tissues was 29.3%. The VFA errors report how closely each tissue followed the ideal spoiled-GRE model.

[Signal curves](scenario1/signal_vs_flip.png) · [Contrast curves](scenario1/wm_gm_contrast.png) · [Flip-angle images](scenario1/flip_angle_images.png) · [ROI measurements](scenario1/signals.csv)

## Scenario 2 and hypothesis H2

The sweep used 45°, fixed for the proposal comparison. The predicted WM-relative contrast of a pure lesion was -25.4%. Recovery divides the measured lesion-to-local-WM contrast by that prediction.

| Experiment | FOV (mm) | Matrix | Pixel (mm) | Nominal time (s) | Phase wrap | 1 mm recovery | 2 mm recovery | 3 mm recovery |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| A | 240 | 64² | 3.750 | 6.4 | No | 9% | 8% | 30% |
| A/B | 240 | 128² | 1.875 | 12.8 | No | 13% | 41% | 68% |
| A | 240 | 256² | 0.938 | 25.6 | No | 44% | 75% | 83% |
| B | 180 | 128² | 1.406 | 12.8 | Yes | 23% | 63% | 76% |
| B | 300 | 128² | 2.344 | 12.8 | No | 6% | 42% | 70% |

At fixed FOV, increasing the matrix from 64² to 256² reduced pixel size from 3.750 to 0.938 mm and raised nominal time from 6.4 to 25.6 s. The 1 mm lesion's matched-control recovery rose from 5% to 44%.

Object support along phase encoding spans -110.38 to 110.38 mm. The phase-wrap check compares this interval with each centered FOV. Nominal scan times exclude dummy repetitions.

Fastest tested settings meeting the 2-pixel and no-phase-wrap criteria

- 1 mm lesion — no tested setting met both criteria.
- 2 mm lesion — 240 mm, 256², 25.6 s and 2.13 pixels across.
- 3 mm lesion — 240 mm, 256², 25.6 s and 3.20 pixels across.

[Protocol images and difference maps](scenario2/protocol_images.png) · [Lesion close-ups](scenario2/lesion_closeups.png) · [Protocol measurements](scenario2/protocols.csv) · [Lesion measurements](scenario2/lesion_recovery.csv)

The resolution criterion is evaluated in a noise-free numerical phantom.
