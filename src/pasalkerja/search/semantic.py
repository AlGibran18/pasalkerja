"""Semantic search: compare the meaning of a question with the meaning of a passage."""

import hashlib
import os
from collections.abc import Sequence
from pathlib import Path

import numpy as np
import onnxruntime
from huggingface_hub import hf_hub_download
from numpy.typing import NDArray
from tokenizers import Tokenizer, Truncation

# BGE-M3 from BAAI, MIT license, converted to ONNX with 8-bit weights.
MODEL = "Xenova/bge-m3"
REVISION = "4de13258303883538bd53b696b452bf8099f0858"
MODEL_FILE = "onnx/model_quantized.onnx"
MAX_TOKENS = 512
BATCH = 16
CACHE_DIR = Path(__file__).parents[3] / "build" / "vectors"

Vectors = NDArray[np.float32]


class Encoder:
    """Turn text into vectors. The first use downloads 570 MB."""

    def __init__(self) -> None:
        def download(name: str) -> str:
            return hf_hub_download(MODEL, name, revision=REVISION)

        tokenizer = Tokenizer.from_file(download("tokenizer.json"))
        tokenizer.padding = None
        tokenizer.truncation = Truncation(max_length=MAX_TOKENS)
        self.tokenizer = tokenizer.compile()
        self.session = onnxruntime.InferenceSession(
            download(MODEL_FILE), providers=["CPUExecutionProvider"]
        )

    def encode(self, texts: Sequence[str]) -> Vectors:
        """Return one vector of length 1 per text."""
        tokens = [encoding.ids for encoding in self.tokenizer.encode_batch(list(texts))]
        # Texts of similar length share a batch, so little time goes to padding.
        order = sorted(range(len(tokens)), key=lambda index: len(tokens[index]))
        vectors: list[Vectors | None] = [None] * len(tokens)
        for start in range(0, len(order), BATCH):
            batch = order[start : start + BATCH]
            width = max(len(tokens[index]) for index in batch)
            ids = np.ones((len(batch), width), dtype=np.int64)  # 1 is the padding token
            mask = np.zeros_like(ids)
            for row, index in enumerate(batch):
                ids[row, : len(tokens[index])] = tokens[index]
                mask[row, : len(tokens[index])] = 1
            output = self.session.run(None, {"input_ids": ids, "attention_mask": mask})[0]
            for row, index in enumerate(batch):
                first = output[row, 0]  # BGE-M3 keeps the meaning of a text in its first token
                vectors[index] = first / np.linalg.norm(first)
        return np.array(vectors, dtype=np.float32)


class SemanticIndex:
    def __init__(self, passages: Sequence[str], cache_dir: Path = CACHE_DIR) -> None:
        self.encoder = Encoder()
        content = "\0".join([MODEL, REVISION, MODEL_FILE, str(MAX_TOKENS), *passages])
        cache = cache_dir / f"{hashlib.sha256(content.encode()).hexdigest()[:16]}.npy"
        if cache.exists():
            self.vectors: Vectors = np.load(cache)
        else:
            # Law 6/2023 repeats Perppu 2/2022, so many passages occur twice.
            unique = list(dict.fromkeys(passages))
            place = {text: index for index, text in enumerate(unique)}
            self.vectors = self.encoder.encode(unique)[[place[text] for text in passages]]
            cache_dir.mkdir(parents=True, exist_ok=True)
            # A search that is stopped while saving must not leave half a file behind.
            partial = cache.with_suffix(f".{os.getpid()}.npy")
            np.save(partial, self.vectors)
            partial.replace(cache)

    def score(self, question: str) -> NDArray[np.float64]:
        """Return the cosine similarity of every passage."""
        vector = self.encoder.encode([question])[0]
        return np.asarray(self.vectors @ vector, dtype=np.float64)
