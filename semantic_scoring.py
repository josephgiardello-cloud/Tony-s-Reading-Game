"""Local natural-language-inference scoring for constructed responses."""
from dataclasses import dataclass
import json
import os
from pathlib import Path
from typing import Callable, Protocol, Sequence, cast

import numpy as np
import onnxruntime
from huggingface_hub import hf_hub_download
from tokenizers import Tokenizer

MODEL_ID = "cross-encoder/nli-MiniLM2-L6-H768"
MODEL_REVISION = "b95119ce93d3e065de6214e38cd4a97b0f2f2c6d"
MODEL_FILES = (
    "config.json",
    "tokenizer.json",
    "onnx/model_quint8_avx2.onnx",
)


class _Encoding(Protocol):
    ids: list[int]
    attention_mask: list[int]
    type_ids: list[int]


class _Tokenizer(Protocol):
    def enable_truncation(self, max_length: int) -> None:
        ...

    def enable_padding(self, *, pad_id: int, pad_token: str) -> None:
        ...

    def id_to_token(self, id: int) -> str | None:
        ...

    def encode_batch(self, input: Sequence[object], is_pretokenized: bool = False,
                     add_special_tokens: bool = True) -> Sequence[_Encoding]:
        ...


class _ModelInput(Protocol):
    name: str


class _InferenceSession(Protocol):
    def get_inputs(self) -> Sequence[_ModelInput]:
        ...

    def run(self, output_names: object, input_feed: object,
            run_options: object | None = None) -> Sequence[object]:
        ...


@dataclass(frozen=True)
class NliScores:
    contradiction: float
    entailment: float
    neutral: float


def default_model_directory() -> Path:
    configured = os.environ.get("TONYS_READING_GAME_NLI_MODEL_DIR")
    if configured:
        return Path(configured)
    cache_root = Path(os.environ.get("LOCALAPPDATA", Path.home() / ".cache"))
    return cache_root / "Tony's Reading Game" / "models" / "nli"


def download_local_nli_model(model_directory: Path | None = None) -> Path:
    destination = model_directory or default_model_directory()
    destination.mkdir(parents=True, exist_ok=True)
    download_file: Callable[..., str] = cast(Callable[..., str], hf_hub_download)
    for filename in MODEL_FILES:
        download_file(
            repo_id=MODEL_ID,
            filename=filename,
            revision=MODEL_REVISION,
            local_dir=str(destination),
        )
    return destination


class LocalNliScorer:
    def __init__(self, model_directory: Path | None = None):
        self.model_directory = model_directory or default_model_directory()
        self._session: _InferenceSession | None = None
        self._tokenizer: _Tokenizer | None = None
        self._labels: dict[int, str] | None = None

    def _load(self) -> None:
        config_path = self.model_directory / "config.json"
        tokenizer_path = self.model_directory / "tokenizer.json"
        model_path = self.model_directory / MODEL_FILES[2]
        missing = [path for path in (config_path, tokenizer_path, model_path)
                   if not path.is_file()]
        if missing:
            raise FileNotFoundError(
                "The local semantic model is not installed. Run "
                "'python -m tools.download_semantic_model' to download it."
            )

        with config_path.open(encoding="utf-8") as model_config_file:
            model_config = json.load(model_config_file)
        labels = {
            int(index): label.casefold()
            for index, label in model_config["id2label"].items()
        }
        required_labels = {"contradiction", "entailment", "neutral"}
        if set(labels) != {0, 1, 2} or set(labels.values()) != required_labels:
            raise ValueError("The local NLI model has an unsupported label mapping.")

        tokenizer = cast(_Tokenizer, Tokenizer.from_file(str(tokenizer_path)))
        pad_token_id = int(model_config["pad_token_id"])
        pad_token = tokenizer.id_to_token(pad_token_id)
        if pad_token is None:
            raise ValueError("The local NLI tokenizer has no padding token.")
        tokenizer.enable_truncation(max_length=512)
        tokenizer.enable_padding(
            pad_id=pad_token_id,
            pad_token=pad_token,
        )
        session = cast(
            _InferenceSession,
            onnxruntime.InferenceSession(
                str(model_path), providers=["CPUExecutionProvider"]),
        )

        self._labels = labels
        self._tokenizer = tokenizer
        self._session = session

    def score_pairs(self, pairs: list[tuple[str, str]]) -> list[NliScores]:
        if not pairs:
            return []
        if self._session is None:
            self._load()
        if self._session is None or self._tokenizer is None or self._labels is None:
            raise RuntimeError("The local NLI model failed to initialize.")
        encodings = self._tokenizer.encode_batch(pairs)
        inputs: dict[str, np.ndarray] = {}
        supported_inputs = {item.name for item in self._session.get_inputs()}
        for name, attribute in (
                ("input_ids", "ids"),
                ("attention_mask", "attention_mask"),
                ("token_type_ids", "type_ids")):
            if name in supported_inputs:
                inputs[name] = np.asarray(
                    [getattr(encoding, attribute) for encoding in encodings],
                    dtype=np.int64,
                )
        if set(inputs) != supported_inputs:
            raise ValueError("The local NLI model has unsupported input names.")

        outputs = self._session.run(None, inputs)
        if not outputs or not isinstance(outputs[0], np.ndarray):
            raise ValueError("The local NLI model returned invalid logits.")
        logits = np.asarray(outputs[0], dtype=np.float32)
        if logits.shape != (len(pairs), len(self._labels)):
            raise ValueError("The local NLI model returned an unsupported output shape.")
        shifted_logits = logits - np.max(logits, axis=1, keepdims=True)
        probabilities = np.exp(shifted_logits)
        probabilities /= np.sum(probabilities, axis=1, keepdims=True)
        scores_by_label = {
            label: probabilities[:, index]
            for index, label in self._labels.items()
        }
        return [
            NliScores(
                contradiction=float(scores_by_label["contradiction"][index]),
                entailment=float(scores_by_label["entailment"][index]),
                neutral=float(scores_by_label["neutral"][index]),
            )
            for index in range(len(pairs))
        ]
