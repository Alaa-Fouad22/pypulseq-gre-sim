# Spoiled GRE simulation results

TR 100 ms and nominal TE 10 ms. The phantom is mrzero with native material values on a 960 × 960 grid at 0.25 mm. The run manifest records measured timing and material provenance. [Run manifest](run_manifest.json)

## Uniform-phantom verification

At 5° and after 89 dummy repetitions, the mean CSF signal was 0.05030 versus the predicted 0.05011. Absolute relative error was 0.38% and image nonuniformity was 0.00%.

## Scenario 1 and hypothesis H1

The largest sampled WM–GM separation occurred at 45°. Local interpolation estimated the peak at 49.0° (analytical 46.0°). The interpolated crossover was 13.6° (analytical 14.3°). The largest sampled relative WM–GM contrast occurred at 90°.

The simulated peak estimates use local quadratic interpolation between sampled angles.

| Tissue | Analytical Ernst angle | Estimated simulated peak | True T1 (ms) | Fitted T1 (ms) | Error |
| --- | ---: | ---: | ---: | ---: | ---: |
| WM | 27.4° | 29.4° | 843 | 857 | +1.7% |
| GM | 20.8° | 22.7° | 1477 | 1528 | +3.4% |
| CSF | 13.1° | 14.3° | 3804 | 3596 | -5.5% |

The largest absolute ROI signal error across all angles and tissues was 13.1%. The VFA errors report how closely each tissue followed the ideal spoiled-GRE model.

[Signal curves](scenario1/signal_vs_flip.png) · [Contrast curves](scenario1/wm_gm_contrast.png) · [Flip-angle images](scenario1/flip_angle_images.png) · [ROI measurements](scenario1/signals.csv)

## Scenario 2 and hypothesis H2

The sweep used 45°, fixed for the proposal comparison. The predicted WM-relative contrast of a pure lesion was -3.6%. Recovery divides the measured lesion-to-local-WM contrast by that prediction.

| Experiment | FOV (mm) | Matrix | Pixel (mm) | Nominal time (s) | Phase wrap | 1 mm recovery | 2 mm recovery | 3 mm recovery |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| A | 240 | 64² | 3.750 | 6.4 | No | 2% | 18% | 28% |
| A/B | 240 | 128² | 1.875 | 12.8 | No | 26% | 40% | 78% |
| A | 240 | 256² | 0.938 | 25.6 | No | 42% | 91% | 97% |
| B | 180 | 128² | 1.406 | 12.8 | Yes | 38% | 69% | 87% |
| B | 300 | 128² | 2.344 | 12.8 | No | 22% | 52% | 70% |

At fixed FOV, increasing the matrix from 64² to 256² reduced pixel size from 3.750 to 0.938 mm and raised nominal time from 6.4 to 25.6 s. The 1 mm lesion's matched-control recovery rose from 4% to 44%.

Object support along phase encoding spans -106.62 to 115.62 mm. The phase-wrap check compares this interval with each centered FOV. Nominal scan times exclude dummy repetitions.

Fastest tested settings meeting the 2-pixel and no-phase-wrap criteria

- 1 mm lesion — no tested setting met both criteria.
- 2 mm lesion — 240 mm, 256², 25.6 s and 2.13 pixels across.
- 3 mm lesion — 240 mm, 256², 25.6 s and 3.20 pixels across.

[Protocol images and difference maps](scenario2/protocol_images.png) · [Lesion close-ups](scenario2/lesion_closeups.png) · [Protocol measurements](scenario2/protocols.csv) · [Lesion measurements](scenario2/lesion_recovery.csv)

The resolution criterion is evaluated in a noise-free numerical phantom.
