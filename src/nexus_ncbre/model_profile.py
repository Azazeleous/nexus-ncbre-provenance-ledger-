"""Model architecture accounting; fields are provenance, never Bitcoin consensus inputs."""
from dataclasses import asdict, dataclass

from .provenance import digest


@dataclass(frozen=True)
class ModelProfile:
    schema: str
    total_params: int
    vocab_size: int
    hidden_size: int
    tied_embeddings: bool = True

    def __post_init__(self):
        if min(self.total_params, self.vocab_size, self.hidden_size) <= 0:
            raise ValueError("parameter dimensions must be positive")

    @property
    def embedding_params(self) -> int:
        return self.vocab_size * self.hidden_size * (1 if self.tied_embeddings else 2)

    @property
    def non_embedding_params(self) -> int:
        value = self.total_params - self.embedding_params
        if value < 0:
            raise ValueError("embedding parameters exceed total parameter count")
        return value

    def receipt(self) -> dict:
        body = {**asdict(self), "embedding_params": self.embedding_params,
                "non_embedding_params": self.non_embedding_params}
        return {**body, "profile_sha256": digest(body)}
