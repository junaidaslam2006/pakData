from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_topic_3lang",
    title=(
        "Topic classification of sentences in Urdu, Pashto and Sindhi: 1,004 parallel "
        "FLORES-200 sentences in 7 topics (SIB-200)"
    ),
    task="classification",
    default_target="topic",
    source=(
        "SIB-200 (Adelani et al., EACL 2024), Hugging Face Hub Davlan/sib200, subsets "
        "urd_Arab, pbt_Arab, snd_Arab; sentences from FLORES-200 (NLLB Team, Meta AI)"
    ),
    license="CC BY-SA 4.0",
    version="2026.12",
    # sentence_id is an identifier (the FLORES-200 sentence index); split is the official
    # train/dev/test assignment, metadata for splitting rather than a feature. The
    # features are text (the intended input) and language.
    exclude_from_features=("sentence_id", "split"),
    categorical=("language", "split", "topic"),
    citation=(
        "Adelani, D. I., Liu, H., Shen, X., Vassilyev, N., Alabi, J. O., Mao, Y., Gao, H. and "
        "Lee, E.-S. A. (2024). SIB-200: A Simple, Inclusive, and Big Evaluation Dataset for "
        "Topic Classification in 200+ Languages and Dialects. Proceedings of the 18th "
        "Conference of the European Chapter of the Association for Computational Linguistics "
        "(EACL 2024). arXiv:2309.07445. Data: https://huggingface.co/datasets/"
        "Davlan/sib200 (revision 38977a667f6fc264d5c26ec57a01e16db040b358), subsets urd_Arab, "
        "pbt_Arab and snd_Arab. Sentences: NLLB Team et al. (2022), No Language Left Behind: "
        "Scaling Human-Centered Machine Translation, arXiv:2207.04672 (FLORES-200); Goyal, N. "
        "et al. (2022), The Flores-101 Evaluation Benchmark for Low-Resource and Multilingual "
        "Machine Translation, TACL 10. Licence: CC BY-SA 4.0 "
        "(https://creativecommons.org/licenses/by-sa/4.0/). Changes: three language subsets "
        "combined into one long table, columns renamed, language and split columns added, "
        "whitespace stripped (pakdata snapshot 2026.12)."
    ),
)

load_pak_topic_3lang = make_loader(INFO)
