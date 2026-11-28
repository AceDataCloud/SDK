"""Public data returned by synchronous ACE Music asset lookups."""

from typing import Literal, TypedDict


class _AssetMetadata(TypedDict, total=False):
    expires_at: float
    duration_seconds: float


class AcemusicAsset(_AssetMetadata):
    id: str
    type: Literal["midi", "image", "video"]
    name: str
    status: Literal["available", "expired"]


class AcemusicAssetResult(TypedDict):
    success: bool
    data: AcemusicAsset


class AcemusicAssetList(TypedDict):
    items: list[AcemusicAsset]
    count: int
