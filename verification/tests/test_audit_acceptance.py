"""Explicit unmet checks. Kept separate from the default regression tests."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import audit
import reference as ref


def test_nondefault_nex_changes_acquired_repetitions():
    cfg = audit.configuration()
    cfg["sequence"]["NEX"] = 2
    seq = audit.sequence.build_gre(45,240,64,cfg,n_dummy=0)
    adc_lines = sum(seq.get_block(i).adc is not None for i in seq.block_events)
    assert adc_lines == 2*64, "NEX=2 only changes the reported scan-time calculation."


def test_csf_vfa_agrees_with_ground_truth_within_audit_screen():
    """Use an explicitly diagnostic 5% accuracy screen, absent from the proposal."""
    with np.load(audit.OUT/"reproduction/scenario1/images.npz") as data:
        signals = data["magnitude"][:,data["CSF"]].mean(axis=1)
        fitted, *_ = ref.vfa(signals,data["angles_deg"],100)
    truth = audit.configuration()["tissues"]["CSF"]["T1"]
    assert abs(fitted/truth-1) < .05, f"CSF fit {fitted:.1f} ms versus {truth:.1f} ms."
