from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_roman_urdu_sentiment",
    title=(
        "Roman Urdu sentiment: about 30,000 human-labelled comments and reviews "
        "(positive/negative/neutral) from two UCI corpora, one row per unique text"
    ),
    task="classification",
    default_target="sentiment",
    source=(
        "UCI Machine Learning Repository: Roman Urdu Data Set (id 458, Zareen Sharf) and "
        "Roman Urdu Sentiment Analysis Dataset, RUSAD (id 854, Khawar Mehmood, Daryl Essam, "
        "Muhammad Kamran Malik)"
    ),
    license="CC BY 4.0",
    version="2026.12",
    # source_dataset and source_row identify where a row came from (source_row is the 1-based
    # CSV record number; for UCI 458 it differs from the physical line number because some
    # texts contain line breaks). source_dataset is also a
    # label shortcut: only UCI 458 has the "neutral" class, so it would leak the target.
    exclude_from_features=("source_dataset", "source_row"),
    categorical=("sentiment", "source_dataset"),
    citation=(
        "Sharf, Z. (2018). Roman Urdu Data Set [Dataset]. UCI Machine Learning Repository. "
        "https://doi.org/10.24432/C58325. "
        "Mehmood, K., Essam, D. and Malik, M. K. (2023). Roman Urdu Sentiment Analysis Dataset "
        "(RUSAD) [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C59046 "
        "(introduced in Mehmood, K., Essam, D. and Shafi, K. (2018), 'Sentiment Analysis System "
        "for Roman Urdu', Advances in Intelligent Systems and Computing). "
        "Both licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). "
        "Changes: the two files combined, labels normalised to positive/negative/neutral "
        "(typo 'Neative' fixed), whitespace stripped, telephone numbers replaced by '<PHONE>', "
        "empty, unlabelled and duplicate texts removed (pakdata snapshot 2026.12)."
    ),
)

load_pak_roman_urdu_sentiment = make_loader(INFO)
