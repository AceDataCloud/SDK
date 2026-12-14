"""The three languages must expose the same provider surface.

Go drifting behind Python is what this whole generation pipeline exists to
prevent — the Go client was missing seven namespaces and pointed at a different
base URL for months without anyone noticing. These tests read the other two
languages' sources so a divergence fails here rather than in someone's
production traffic.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import get_args

import pytest

from acedatacloud import AceDataCloud, AiChatModel

REPO = Path(__file__).resolve().parents[2]
TS_PROVIDERS = REPO / "typescript" / "src" / "resources" / "providers"
GO_ROOT = REPO / "go"


def _python_providers() -> set[str]:
    from acedatacloud.resources.providers import _attach

    source = (Path(_attach.__file__)).read_text()
    return set(re.findall(r"client\.(\w+) = ", source))


def _typescript_providers() -> set[str]:
    index = (TS_PROVIDERS / "index.ts").read_text()
    return set(re.findall(r"client\.(\w+) = new", index))


def _go_providers() -> set[str]:
    attach = (GO_ROOT / "providers_attach.go").read_text()
    return set(re.findall(r"return c\.providers\.(\w+)", attach))


def _normalise(names: set[str]) -> set[str]:
    """Each language spells a compound name its own way (nano_banana vs nanobanana)."""
    return {n.replace("_", "").lower() for n in names}


@pytest.mark.skipif(not TS_PROVIDERS.exists(), reason="typescript sources not present")
def test_python_and_typescript_expose_the_same_providers():
    assert _normalise(_python_providers()) == _normalise(_typescript_providers())


@pytest.mark.skipif(not GO_ROOT.exists(), reason="go sources not present")
def test_python_and_go_expose_the_same_providers():
    assert _normalise(_python_providers() | {"kling"}) == _normalise(_go_providers())
    assert hasattr(AceDataCloud(api_token="test"), "kling")


@pytest.mark.skipif(not GO_ROOT.exists(), reason="go sources not present")
def test_base_urls_agree_across_languages():
    """Go silently pointed at api.acedata.cloud after the others moved to x402."""
    from acedatacloud import _client

    python_base = _client._API_BASE
    go_base = re.search(r'defaultAPIBase\s+= "([^"]+)"', (GO_ROOT / "options.go").read_text())
    assert go_base and go_base.group(1) == python_base

    ts_transport = (REPO / "typescript" / "src" / "runtime" / "transport.ts").read_text()
    assert python_base in ts_transport


def test_every_provider_is_reachable_from_the_client():
    client = AceDataCloud(api_token="test")
    for name in _python_providers():
        assert hasattr(client, name), f"generated {name} but the client does not expose it"


@pytest.mark.skipif(not TS_PROVIDERS.exists(), reason="typescript sources not present")
def test_aichat_deepseek_model_suggestions_match():
    expected = [
        "deepseek-v4.1-flash-1017",
        "deepseek-v4.1-flash",
        "deepseek-v4-flash",
        "deepseek-flash",
        "deepseek-v4-pro",
        "deepseek-v3.2",
    ]
    assert [model for model in get_args(AiChatModel) if model.startswith("deepseek-")] == expected
    ts_source = (TS_PROVIDERS.parent / "aichat.ts").read_text()
    assert re.findall(r"^  \| '(deepseek-[^']+)'$", ts_source, re.MULTILINE) == expected


def test_public_model_suggestions_match_across_languages():
    from acedatacloud.resources.glm import GlmModel
    from acedatacloud.resources.openai_compat import OpenAIImageModel

    for alias, filename in ((AiChatModel, "aichat.ts"), (GlmModel, "glm.ts"), (OpenAIImageModel, "openai.ts")):
        source = (TS_PROVIDERS.parent / filename).read_text()
        suggestions = set(re.findall(r"^  \| '([^']+)'$", source, re.MULTILINE))
        assert suggestions == set(get_args(alias))
    for alias in (AiChatModel, GlmModel):
        assert {"glm-5.4", "glm-5.3-flash", "glm-5.3-flashx"} <= set(get_args(alias))
    assert {"gpt-5", "gpt-4", "gpt-4.1-nano", "o1", "o3", "o4-mini"}.isdisjoint(get_args(AiChatModel))
    assert {"gpt-4-all", "o1-all", "o4-mini-high-all"} <= set(get_args(AiChatModel))
    snapshot = json.loads((REPO / "scripts/specs/8f01fe72-8a3e-4872-8d8d-330cde179b3a.json").read_text())
    models = snapshot["paths"]["/openai/images/generations"]["post"]["requestBody"]["content"]["application/json"][
        "schema"
    ]["properties"]["model"]["enum"]
    assert set(get_args(OpenAIImageModel)) == set(models)
    go_source = (GO_ROOT / "openai.go").read_text()
    assert set(re.findall(r'OpenAIImageModel = "([^"]+)"', go_source)) == set(models)
