.. _pak_urdu_voice_dataset:

Urdu sentences read aloud: audio features and sentence style
-------------------------------------------------------------

One speaker read 1,113 short Urdu sentences aloud, one sentence per clip. Each row of
this table is one clip, described by simple acoustic measurements (length, loudness,
pitch, pauses, spectral shape and 13 MFCCs) next to the sentence and its style label
(neutral, conversational, formal, question, exclamation, narrative, expressive). It is
a small, Boston-housing-sized table for learning machine learning on audio features:
"can you tell a question from a statement by how it sounds?". It is not a corpus for
training speech recognition or voice synthesis.

**Data Set Characteristics:**

:Number of Instances: 1,113 clips (1.23 hours of audio) from 71 recording takes
:Number of Attributes: 42 numeric features + target; the frame has 46 columns
:Default target: ``style`` (7 classes; see below)
:Time coverage: recorded in 2026
:Geographic coverage: one speaker from Peshawar, Khyber Pakhtunkhwa, reading standard Urdu
:Source: Junaid Ahmad (pakdata author), own recordings made for an Urdu speech-tokenizer project; sentences prepared by the author with AI assistance. Audio: 24 kHz mono, cut from longer takes at the pauses between sentences, peak-normalised.
:License: Creative Commons Attribution 4.0 (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/, granted by the author and speaker. Credit "Junaid Ahmad" when you redistribute or adapt it (see Citation). No share-alike obligation.
:Snapshot: 2026.12

**Columns:**

Identifiers and text (kept in ``frame``, not features):

- ``clip_id`` (int): sentence number in the recording script (1-1160, with gaps where clips were removed)
- ``take_id`` (str): the raw recording the clip was cut from, named by its sentence range (e.g. "102-113"). Clips of one take share the same microphone position, room noise and the speaker's mood, so use it as the group when splitting (see below).
- ``text`` (str): the Urdu sentence that was read. Excluded from the features because its final punctuation (؟ for questions, ! for exclamations) gives the style away.

Text length (features):

- ``n_words`` (words, 4-28) and ``n_chars`` (letters, 12-111; spaces and punctuation not counted)

Audio features (computed with librosa on frames of 10 ms; "voiced" frames are those with a detected pitch, "loud" frames are within 35 dB of the clip's loudest frame):

- ``duration_sec`` (s): clip length, including about 0.12 s of padding at each end
- ``loudness_mean_db``, ``loudness_std_db`` (dB): mean and spread of frame loudness over loud frames
- ``pause_fraction`` (0-1): share of frames that are near-silence
- ``voiced_fraction`` (0-1): share of frames with a detected pitch
- ``pitch_median_hz`` (Hz): median pitch of voiced frames (pYIN, 60-400 Hz search range)
- ``pitch_range_semitones``, ``pitch_std_semitones`` (semitones): spread of pitch (5th-95th percentile range, and standard deviation)
- ``pitch_end_change_semitones`` (semitones): median pitch of the last fifth of the voiced frames minus the median pitch of the whole clip. Statements fall at the end (median -1.7 for neutral); questions stay level (median -0.2).
- ``zero_crossing_rate`` (0-1), ``spectral_centroid_hz``, ``spectral_bandwidth_hz``, ``spectral_rolloff_hz`` (Hz), ``spectral_flatness`` (0-1): spectral shape over loud frames
- ``mfcc_1_mean`` ... ``mfcc_13_mean`` and ``mfcc_1_std`` ... ``mfcc_13_std``: mean and standard deviation of the first 13 mel-frequency cepstral coefficients over loud frames

Target:

- ``style`` (category): the style each sentence was written and read in: neutral 468,
  conversational 264, formal 126, questioning 113, exclamatory 106, narrative 20,
  expressive 16. Classes are unbalanced; report balanced accuracy, not only accuracy.

**Default task and leakage guard:** classify ``style`` from the 42 numeric features.
``clip_id``, ``take_id`` and ``text`` are never features. Sentences of the same style
were often recorded in a row, so a random split puts clips from the same take in both
train and test and rewards a model for recognising the take rather than the style. Split
by take instead: ``GroupKFold(n_splits=5).split(X, y, groups=frame["take_id"])``.

Sanity check, run on this snapshot (5-fold ``GroupKFold`` by ``take_id``; scores pooled over the out-of-fold predictions):

- Majority class (always "neutral"): accuracy 0.42, balanced accuracy 0.14.
- Logistic regression on standardised features: accuracy 0.58, balanced accuracy 0.49.
- Random forest (300 trees): accuracy 0.54, balanced accuracy 0.33.
- With a random 5-fold split instead, logistic regression scores accuracy 0.75 (balanced 0.68): that gap is the
  take effect described above.
- Question vs everything else (binary, logistic regression): ROC AUC 0.90.
- ``target="duration_sec"`` from ``n_chars`` and ``n_words`` alone (linear regression):
  R2 0.81, mean absolute error 0.56 s (predicting the mean: 1.38 s). Drop the other
  audio features yourself for this task: they are measured on the same clip.

**The audio itself:** the clips are not inside the package. ``fetch_pak_urdu_voice_audio()``
downloads them once (FLAC, 24 kHz mono) with a ``metadata.csv`` that has the same
``clip_id``, ``take_id``, ``text``, ``style`` and ``duration_sec``, so you can compute your own features or spectrograms.

**How it was built:** ``scripts/build_pak_urdu_voice.py`` takes these steps:

1. Read the recording script (sentence id, text, style) and the 1,159 WAV clips cut from
   72 takes (take 30-37 was later recorded again as part of 30-54, which replaced its clips).
   Sentence 400 was never recorded.
2. Remove clips whose audio does not match their sentence. Every clip was transcribed
   with an automatic speech recogniser (Whisper "small", Urdu) and the transcript was
   compared with the clip's own sentence and with the two sentences before and after it.
   46 clips were removed (the list and reasons are in ``DROP`` in the build script):
   sentence 26 (two overlapping takes); sentences 30-39 (one take cut in the wrong places:
   noise and fragments); sentences 401-404, 465-468 and 725-745 (clips cut one sentence
   off, so each holds all or part of a neighbouring sentence); and sentences 172, 173,
   455, 469, 724 and 746 (wrong audio, a fragment, or running on into the next sentence). Clips with a low
   match only because English words in the sentence were transcribed in Urdu script were
   kept after reading their transcripts. The check catches wrong and shifted clips, not
   every misread word.
   One typing error in the script is corrected: sentence 524 had two Devanagari letters
   inside the Urdu word لبھاتی.
3. Compute the text and audio features above for each remaining clip, round them to 4
   decimals and write the gzipped CSV.

No value is imputed; there are no missing values.

**Caveats and known biases:**

- **One speaker.** Everything here is one adult voice. A model trained on it learns
  this speaker, not Urdu speech in general.
- **Read speech.** The sentences were read from a script, so "conversational" or
  "exclamatory" sentences are read in that style, not spontaneous speech.
- **Style labels describe the sentence as written.** A "formal" sentence read flatly is
  still labelled formal. Narrative (20) and expressive (16) are too small to learn well.
- **Takes differ.** Loudness, background noise and pitch drift from take to take; see the
  leakage guard.
- **Clip edges.** Clips were cut automatically at pauses, with a little padding. A few may
  include a breath or the start of the next word.
- **Pitch tracking errors.** pYIN sometimes locks onto half the true pitch. Clip 801 reads
  62 Hz although the speaker's clips sit around 125-155 Hz; treat such values as
  measurement errors, not a different voice.

**Suggested tasks:**

1. Beginner: plot ``pitch_end_change_semitones`` by style and build a one-feature rule
   that separates questions from statements; compare it with logistic regression.
2. Classification with grouped cross-validation: predict ``style`` with ``GroupKFold`` by
   ``take_id``, and compare with a random split to see the take effect.
3. Regression: predict ``duration_sec`` from ``n_chars`` and ``n_words`` (speaking rate).
4. Feature importance: which MFCCs and pitch features matter most for each style?
5. Next step: download the audio with ``fetch_pak_urdu_voice_audio()``, compute
   mel-spectrograms and train a small CNN on question vs statement.

**Citation / attribution:**

Ahmad, Junaid (2026). Urdu sentences read aloud by the author (sentences prepared by the
author with AI assistance), recorded 2026, 24 kHz mono. Licence: CC BY 4.0
(https://creativecommons.org/licenses/by/4.0/). Changes made by pakdata: clips whose
audio did not match their sentence removed; one typing error in the text corrected;
acoustic features computed with librosa
(pakdata snapshot 2026.12).
