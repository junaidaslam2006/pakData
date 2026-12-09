from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_pashto_roman",
    title=(
        "Roman Pashto spellings paired with Pashto script "
        "(2,685 pairs, 2,174 words; not yet proofread)"
    ),
    task="text (transliteration, Pashto script -> Roman)",
    default_target="roman",
    source=(
        "Junaid Ahmad, transliteration map (translit.json) from the author's own "
        "Roman-Pashto typing app; prepared by the author with AI assistance"
    ),
    license="CC BY 4.0",
    version="2026.12",
    # Nothing is excluded: pashto is the input text, roman_rule is a fixed-rule spelling of
    # pashto (not of the target), and the other columns are computed from pashto alone.
    # n_spellings_for_word counts rows per Pashto word; it never looks at a roman value.
    exclude_from_features=(),
    categorical=("script_letters",),
    citation=(
        "Ahmad, Junaid (2026). Roman Pashto transliteration pairs (translit.json \"map\", "
        "file of 2026-11-13) from the author's Roman-Pashto typing app (entries prepared by the "
        "author with AI assistance). Licence: CC BY 4.0 "
        "(https://creativecommons.org/licenses/by/4.0/). Changes made by pakdata: "
        "punctuation trimmed, non-words and personal names removed, roman_rule, n_chars, "
        "is_multiword, n_spellings_for_word and script_letters added by fixed rules "
        "(pakdata snapshot 2026.12)."
    ),
)

load_pak_pashto_roman = make_loader(INFO)
