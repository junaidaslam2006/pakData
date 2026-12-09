.. _pak_roman_urdu_hate_speech_dataset:

Roman Urdu hate-speech and offensive language (RUHSOLD)
-------------------------------------------------------

**Content warning:** this dataset contains real tweets with slurs, profanity, sexist
abuse and religious hate speech, some of it aimed at named groups and public figures.
Read samples with care, and think before you show raw rows in a class, a notebook or a
demo.

Many Pakistanis write Urdu in Latin letters on social media ("Roman Urdu"), with no fixed
spelling and with English mixed in. Researchers at LUMS collected tweets in Roman Urdu
and had them labelled as normal or abusive/offensive. The abusive ones were split again
into religious hate, sexism, profane but untargeted, and other abusive/offensive. This
dataset is the authors' published release (RUHSOLD): one row per tweet, the text, both
labels, and the authors' official train/validation/test split.

**Data Set Characteristics:**

:Number of Instances: 10,013 tweets (7,209 train, 801 validation, 2,003 test). The paper reports 10,012; the published files have 10,013 rows, with 9,992 distinct raw texts.
:Number of Attributes: 1 feature (``text``, a string) + target; the frame has 4 columns
:Default target: ``label_coarse`` (``hate_offensive`` or ``normal``; 4,664 vs 5,349)
:Time coverage: tweets collected for the 2020 paper; the files carry no dates. The release on GitHub dates from 2020.
:Geographic coverage: Roman Urdu Twitter, largely Pakistan; no location field. Some tweets are from Indian users and are about Indian politics (see Caveats).
:Source: Rizwan, Shakeel and Karim, "Hate-Speech and Offensive Language Detection in Roman Urdu", EMNLP 2020 (https://aclanthology.org/2020.emnlp-main.197/). Data files ``task_1_{train,validation,test}.tsv``, ``task_2_{train,test}.tsv`` and ``label_definitions.txt`` from https://github.com/haroonshakeel/roman_urdu_hate_speech (branch ``main``), downloaded from https://raw.githubusercontent.com/haroonshakeel/roman_urdu_hate_speech/main/
:License: MIT License, Copyright (c) 2020 M. Haroon Shakeel (https://github.com/haroonshakeel/roman_urdu_hate_speech/blob/main/LICENSE, https://opensource.org/license/mit). MIT allows redistribution and modification. The obligation is that the copyright notice and the permission notice stay with every copy; both are reproduced in full under Citation below. The data comes "as is", without warranty.
:Snapshot: 2026.12 (retrieved 2026-12-08)

**Columns:**

- ``text`` (str): the tweet in Roman Urdu, sometimes mixed with English, Hindi in Latin
  letters and emoji. Lower-cased by the authors. User handles were already removed by the
  authors (you see ``rt : ...``); pakdata replaces any remaining ``@handle`` with
  ``@USER`` (none occur in this snapshot) and URLs with ``URL`` (3 tweets). Leading and
  trailing whitespace is stripped. 5 to 380 characters, median 65.
- ``label_coarse`` (category): ``hate_offensive`` (task-1 label 0, "Abusive/Offensive")
  or ``normal`` (task-1 label 1). No missing values.
- ``label_fine`` (category): ``abusive_offensive`` (2,210), ``normal`` (4,924),
  ``religious_hate`` (719), ``sexism`` (772), ``profane_untargeted`` (590), from the
  task-2 files (labels 0-4). **Missing for 798 rows** (see "How it was built").
- ``split`` (category): ``train``, ``validation`` or ``test``, the authors' official
  task-1 split.

**Default task and leakage guard:** binary text classification of ``label_coarse`` from
``text``. ``X`` holds only the ``text`` column; ``label_coarse``, ``label_fine`` and
``split`` are kept in ``frame`` but never put in ``X``. The two labels are two views of
one annotation (fine ``normal`` always means coarse ``normal``, every other fine label
means ``hate_offensive``), so whichever one is not your target leaks the other. Use
``target="label_fine"`` for the five-class task; drop the 798 rows where it is missing.

Sanity check (run for this snapshot): a character n-gram TF-IDF (``char_wb``, 2-5, other
settings at scikit-learn defaults) +
LogisticRegression (C=10, max_iter=2000) trained on the ``train`` rows and scored on the ``test`` rows
reaches accuracy 0.886 and macro-F1 0.885 for ``label_coarse``. The majority-class
baseline (always ``normal``) gets accuracy 0.534 and macro-F1 0.348. For ``label_fine``
the same model gets accuracy 0.795 and macro-F1 0.688 (on the 6,635 train and 1,840
test rows with a fine label), against 0.536 / 0.140 for the majority class. The minority
classes (religious hate, sexism, profane) are the hard part.

**How it was built:** ``scripts/build_pak_roman_urdu_hate_speech.py`` takes these steps:

1. Download ``LICENSE`` from the authors' GitHub repository and check that it is still
   the MIT licence with M. Haroon Shakeel's copyright line. Download
   ``label_definitions.txt`` and check the five label codes.
2. Download the three task-1 files and the two task-2 files (headerless, one
   ``text<TAB>label`` per line), with retries, a timeout and a one-second pause between
   requests. Check that every line has exactly two fields and a known label.
3. Note that ``task_2_validation.tsv`` in the repository is a byte-for-byte copy of
   ``task_2_train.tsv``, so it adds nothing; task 2 has no real validation file.
4. Take the 10,013 task-1 rows as the dataset, with their coarse label and official
   split.
5. Attach the fine label by exact text match against task 2 (task 2 uses a different
   random train/test split of the same tweets). Check that every attached fine label
   agrees with the coarse label: no conflicts. 796 rows have no match (their text is
   not in either task-2 file, apparently the missing task-2 validation set) and 2 rows
   share a text that has two different fine labels in task 2 (``abusive_offensive``
   and ``profane_untargeted``). These 798 rows keep ``label_fine`` = NaN. No label is
   guessed.
6. Replace URLs with ``URL`` and ``@handles`` with ``@USER``, strip surrounding
   whitespace, and write the rows in file order (train, validation, test).

No rows were added, dropped or deduplicated.

**Caveats and known biases:**

- **Human labels, not ground truth.** Each label is the annotators' judgement. Offence
  depends on context, sarcasm and the reader; expect label noise, especially between
  ``abusive_offensive`` and ``profane_untargeted``.
- **Duplicates kept as published.** 22 rows repeat an earlier text (21 in the raw files,
  one more after whitespace stripping), and 7 texts appear in more than one split (4 in
  train and test, 2 in train and validation, 1 in validation and test). Deduplicate first if you want a strictly clean test set.
- **Fine labels are incomplete.** 798 rows (8%) have no ``label_fine``. The missing
  rows are spread over all three splits (574 train, 61 validation, 163 test). The
  authors' own task-2 benchmark used its own train/test split, which pakdata does not
  reproduce; results on ``label_fine`` here are not directly comparable to the paper.
- **Sampling bias.** Offensive tweets make up 47% of the rows. That reflects how the
  authors selected tweets for annotation, not Twitter as a whole, where offensive tweets
  are far rarer. A model's precision on real traffic will be much lower than on this
  test set.
- **Not only Pakistan.** Many tweets are Hindi in Latin letters about Indian politics
  (Shiv Sena, Congress, BJP); Roman Urdu and Roman Hindi are hard to tell apart. There
  is no language or location column.
- **Identity terms.** Words for religious and political groups (for example mulla, hindu, modi) and
  for women occur much more often in offensive tweets. Classifiers trained here can learn
  to flag neutral mentions of those groups; check false positives on neutral sentences.
- **Text quirks.** HTML entities such as ``&amp;`` are left as published. One tweet
  still carries a date and place appended by the scraper. Emoji are kept and are
  informative features.
- **Ethics.** The tweets were posted by real people. Do not try to re-identify authors,
  and do not use the data to target or harass anyone.

**Suggested tasks:**

1. Beginner text classification: ``TfidfVectorizer`` (word vs character n-grams) +
   LogisticRegression or LinearSVC on ``label_coarse``; train on ``train``, tune on
   ``validation``, report on ``test``, and compare with the majority-class baseline.
2. Imbalanced multiclass: predict ``label_fine`` (rows with a label only) and report
   per-class F1 and a confusion matrix; try ``class_weight="balanced"``.
3. Spelling variation: compare word and character n-grams, and normalise common Roman
   Urdu spelling variants (for example ``hai``/``hy``/``he``), to see which helps more.
4. Fairness audit: write neutral template sentences that mention religious groups or
   women and measure how often a trained model flags them.
5. Error analysis: inspect the test tweets the model gets wrong and judge whether the
   model or the label is at fault.

**Citation / attribution:**

Rizwan, H., Shakeel, M. H. and Karim, A. (2020). Hate-Speech and Offensive Language
Detection in Roman Urdu. In Proceedings of the 2020 Conference on Empirical Methods in
Natural Language Processing (EMNLP), pages 2512-2522. Association for Computational
Linguistics. https://aclanthology.org/2020.emnlp-main.197/,
doi:10.18653/v1/2020.emnlp-main.197. Data: RUHSOLD,
https://github.com/haroonshakeel/roman_urdu_hate_speech. Changes made by pakdata:
task-1 and task-2 label files merged by exact text, URLs replaced by ``URL``,
``@handles`` by ``@USER``, whitespace stripped, labels renamed (snapshot 2026.12).

Licence of the source data, reproduced as the MIT licence requires::

    MIT License

    Copyright (c) 2020 M. Haroon Shakeel

    Permission is hereby granted, free of charge, to any person obtaining a copy
    of this software and associated documentation files (the "Software"), to deal
    in the Software without restriction, including without limitation the rights
    to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
    copies of the Software, and to permit persons to whom the Software is
    furnished to do so, subject to the following conditions:

    The above copyright notice and this permission notice shall be included in all
    copies or substantial portions of the Software.

    THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
    IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
    FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
    AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
    LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
    OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
    SOFTWARE.
