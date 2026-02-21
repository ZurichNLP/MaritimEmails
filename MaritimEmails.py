"""MaritimEmails: A Synthetic Dataset for Maritime Chartering Correspondence.

Loading utility that returns HuggingFace Dataset objects with explicit
feature typing (all label and email fields as strings).

Requirements:
    pip install datasets

Usage:
    from MaritimEmails import load

    # Load a single split
    train = load("train")

    # Load all splits as a DatasetDict
    ds = load()
    print(ds["train"][0])

    # Access fields
    example = ds["train"][0]
    print(example["labels"]["commodity"])
    print(example["email_chain"][0]["body"])
"""

import gzip
import json
from pathlib import Path

import datasets

_DIR = Path(__file__).resolve().parent

_CITATION = """\
@inproceedings{bruendler2026maritimemails,
    title     = {MaritimEmails: A Synthetic Dataset for Maritime Chartering Correspondence},
    author    = {Brundler, Kevin and Clematide, Simon},
    booktitle = {Proceedings of LREC 2026},
    year      = {2026}
}
"""

_DESCRIPTION = """\
MaritimEmails is a synthetic dataset of 19,817 email threads (103,705 messages) \
simulating maritime chartering negotiations between brokers and charterers. Each \
thread is annotated with structured entity labels covering vessels, ports, commodities, \
freight rates, laycan dates, and demurrage terms. The corpus was generated using five \
large language models under four prompting strategies.
"""

_SPLIT_FILES = {
    "train": "train.jsonl.gz",
    "validation": "dev.jsonl.gz",
    "test": "test.jsonl.gz",
}

_LABEL_KEYS = [
    "broker", "commodity", "load_port", "discharge_port", "cargo_size",
    "incoterm", "vessel", "dwt", "loa",
    "starting_freight_quote_currency", "starting_freight_quote",
    "final_freight_quote_currency", "final_freight_quote",
    "laytime_start_date", "laytime_end_date",
    "demurrage_currency", "demurrage",
]

FEATURES = datasets.Features(
    {
        "thread_id": datasets.Value("string"),
        "email_chain": [
            {
                "from": datasets.Value("string"),
                "to": datasets.Value("string"),
                "subject": datasets.Value("string"),
                "timestamp": datasets.Value("string"),
                "body": datasets.Value("string"),
                "message_id": datasets.Value("string"),
            }
        ],
        "labels": {key: datasets.Value("string") for key in _LABEL_KEYS},
        "generation_method": datasets.Value("string"),
        "model": datasets.Value("string"),
        "synthetic": datasets.Value("bool"),
    }
)


def _read_split(filepath):
    """Yield records from a gzipped JSONL file."""
    with gzip.open(filepath, "rt", encoding="utf-8") as f:
        for line in f:
            yield json.loads(line)


def _make_generator(filepath):
    """Return a generator function (required by Dataset.from_generator)."""
    def gen():
        yield from _read_split(filepath)
    return gen


def load(split=None, data_dir=None):
    """Load the MaritimEmails dataset.

    Args:
        split: One of "train", "validation", "test", or None for all splits.
        data_dir: Directory containing the .jsonl.gz files. Defaults to the
            directory containing this script.

    Returns:
        A ``datasets.Dataset`` if *split* is given, otherwise a
        ``datasets.DatasetDict`` with keys "train", "validation", "test".
    """
    data_dir = Path(data_dir) if data_dir else _DIR

    if split is not None:
        if split not in _SPLIT_FILES:
            raise ValueError(f"Unknown split {split!r}. Choose from {list(_SPLIT_FILES)}")
        return datasets.Dataset.from_generator(
            _make_generator(data_dir / _SPLIT_FILES[split]),
            features=FEATURES,
        )

    return datasets.DatasetDict(
        {
            name: datasets.Dataset.from_generator(
                _make_generator(data_dir / filename),
                features=FEATURES,
            )
            for name, filename in _SPLIT_FILES.items()
        }
    )
