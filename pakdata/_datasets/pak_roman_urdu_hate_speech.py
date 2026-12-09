from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_roman_urdu_hate_speech",
    title=(
        "Roman Urdu hate-speech and offensive language (RUHSOLD): 10,013 labelled tweets "
        "with coarse and fine labels (content warning: offensive text)"
    ),
    task="classification",
    default_target="label_coarse",
    source=(
        "RUHSOLD, Rizwan, Shakeel and Karim (EMNLP 2020), "
        "https://github.com/haroonshakeel/roman_urdu_hate_speech"
    ),
    license="MIT",
    version="2026.12",
    # text is the only feature. label_coarse and label_fine are two views of the same
    # annotation (fine label 'normal' <=> coarse 'normal'), so whichever is not the target
    # leaks the other; split is the official train/validation/test assignment, not a feature.
    exclude_from_features=("label_coarse", "label_fine", "split"),
    categorical=("label_coarse", "label_fine", "split"),
    citation=(
        "Rizwan, H., Shakeel, M. H. and Karim, A. (2020). Hate-Speech and Offensive Language "
        "Detection in Roman Urdu. In Proceedings of the 2020 Conference on Empirical Methods "
        "in Natural Language Processing (EMNLP), pages 2512-2522. "
        "doi:10.18653/v1/2020.emnlp-main.197. Data: RUHSOLD, "
        "https://github.com/haroonshakeel/roman_urdu_hate_speech. "
        "Licence: MIT License, Copyright (c) 2020 M. Haroon Shakeel. Permission is hereby "
        "granted, free of charge, to any person obtaining a copy of this software and "
        "associated documentation files (the \"Software\"), to deal in the Software without "
        "restriction, including without limitation the rights to use, copy, modify, merge, "
        "publish, distribute, sublicense, and/or sell copies of the Software, and to permit "
        "persons to whom the Software is furnished to do so, subject to the following "
        "conditions: The above copyright notice and this permission notice shall be included "
        "in all copies or substantial portions of the Software. THE SOFTWARE IS PROVIDED "
        "\"AS IS\", WITHOUT WARRANTY OF ANY KIND. "
        "Changes: task-1 and task-2 label files merged by exact text, URLs replaced by URL, "
        "@handles by @USER, whitespace stripped (pakdata snapshot 2026.12)."
    ),
)

load_pak_roman_urdu_hate_speech = make_loader(INFO)
