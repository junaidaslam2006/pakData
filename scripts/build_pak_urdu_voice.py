"""Build pak_urdu_voice: one row per recorded Urdu sentence, with audio features.

Source: the author's own recordings (single speaker), made for an Urdu speech-tokenizer
project. The sentences were prepared by the author with AI assistance. The clips were cut from longer takes
by ``split_takes_v2.py`` (silence detection), then peak-normalised and resampled to
24 kHz mono 16-bit WAV.

This dataset is NOT a speech-recognition or text-to-speech corpus. It is a small,
Boston-housing-sized table for classroom ML: predict the sentence style (neutral,
question, exclamation, ...) or the clip duration from simple acoustic features.

Usage:
    python scripts/build_pak_urdu_voice.py --src "E:/Cleaning Voice" \
        [--audio-out F:/tmp/pak_urdu_voice_audio]

Clips whose audio does not match their sentence (cut in the wrong place when the take
was split) are listed in DROP below. They were found by transcribing every clip with
Whisper (faster-whisper "small", Urdu) and comparing each transcript with its sentence
and with the neighbouring sentences; see the data card.

--audio-out also write the kept clips as FLAC plus the zip that fetch_pak_urdu_voice_audio
            downloads.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import zipfile
from pathlib import Path

import librosa
import numpy as np
import pandas as pd
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "pakdata" / "data" / "pak_urdu_voice.csv.gz"

SR = 24000
N_MFCC = 13
STYLES = ["neutral", "conversational", "formal", "questioning", "exclamatory",
          "narrative", "expressive"]

# Clips removed after checking audio against text (see --asr and the data card).
# Filled in from the alignment check; each entry: id -> reason.
DROP: dict[int, str] = {
    26: "take 26-29 overlaps take 21-26; the kept audio does not match sentence 26",
    **{i: "take 30-54 was split in the wrong places: audio is noise or a fragment, not sentence %d" % i
       for i in range(30, 40)},
    **{i: "clip holds sentence %d (cut one sentence late)" % (i - 1) for i in range(401, 404)},
    404: "clip holds sentences 403 and 404 together",
    **{i: "clip holds sentence %d (cut one sentence early)" % (i + 1) for i in range(465, 468)},
    468: "clip holds the first half of sentence 469",
    **{i: "clip holds sentence %d (cut one sentence early)" % (i + 1) for i in range(725, 745)},
    745: "clip holds the first half of sentence 746",
    172: "clip runs on into the next sentence",
    173: "only the last words of the sentence",
    455: "audio does not match the sentence",
    469: "only the last words of the sentence",
    724: "clip runs on into the next sentence",
    746: "only the last words of the sentence",
}

# Typing errors in the recording script, corrected here (the audio is fine).
TEXT_FIX: dict[int, tuple[str, str]] = {
    524: ("لुभاتی", "لبھاتی"),  # two Devanagari letters typed inside an Urdu word
}

PUNCT = re.compile(r"[\s۔،؟!?.,:;\"'()\-]")


def take_of(takes_dir: Path) -> dict[int, str]:
    """clip id -> name of the raw take it was cut from (e.g. "102-113").

    split_takes_v2.py processed the takes in sorted filename order and later takes overwrote
    earlier clips with the same id, so an id found in two takes comes from the later one.
    """
    out = {}
    for f in sorted(p.name for p in takes_dir.iterdir() if p.suffix.lower() in {".m4a", ".wav", ".mp3", ".flac"}):
        nums = [int(x) for x in re.findall(r"\d+", Path(f).stem)]
        lo, hi = nums[0], nums[-1]
        for i in range(lo, hi + 1):
            out[i] = Path(f).stem
    return out


def text_features(text: str) -> dict:
    return {
        "n_words": len(text.split()),
        "n_chars": len(PUNCT.sub("", text)),
    }


def audio_features(path: Path) -> dict:
    y, sr = sf.read(path, dtype="float32")
    assert sr == SR and y.ndim == 1, path
    dur = len(y) / sr
    hop, n_fft = 240, 1024  # 10 ms hop at 24 kHz
    rms = librosa.feature.rms(y=y, frame_length=n_fft, hop_length=hop)[0]
    rms_db = 20 * np.log10(np.maximum(rms, 1e-5))
    loud = rms_db > rms_db.max() - 35  # frames that are not near-silence
    f0, voiced, _ = librosa.pyin(y, fmin=60, fmax=400, sr=sr, frame_length=2048, hop_length=hop)
    f0v = f0[voiced & ~np.isnan(f0)]
    semis = 12 * np.log2(f0v / 100.0) if len(f0v) else np.array([np.nan])
    tail = semis[-max(1, len(semis) // 5):]  # last fifth of the voiced frames
    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=N_MFCC, n_fft=n_fft, hop_length=hop)
    S = np.abs(librosa.stft(y, n_fft=n_fft, hop_length=hop))
    feats = {
        "duration_sec": dur,
        "loudness_mean_db": float(rms_db[loud].mean()),
        "loudness_std_db": float(rms_db[loud].std()),
        "pause_fraction": float(1 - loud.mean()),
        "voiced_fraction": float(voiced.mean()),
        "pitch_median_hz": float(np.median(f0v)) if len(f0v) else np.nan,
        "pitch_range_semitones": float(np.percentile(semis, 95) - np.percentile(semis, 5)),
        "pitch_std_semitones": float(semis.std()),
        "pitch_end_change_semitones": float(np.median(tail) - np.median(semis)),
        "zero_crossing_rate": float(librosa.feature.zero_crossing_rate(y, frame_length=n_fft, hop_length=hop)[0][loud].mean()),
        "spectral_centroid_hz": float(librosa.feature.spectral_centroid(S=S, sr=sr)[0][loud].mean()),
        "spectral_bandwidth_hz": float(librosa.feature.spectral_bandwidth(S=S, sr=sr)[0][loud].mean()),
        "spectral_rolloff_hz": float(librosa.feature.spectral_rolloff(S=S, sr=sr)[0][loud].mean()),
        "spectral_flatness": float(librosa.feature.spectral_flatness(S=S)[0][loud].mean()),
    }
    for k in range(N_MFCC):
        feats[f"mfcc_{k + 1}_mean"] = float(mfcc[k][loud].mean())
    for k in range(N_MFCC):
        feats[f"mfcc_{k + 1}_std"] = float(mfcc[k][loud].std())
    return feats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--audio-out")
    args = ap.parse_args()
    src = Path(args.src)
    wav_dir = src / "dataset" / "voicewavs"

    manifest = pd.read_csv(src / "urdu_tts_corpus_manifest.csv", encoding="utf-8-sig")
    manifest = manifest.set_index("id")
    ids = sorted(int(p.stem) for p in wav_dir.glob("*.wav"))
    takes = take_of(src / "voice")

    rows = []
    for i in ids:
        if i in DROP:
            continue
        text = str(manifest.loc[i, "text"]).strip()
        if i in TEXT_FIX:
            wrong, right = TEXT_FIX[i]
            assert wrong in text, i
            text = text.replace(wrong, right)
        row = {"clip_id": i, "take_id": takes[i], "text": text, "style": manifest.loc[i, "style"]}
        row.update(text_features(text))
        row.update(audio_features(wav_dir / f"{i}.wav"))
        rows.append(row)
    df = pd.DataFrame(rows)
    assert set(df["style"]) <= set(STYLES)
    # put the default target last, like the other pakdata tables
    df = df[[c for c in df.columns if c != "style"] + ["style"]]
    float_cols = df.select_dtypes("float").columns
    df[float_cols] = df[float_cols].round(4)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})
    print(f"wrote {OUT} {df.shape}; dropped {len(DROP)} clips")
    print(df["style"].value_counts().to_string())

    if args.audio_out:
        out = Path(args.audio_out)
        (out / "clips").mkdir(parents=True, exist_ok=True)
        for i in df["clip_id"]:
            y, sr = sf.read(wav_dir / f"{i}.wav", dtype="int16")
            sf.write(out / "clips" / f"{i}.flac", y, sr, format="FLAC", subtype="PCM_16")
        meta = df[["clip_id", "take_id", "text", "style", "duration_sec"]].assign(
            file=lambda d: "clips/" + d["clip_id"].astype(str) + ".flac")
        meta.to_csv(out / "metadata.csv", index=False, encoding="utf-8")
        zpath = out / "pak_urdu_voice_audio.zip"
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_STORED) as z:  # FLAC is already compressed
            z.write(out / "metadata.csv", "pak_urdu_voice_audio/metadata.csv")
            for i in df["clip_id"]:
                z.write(out / "clips" / f"{i}.flac", f"pak_urdu_voice_audio/clips/{i}.flac")
        sha = hashlib.sha256(zpath.read_bytes()).hexdigest()
        print(f"audio zip {zpath} {zpath.stat().st_size/1e6:.1f} MB sha256={sha}")


if __name__ == "__main__":
    main()
