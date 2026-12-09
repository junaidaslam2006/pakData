.. _pak_topic_3lang_dataset:

Topic classification in Urdu, Pashto and Sindhi (SIB-200)
----------------------------------------------------------

SIB-200 is a topic classification benchmark for more than 200 languages. Its authors took
1,004 English sentences from the FLORES-200 machine translation benchmark (sentences
from Wikinews, Wikijunior and Wikivoyage articles), labelled each one with one of seven
topics, and carried the label over to the professional human translations of the same
sentence in every FLORES-200 language. This dataset keeps three major languages of
Pakistan: Urdu, Pashto and Sindhi. Each sentence appears once per language, so the
table has 3 x 1,004 rows and can be used for monolingual, multilingual or cross-lingual
text classification.

**Data Set Characteristics:**

:Number of Instances: 3,012 sentences (1,004 parallel sentences x 3 languages): 2,103 train, 297 dev, 612 test
:Number of Attributes: 2 features (``language`` categorical, ``text`` free text) + target; the frame has 5 columns
:Default target: ``topic`` (7 classes: science/technology, travel, politics, sports, health, entertainment, geography)
:Time coverage: not time-stamped. The English source sentences come from Wikinews, Wikijunior and Wikivoyage articles collected for FLORES-101 (published 2021); FLORES-200 translations were published in 2022; SIB-200 labels in 2023.
:Geographic coverage: language-based, not place-based. The languages are spoken mainly in Pakistan (and, for Pashto, Afghanistan; for Sindhi, also India). Sentence content is about the whole world, not about Pakistan.
:Source: SIB-200, released by its first author on the Hugging Face Hub, https://huggingface.co/datasets/Davlan/sib200, revision ``38977a667f6fc264d5c26ec57a01e16db040b358`` (last commit 2024-02-19), files ``data/urd_Arab/``, ``data/pbt_Arab/`` and ``data/snd_Arab/`` ``{train,dev,test}.tsv`` and ``labels.txt``. Project page: https://github.com/dadelani/sib-200. Paper: https://arxiv.org/abs/2309.07445
:License: Creative Commons Attribution-ShareAlike 4.0 (CC BY-SA 4.0), https://creativecommons.org/licenses/by-sa/4.0/ (``license: cc-by-sa-4.0`` in the dataset card metadata; the FLORES-200 sentences are CC BY-SA 4.0 too). Credit SIB-200 and FLORES-200 (see Citation). Share-alike: if you redistribute this table or a modified version of it, you must use the same licence. The card's free-text section says "CC 4.0 Commercial"; pakdata follows the machine-readable CC BY-SA 4.0 tag, which is also the FLORES-200 licence.
:Snapshot: 2026.12 (retrieved 2026-12-08)

**Columns:**

- ``sentence_id`` (int): the sentence index in FLORES-200 (SIB-200's ``index_id``), 0-2004. The same id marks the three translations of one sentence (an identifier, so not a feature).
- ``language`` (category): ``urdu`` (``urd_Arab``), ``pashto`` (``pbt_Arab``, Southern Pashto) or ``sindhi`` (``snd_Arab``, Arabic script)
- ``split`` (category): ``train``, ``dev`` or ``test``, the official SIB-200 split. A sentence id has the same split in every language (metadata, so not a feature).
- ``topic`` (category): the target, one of the seven SIB-200 topics. Labels were assigned to the English sentence and copied to its translations, so all three languages share the label of a sentence id.
- ``text`` (str): the sentence in the given language and Perso-Arabic script, as published, with surrounding whitespace stripped. Lengths are 30-348 characters (mean about 117 for Sindhi, 124 for Pashto, 129 for Urdu).

**Default task and leakage guard:** classify ``topic`` from ``text`` (and ``language``).
``sentence_id`` and ``split`` are kept in ``frame`` but left out of ``X``.

The main leakage risk is not a column but the parallel rows: the three translations of
one sentence share a label, and names, numbers and Latin-script words often survive
translation. A random row-level split puts a sentence in training in one language and
in test in another. Use the official ``split`` column, or ``GroupKFold`` with
``groups=frame["sentence_id"]``.

Sanity check (actually run for this snapshot): character 1-4-gram TF-IDF
(``analyzer="char_wb"``, ``min_df=2``, sublinear tf) + LogisticRegression (``C=10``),
trained on the official train split of all three languages and scored on the test
split:

- accuracy 0.660, macro-F1 0.634 (Urdu 0.662 / 0.615, Pashto 0.637 / 0.610, Sindhi 0.681 / 0.670 accuracy / macro-F1)
- naive baseline (always predict the majority class, ``science/technology``): accuracy 0.250, macro-F1 0.057
- 5-fold ``GroupKFold`` by ``sentence_id`` over all rows: accuracy 0.688; plain shuffled ``KFold``: 0.764. The gap shows how much the parallel rows leak.

Multilingual transformer models do better; the SIB-200 paper reports per-language
results for its baselines.

**How it was built:** ``scripts/build_pak_topic_3lang.py`` takes these steps:

1. Read the dataset record from the Hugging Face Hub API at a pinned revision and check that its licence tag is still ``cc-by-sa-4.0`` and that it is neither gated nor private.
2. Download ``labels.txt`` and the ``train``, ``dev`` and ``test`` TSV files for ``urd_Arab``, ``pbt_Arab`` and ``snd_Arab`` (nine data files), pausing between requests.
3. Parse each TSV with quoting turned off, check the header (``index_id``, ``category``, ``text``) and that every row has three fields.
4. Rename ``index_id`` to ``sentence_id`` and ``category`` to ``topic``; add ``language`` and ``split``; strip surrounding whitespace from ``text``.
5. Check that the labels are the seven SIB-200 topics, that no (language, sentence id) pair is repeated, that each language has the same number of rows, and that a sentence id has the same topic and split in all three languages.
6. Sort by split, sentence id and language and write the gzipped CSV.

No text or label is changed, translated, generated or added. There are no missing
values. The topic counts per language (science/technology 252, travel 198, politics
146, sports 122, health 110, entertainment 93, geography 83) match SIB-200's English
counts, and the split sizes (701 / 99 / 204 per language) match the dataset card.

**Caveats and known biases:**

- **Translated text, not native writing.** Every sentence is a translation of an English
  Wikimedia sentence. The vocabulary, topics and style ("translationese") differ from
  text written in Urdu, Pashto or Sindhi, such as Pakistani news or social media. A
  model that does well here may not transfer to native text.
- **Labels come from English.** The topics were annotated on the English sentence and
  projected to the translations; nobody labelled the Urdu, Pashto or Sindhi text
  directly. Some sentences could fit more than one topic.
- **Mixed script in Pashto.** About 22% of the Pashto sentences contain a Latin-script
  word of three or more letters (for example English place names left in brackets),
  against 7% for Sindhi and 4% for Urdu. Character models can pick up these English
  words as clues.
- **One duplicate text.** Two different Urdu sentences (ids 845 and 1859) have the
  identical translation but different topics (entertainment and geography). Kept as
  published.
- **Small and imbalanced.** 1,004 sentences per language, and the largest class
  (science/technology, 25%) is three times the smallest (geography, 8%). Report
  macro-F1 as well as accuracy.
- **Dialect and script coverage.** Pashto is FLORES-200's Southern Pashto (``pbt``) and
  Sindhi is the Arabic-script variant only. Other Pakistani languages (Punjabi in
  Shahmukhi, Saraiki, Balochi, Brahui) are not in this dataset.
- **Benchmark contamination (courtesy note).** FLORES-200 is a widely used evaluation
  set for machine translation, and it is only useful while models have not been
  trained on it. Training a small topic classifier
  here, as SIB-200 intends, is fine; please do not add this text to pre-training or MT
  training corpora, and keep in mind that large pre-trained models may already have
  seen these sentences, which can inflate their scores.

**Suggested tasks:**

1. Beginner text classification: TF-IDF + LogisticRegression or a linear SVM on the
   official split; compare word and character n-grams and report macro-F1 against the
   majority-class baseline.
2. Per-language comparison: train and test on each language separately and on all three
   together. Does pooling the languages help the weaker one?
3. Cross-lingual transfer: train on Urdu only and test on Sindhi or Pashto (all three use
   Perso-Arabic script), then compare with a multilingual sentence-embedding model.
4. Language identification: use ``target="language"`` to predict the language from
   ``text`` (drop ``topic`` from the features yourself) and inspect which characters
   (for example letters used only in Sindhi, such as ڻ and ڪ) give it away.
5. Parallel-data exercises: pair the rows by ``sentence_id`` to compare sentence
   lengths across languages or to build a small evaluation set for translation.

**Citation / attribution:**

Adelani, D. I., Liu, H., Shen, X., Vassilyev, N., Alabi, J. O., Mao, Y., Gao, H. and
Lee, E.-S. A. (2024). SIB-200: A Simple, Inclusive, and Big Evaluation Dataset for Topic
Classification in 200+ Languages and Dialects. Proceedings of the 18th Conference of the
European Chapter of the Association for Computational Linguistics (EACL 2024).
arXiv:2309.07445. Data: https://huggingface.co/datasets/Davlan/sib200 (subsets
urd_Arab, pbt_Arab, snd_Arab).

Sentences: NLLB Team et al. (2022). No Language Left Behind: Scaling Human-Centered
Machine Translation. arXiv:2207.04672 (FLORES-200). Goyal, N. et al. (2022). The
Flores-101 Evaluation Benchmark for Low-Resource and Multilingual Machine Translation.
Transactions of the ACL 10.

Licence: CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). Changes made
by pakdata: three language subsets combined into one long table, columns renamed,
``language`` and ``split`` columns added, whitespace stripped (snapshot 2026.12).
