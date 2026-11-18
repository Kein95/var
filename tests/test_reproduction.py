"""Re-run the whole pipeline on a copy of data/ and check every released file byte for byte.

The SHA-256 values are the ones printed in the README; a change to the data, the scorer or a
supplement template has to update both, on purpose.
"""
import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
STEPS = ["score", "validate_anchors", "invariance", "supplements"]
EXPECTED = {
    "output/var-scored.json": "9d6f90f2395ec7d655b5cfbcde40ff801b6ce51fedf10538b9e8fb3e233fbe36",
    "output/validation-summary.json": "df1db25c5eb7909271a1959a077c20a7cc03ebb2127adfd79bd8cf9f69fc0da4",
    "output/invariance-summary.json": "0b65fe1a511d3bf8b32bbf08496fa3e435e7b555631be98c4f7ac0b07526a725",
    "output/excluded-out-of-scope.txt": "659a964283e290464db8aecbadb530471931b61c24af3b93ae47cacc7f2d06c6",
    "output/validation-errors.txt": "9f218922a33cf9f81d75f461cc9af44c3b3b3c8e023112d329c3ab2de8af70a2",
    "supplements/supp-a-anchor-recovery.md": "ffbadf5b83b4e2d6b93de316b7faed7324c5eca9c690b4d0d0113e5df86f9429",
    "supplements/supp-b-calibration-rounds.md": "83e68c19dd923f2993cafd5ec1d0612d5b819ffe9dc8ed21039cdb234bb64455",
    "supplements/supp-c-dataset-statistics.md": "2439997dbd9902786240777521bd2c8fb868d1cc3ff9683561916b40b5e352e7",
    "supplements/supp-d-all-records.md": "2f26a286167b06ef9836e9d9456f5647719549111302fa7f29ccb6d16c28310b",
}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture(scope="module")
def rebuilt(tmp_path_factory):
    """A fresh root holding only data/; every output is regenerated into it."""
    root = tmp_path_factory.mktemp("var")
    shutil.copytree(REPO / "data", root / "data")
    env = {**os.environ, "VAR_ROOT": str(root)}
    for step in STEPS:
        subprocess.run([sys.executable, "-m", f"var_rating.{step}"], env=env, check=True,
                       capture_output=True)
    return root


@pytest.mark.parametrize("rel", sorted(EXPECTED))
def test_rebuilt_file_matches_release(rebuilt, rel):
    assert sha256(rebuilt / rel) == EXPECTED[rel]


@pytest.mark.parametrize("rel", sorted(EXPECTED))
def test_committed_file_matches_release(rel):
    assert sha256(REPO / rel) == EXPECTED[rel]


def test_figures_build(rebuilt):
    """The figure script asserts its counts against Tables II and V; PDFs are not hashed (fonts vary by OS)."""
    pytest.importorskip("matplotlib")
    env = {**os.environ, "VAR_ROOT": str(rebuilt)}
    subprocess.run([sys.executable, "-m", "var_rating.figures"], env=env, check=True, capture_output=True)
    assert len(list((rebuilt / "figures").glob("fig*.pdf"))) == 8
