"""pak_urdu_voice: one row per recorded Urdu sentence (single speaker), with audio features."""

from __future__ import annotations

import hashlib
import os
import shutil
import urllib.request
import zipfile
from pathlib import Path

from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_urdu_voice",
    title="Urdu sentences read aloud by one speaker: acoustic features and sentence style",
    task="classification",
    default_target="style",
    source="Junaid Ahmad, own recordings (single speaker); sentences prepared with AI assistance",
    license="CC BY 4.0",
    version="2026.12",
    # clip_id is an index and text is the sentence itself (its punctuation gives the style
    # away: ؟ for questions, ! for exclamations), so neither is ever a feature.
    # take_id is the raw recording the clip was cut from: use it as the group in GroupKFold.
    exclude_from_features=("clip_id", "take_id", "text"),
    categorical=("style",),
    citation=(
        "Ahmad, Junaid (2026). Urdu sentences read aloud by the author (sentences prepared "
        "by the author with AI assistance), recorded 2026, 24 kHz mono. Licence: CC BY 4.0 "
        "(https://creativecommons.org/licenses/by/4.0/). Changes made by pakdata: clips "
        "whose audio did not match their sentence removed; acoustic features computed with "
        "librosa (pakdata snapshot 2026.12)."
    ),
)

load_pak_urdu_voice = make_loader(INFO)

# The raw clips (FLAC) are too large to ship inside the package; they are downloaded once
# on request and cached. AUDIO_SHA256 is checked so a changed or damaged file is refused.
AUDIO_URL = (
    "https://huggingface.co/datasets/junaid008/pak_urdu_voice/resolve/main/"
    "pak_urdu_voice_audio.zip"
)
AUDIO_SHA256 = "57734f2bb8aac40f24eeed464c22e33fcd873067154cab2833a849c51cdf377c"


def _data_home(data_home=None) -> Path:
    home = data_home or os.environ.get("PAKDATA_HOME") or Path.home() / "pakdata_data"
    return Path(home).expanduser()


def fetch_pak_urdu_voice_audio(data_home=None, download_if_missing=True) -> Path:
    """Download the recordings behind ``load_pak_urdu_voice`` and return their folder.

    The folder holds ``metadata.csv`` (clip_id, take_id, text, style, duration_sec, file) and
    ``clips/<clip_id>.flac`` (24 kHz mono). Files are cached in ``data_home``
    (default ``~/pakdata_data``, or the ``PAKDATA_HOME`` environment variable), so the
    download (one zip of about 112 MB) happens only once.

    Example
    -------
    >>> import soundfile as sf
    >>> folder = fetch_pak_urdu_voice_audio()
    >>> audio, sr = sf.read(folder / "clips" / "1.flac")
    """
    folder = _data_home(data_home) / "pak_urdu_voice_audio"
    done = folder / ".complete"  # holds the sha256 of the zip that was fully extracted
    if done.exists() and done.read_text(encoding="utf-8").strip() == AUDIO_SHA256:
        return folder
    if not download_if_missing:
        raise OSError(f"{folder} not found (or out of date) and download_if_missing=False")
    if not AUDIO_SHA256:
        raise RuntimeError("The pak_urdu_voice audio has not been published yet.")
    folder.parent.mkdir(parents=True, exist_ok=True)
    tmp = folder.parent / "pak_urdu_voice_audio.zip.part"
    try:
        urllib.request.urlretrieve(AUDIO_URL, tmp)
        digest = hashlib.sha256(tmp.read_bytes()).hexdigest()
        if digest != AUDIO_SHA256:
            raise OSError(f"Checksum mismatch for {AUDIO_URL}: got {digest}")
        with zipfile.ZipFile(tmp) as z:
            for name in z.namelist():  # only files under pak_urdu_voice_audio/, no escaping paths
                parts = Path(name).parts
                if name.startswith(("/", "\\")) or ".." in parts or not parts or parts[0] != folder.name:
                    raise OSError(f"Unexpected path in archive: {name}")
            if folder.exists():  # an older or half-extracted copy: start clean
                shutil.rmtree(folder)
            z.extractall(folder.parent)
    finally:
        tmp.unlink(missing_ok=True)
    done.write_text(AUDIO_SHA256, encoding="utf-8")
    return folder
