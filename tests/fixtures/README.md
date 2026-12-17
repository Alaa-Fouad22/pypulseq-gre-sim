# MRI test fixtures

`numerical_brain_cropped.mat` is an unchanged copy of the MRzero Core numerical
brain example used by the proposal. The copy matches the archived source at
SHA-256 `f32dcc37838e973caae1fc75deb0a803f4bee2bff29fb12589ae0ef5ec63f381`.
It provides the five PD, T1, T2, B0 and B1 channels for offline loader, native
material and simulation checks. The MRzero project notice and license text
are in [MRzero-LICENSE](MRzero-LICENSE). [Upstream numerical brain fixture](https://github.com/MRsources/MRzero-Core/blob/main/documentation/playground_mr0/numerical_brain_cropped.mat)

Tests generate malformed MAT files and an artificial grid with WM at the edge
in a temporary directory. The edge grid exercises placement rejection. The
independent regression acquires its own Pulseq, smoke and scenario outputs
using the pinned MRzero input. Historical acquisition artifacts and their
checksums are separate from these fixtures.
