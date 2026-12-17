# Verification plan

1. Inventory the project and existing data. Record versions, configuration, and SHA-256 hashes of tracked files and existing results.
2. Compare model outputs with an independent longitudinal recurrence, bounded numerical optimization, explicit VFA regression, and SI-unit acquisition calculations.
3. Re-open each existing Pulseq file and integrate its exported trapezoids at the ADC sample times. Check RF, RF and ADC phase, event timing, spoiler moments, sampled k-space, and hardware limits. Independently compare the trajectory with both libraries.
4. Run a small CPU MRzero acquisition and compare direct spatial encoding with the production encoding. Check uniform signal scaling and an asymmetric object with known coordinates.
5. Rerun both complete studies with the original settings and a separate output directory. Recompute the image, ROI, VFA, and lesion metrics from the acquired arrays and inspect the figures.
6. Isolate threats to validity with an ideal-spoiled imaging baseline, a CSF steady-state control, and a PDG pruning sensitivity check. Compare source references, the proposal, and the measured results.
7. Run existing and new tests, confirm the original hashes, and summarize evidence, limitations, and prioritized corrections.

The verification uses local CPU simulation. New data, logs, tests, and plots stay under this directory.
