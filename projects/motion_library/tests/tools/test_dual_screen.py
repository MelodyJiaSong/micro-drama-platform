import pytest

from tools.dual_screen import frame_alignment_error


@pytest.mark.parametrize("actual,source_seconds", [(250, 8.008), (250, 3.2032), (250, 4.0)])
def test_frame_alignment_rejects_blender_default_range(actual, source_seconds):
    report = {"frame_start": 1, "frame_end": actual, "fps": 30.0}

    assert "does not match" in frame_alignment_error(report, source_seconds)


@pytest.mark.parametrize("actual,source_seconds", [(240, 8.008), (299, 10.013908), (135, 4.52)])
def test_frame_alignment_allows_container_rounding(actual, source_seconds):
    report = {"frame_start": 1, "frame_end": actual, "fps": 30.0}

    assert frame_alignment_error(report, source_seconds) is None
