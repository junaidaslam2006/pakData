.. _pak_roman_urdu_sentiment_dataset:

Roman Urdu sentiment: human-labelled comments and reviews from two UCI corpora
--------------------------------------------------------------------------------

Most Pakistanis write Urdu online in the Latin alphabet ("Roman Urdu"): "bohat acha
hai", "bilkul bakwas". There is no standard spelling, so the same word appears in many
forms (nahi, nhi, nahin), and the text mixes in English words, emoji and slang. This
dataset combines the two openly licensed Roman Urdu sentiment corpora in the UCI Machine
Learning Repository. Each row is one short text (a social-media comment, a product or
drama review, a news comment) that a person labelled as positive, negative or neutral.

**Data Set Characteristics:**

:Number of Instances: 30,512 unique texts (19,560 from UCI 458, 10,952 from RUSAD), from 31,229 raw rows
:Number of Attributes: 1 feature (``text``, free text) + target; the frame has 4 columns
:Default target: ``sentiment`` (category: ``negative`` 10,513, ``neutral`` 8,497, ``positive`` 11,502)
:Time coverage: texts collected around 2017-2018 (UCI 458 created 2017, published 2018; RUSAD gathered for a 2018 paper, published on UCI in 2023). No per-row dates.
:Geographic coverage: Pakistan (Urdu written in Latin script by Pakistani internet users); no per-row location
:Source: UCI Machine Learning Repository. (1) "Roman Urdu Data Set", id 458, Zareen Sharf, doi:10.24432/C58325, https://archive.ics.uci.edu/dataset/458/roman+urdu+data+set , file ``Roman Urdu DataSet.csv`` in https://archive.ics.uci.edu/static/public/458/roman+urdu+data+set.zip . (2) "Roman Urdu Sentiment Analysis Dataset (RUSAD)", id 854, Khawar Mehmood, Daryl Essam, Muhammad Kamran Malik, doi:10.24432/C59046, https://archive.ics.uci.edu/dataset/854/roman+urdu+sentiment+analysis+dataset+(rusad) , file ``Dataset 11000 Reviews.tsv`` in https://archive.ics.uci.edu/static/public/854/roman+urdu+sentiment+analysis+dataset+(rusad).zip
:License: Creative Commons Attribution 4.0 International (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/ , as stated on both UCI dataset pages. You must credit both sets of creators (see Citation) and say that pakdata changed the data. There is no share-alike obligation.
:Snapshot: 2026.12 (retrieved 2026-12-08)

**Columns:**

- ``text`` (str): the comment or review, exactly as published apart from stripped
  leading/trailing whitespace and telephone numbers replaced by ``<PHONE>`` (16 rows). 1 to 2,402 characters (median 58); median 10 words in
  UCI 458 and 17 words in RUSAD. Mostly Roman Urdu, with some English, a few
  Urdu-script words (6 rows), and 53 rows with no Latin letters at all (emoji only,
  punctuation, a number).
- ``sentiment`` (category): ``positive``, ``negative`` or ``neutral``, the human label from
  the source. RUSAD only has positive and negative.
- ``source_dataset`` (category): ``uci_458_roman_urdu`` or ``uci_854_rusad``. An identifier, so not a feature.
- ``source_row`` (int): 1-based record (row) number in the original source file, as
  parsed by a CSV reader, for tracing a row back to UCI. For UCI 458 this differs from
  the physical line number, because 225 records contain embedded line breaks (for
  example record 13,278 starts on line 13,592). For RUSAD, record and line numbers are
  the same. An identifier, so not a feature.

There are no missing values.

**Default task and leakage guard:** three-class text classification of ``sentiment``
from ``text``. ``X`` is a one-column DataFrame holding the raw text; put a text
vectoriser (for example ``TfidfVectorizer``) on that column. ``source_dataset`` and
``source_row`` are kept in ``frame`` but left out of ``X``. ``source_dataset`` is also a
label shortcut: every RUSAD row is positive or negative, so knowing the source rules
out ``neutral``.

As a sanity check, 5-fold stratified cross-validation (shuffled, random_state=0) gives:

- majority-class baseline (always ``positive``): accuracy 0.377, macro-F1 0.18
- TF-IDF word 1-2-grams + LogisticRegression: accuracy 0.687, macro-F1 0.68
- TF-IDF character 2-5-grams (``char_wb``) + LogisticRegression: accuracy 0.706, macro-F1 0.70

Character n-grams help because Roman Urdu spelling varies so much. On each source alone, the character model
reaches accuracy 0.66 on UCI 458 (3 classes, majority 0.43) and 0.83 on RUSAD (2
classes, majority 0.52). The ``neutral`` class in UCI 458 is the hardest part.

**How it was built:** ``scripts/build_pak_roman_urdu_sentiment.py`` takes these steps:

1. Fetch both UCI dataset pages and check that each still states the CC BY 4.0 licence.
2. Download both zip files from UCI's own server (not a re-upload) and read the data file in each.
3. Parse UCI 458 as a 3-field CSV (text, label, a stray third field) and RUSAD as
   ``label<TAB>text`` lines. The third field in UCI 458 is empty except on 7 rows, where it holds
   annotator notes ("till here", "-------", "9090"). It is discarded.
4. Map the labels: Positive/pos to ``positive``, Negative/neg to ``negative``, Neutral to
   ``neutral``. One UCI 458 row is labelled "Neative" and is mapped to ``negative``.
5. Strip leading and trailing whitespace from the texts. Drop the 113 UCI 458 rows whose
   text is empty or only spaces (all labelled Neutral, mostly around source records
   7,947-8,330) and the one RUSAD row (record 473) whose label is blank.
6. Replace complete telephone numbers in the texts with ``<PHONE>``: Pakistani mobile
   numbers (``03xx-xxxxxxx``, ``03xx.xxxxxxx``, ``3xxxxxxxxx``, ``+92``/``0092`` forms,
   several numbers glued together) and landlines (``042 - xxxxxxx``, ``(+ 92 - 21 ) ...``).
   This affects 16 rows (12 UCI 458, 4 RUSAD). Several are private people's numbers
   posted with "call me" or "this is my number", one next to a person's name. Other long
   digit runs (rupee amounts, counts, tweet ids, URL parameters) are not phone numbers
   and are kept.
7. Duplicates (exact text match after stripping, case-sensitive):

   - 42 distinct texts appear with different labels (for example "Lol", "wow" or ":)"). All
     119 copies are dropped (88 from UCI 458, 31 from RUSAD), because their label is ambiguous.
   - Of the remaining repeated texts, the first copy is kept (UCI 458 before RUSAD, file
     order within each), and 484 repeated copies are dropped (468 within UCI 458 and 16 RUSAD
     rows, 4 of which were already in UCI 458).

No text is corrected, translated or generated apart from the ``<PHONE>`` placeholder in
step 6. No label is changed except the typo fix in step 4.

**Caveats and known biases:**

- **Labels are one annotator's judgement.** Neither source documents how many people
  labelled each text or how much they agreed. The 42 texts that appear with conflicting
  labels show the labelling is noisy. Expect a ceiling well below 100% accuracy.
- **Two corpora, two label schemes.** UCI 458 has three classes. RUSAD has only two,
  and its texts are longer (median 17 words against 10). A model can partly
  learn "which corpus" instead of "which sentiment". Report scores per source, or
  train on one source and test on the other.
- **Undocumented collection.** The UCI pages say only that the records are
  comments/reviews collected for Roman Urdu sentiment research. From reading them, the UCI 458 texts look like
  social-media comments on politics, cricket, TV dramas and celebrities, plus some
  e-commerce reviews and a few passages from an Urdu literary biography (labelled
  Positive). RUSAD looks like comments on news, politics and dramas. Topics, sites
  and dates are not recorded, so the sample does not represent Pakistani online speech.
- **Encoding damage kept as published.** 45 UCI 458 texts contain U+FFFD replacement
  characters (for example ``�EEE€�EEE`` where curly quotes were lost
  before the file reached UCI). They are left unchanged.
- **Personal content.** The texts are public comments and may name politicians, celebrities
  and occasionally private people. Some are abusive or contain slurs. Complete phone
  numbers in 16 rows were replaced by ``<PHONE>`` (step 6); the rest is kept as
  published for research on real data. Shorter digit runs and names remain. Do not use
  the texts to identify or profile individuals.
- **Exact-match deduplication only.** Near-duplicates (differing in case, punctuation or
  one character) remain, so random CV splits slightly overstate generalisation.
- **Short and very short texts.** About a quarter of texts have 7 words or fewer, and some
  are a single emoji. These carry little signal.

**Suggested tasks:**

1. Beginner NLP: TF-IDF + LogisticRegression on ``text``. Compare word and character
   n-grams against the majority baseline, and look at the most positive and negative
   n-gram weights.
2. Cross-corpus generalisation: train a positive-vs-negative model on UCI 458 (drop
   ``neutral``) and test it on RUSAD, then the other way round. Discuss the drop.
3. Spelling normalisation: cluster spelling variants (nahi/nhi/nahin, acha/achha) with
   character n-gram similarity, and measure whether normalising them improves accuracy.
4. Error analysis: inspect the ``neutral`` rows the model gets wrong and judge whether the
   label or the model is at fault.
5. Fine-tune a multilingual transformer (for example XLM-R) and compare it with the
   TF-IDF baseline, using the same folds.

**Citation / attribution:**

Sharf, Z. (2018). Roman Urdu Data Set [Dataset]. UCI Machine Learning Repository.
https://doi.org/10.24432/C58325.

Mehmood, K., Essam, D. and Malik, M. K. (2023). Roman Urdu Sentiment Analysis Dataset
(RUSAD) [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C59046.
Introduced in: Mehmood, K., Essam, D. and Shafi, K. (2018). Sentiment Analysis System
for Roman Urdu. Advances in Intelligent Systems and Computing.

Both datasets are licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).
Changes made by pakdata: the two files were combined, the labels were normalised to
positive/negative/neutral (typo "Neative" fixed), whitespace was stripped, telephone
numbers were replaced by "<PHONE>", and empty, unlabelled and duplicate texts were
removed (snapshot 2026.12).
