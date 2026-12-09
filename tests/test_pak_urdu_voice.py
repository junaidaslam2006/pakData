import pandas as pd
import pytest

import pakdata
from pakdata import load_pak_urdu_voice
from pakdata._datasets import pak_urdu_voice as mod

STYLES = {"neutral", "conversational", "formal", "questioning", "exclamatory", "narrative", "expressive"}


def test_shape_and_columns():
    b = load_pak_urdu_voice(as_frame=True)
    df = b.frame
    assert df.shape[1] == 46
    assert 1100 <= len(df) <= 1159
    assert list(df.columns[:3]) == ["clip_id", "take_id", "text"]
    assert df.columns[-1] == "style"
    assert isinstance(df["style"].dtype, pd.CategoricalDtype)
    assert set(df["style"].astype(str)) == STYLES
    assert set(b.target_names) == STYLES
    assert df["clip_id"].is_unique
    assert df.notna().all().all()
    assert b.version == "2026.12" and b.license == "CC BY 4.0"
    assert "Ahmad, Junaid" in b.citation


def test_leakage_guard():
    b = load_pak_urdu_voice(as_frame=True)
    for col in ("clip_id", "take_id", "text", "style"):
        assert col not in b.feature_names
    assert len(b.feature_names) == 42
    X, y = load_pak_urdu_voice(return_X_y=True)
    assert all(pd.api.types.is_numeric_dtype(X[c]) for c in X.columns) if isinstance(X, pd.DataFrame) else X.ndim == 2


def test_values_plausible():
    df = load_pak_urdu_voice(as_frame=True).frame
    assert df["clip_id"].between(1, 1160).all()
    removed = [26, *range(30, 40), 172, 173, *range(401, 405), 455, *range(465, 470), *range(724, 747)]
    assert not df["clip_id"].isin([400, *removed]).any()  # removed / never recorded
    assert df["duration_sec"].between(0.9, 13).all()
    assert df["pitch_median_hz"].between(60, 400).all()
    assert df["voiced_fraction"].between(0, 1).all() and df["pause_fraction"].between(0, 1).all()
    assert df["n_chars"].corr(df["duration_sec"]) > 0.8
    # questions keep their pitch up at the end; statements fall
    med = df.groupby("style", observed=True)["pitch_end_change_semitones"].median()
    assert med["questioning"] > med["neutral"]
    # clips of one take are contiguous sentence ranges named after the take
    for take, g in df.groupby("take_id"):
        lo, hi = (int(x) for x in (take.split("-") + [take])[:2])
        assert g["clip_id"].between(lo, hi).all(), take


def test_fetch_audio_is_exported_and_safe(tmp_path):
    assert pakdata.fetch_pak_urdu_voice_audio is mod.fetch_pak_urdu_voice_audio
    with pytest.raises(OSError):
        mod.fetch_pak_urdu_voice_audio(data_home=tmp_path, download_if_missing=False)


def test_text_is_urdu_script_only():
    df = load_pak_urdu_voice(as_frame=True).frame
    assert not df["text"].str.contains("[\u0900-\u097f]").any()  # no stray Devanagari letters


def test_fetch_audio_refuses_stale_cache(tmp_path):
    folder = tmp_path / "pak_urdu_voice_audio"
    folder.mkdir()
    (folder / ".complete").write_text("0" * 64, encoding="utf-8")  # an older zip's checksum
    with pytest.raises(OSError):
        mod.fetch_pak_urdu_voice_audio(data_home=tmp_path, download_if_missing=False)
    (folder / ".complete").write_text(mod.AUDIO_SHA256, encoding="utf-8")
    assert mod.fetch_pak_urdu_voice_audio(data_home=tmp_path, download_if_missing=False) == folder
