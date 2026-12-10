from dataclasses import dataclass
from typing import Protocol
import pandas as pd


class ProviderError(RuntimeError):
    pass


@dataclass
class FetchRequest:
    identifier: str
    start: str
    end: str
    vintage: str | None = None
    fields: tuple[str, ...] = ()


@dataclass
class ProviderResult:
    observations: pd.DataFrame
    raw: bytes
    metadata: dict


class Provider(Protocol):
    def fetch(self, request: FetchRequest) -> ProviderResult: ...
