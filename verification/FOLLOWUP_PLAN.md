# Spoiling and averaging follow-up

The baseline remains 117° quadratic RF spoiling with two Gx phase cycles per reconstructed voxel. Copy the cached source phantom to a separate run directory and repeat both original studies after the NEX change. Compare their Pulseq files, acquired arrays and output tables against the archive.

Keep B0, B1, relaxation, diffusion, TR, TE, FOV, matrix, flip angles, tissue ROIs and VFA fitting identical across the spoiling arms. Use the following comparisons.

| Arm | RF increment | Gx spoiler cycles per pixel |
| --- | ---: | ---: |
| Baseline | 117° | 2 |
| RF phase 115.4° | 115.4° | 2 |
| RF phase 169° | 169° | 2 |
| Stronger spoiler | 117° | 8 |
| RF phase 169° and stronger spoiler | 169° | 8 |

The alternative phase increments have been tested in liquid phantoms, and larger gradient moments can reduce contributions from spatially displaced pathways. Eight cycles is a fourfold sensitivity test under the existing timing and axis limits. A larger constant moment can leave rephased pathways intact, especially without diffusion. [Leupold et al., RF phase increments](https://doi.org/10.1371/journal.pone.0324455) · [Leupold et al., gradient and RF spoiling](https://doi.org/10.1002/mrm.30318)

Use the original 5% relative T1 error screen for WM, GM and CSF. Also screen the 45°, 60° and 90° CSF ROI signals against the independent ideal-spoiled image with the same anatomy and readout. A candidate should stay within 5% at each angle and within 1% in the CSF ROI under simulation settings and additional dummy cycles. These are diagnostic thresholds for this comparison. Validate the best fitting candidate with additional phase-matched dummy repetitions, tighter PDG settings and the Scenario 2 geometry. Treat apparent improvement in a single fit as provisional.

Read RF, ADC and spoiler events from the exported files. Compare uniform CSF at 60° and 90° with explicit Bloch rotations. Split the simulated complex slab signal into the primary excitation and other emitted terms at the center sample to diagnose interference. Perform the comparison on acquired signals.

For NEX, acquire complete passes in repeat-major order with a single shared dummy preparation and continuous RF cycling. Verify the sample count and timing and compare the output with a separate complex mean of the individual MRzero passes. Run both encoding paths, the existing tests and the independent tests. Record the original diagnostic CSF failure if it remains.
