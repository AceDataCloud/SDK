"""Generator contract tests — Param.default() and request serialization."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

from genlib.model import Endpoint, Param, Service
from genlib.python_gen import render


def test_maestro_preserves_exported_type_aliases():
    from acedatacloud.resources.providers.maestro import MaestroStyle, MaestroVoice

    service = Service(
        "maestro",
        {"endpoints": [{"id": "ab512c42-324c-42e6-8d79-49a5042f3548", "path": "/maestro/videos"}]},
        Path(__file__).resolve().parents[2] / "scripts/specs",
    )
    source = render(service)
    assert "MaestroStyle = str" in source
    assert "MaestroVoice = " in source
    assert MaestroStyle is str
    assert "str" in str(MaestroVoice)


def test_default_only_reads_schema_default():
    """example is illustrative, not a fallback — don't send it."""
    p = Param("size", {"type": "string", "example": "2K"}, required=False)
    assert p.default() is None


def test_default_returns_schema_default():
    p = Param("mode", {"type": "string", "default": "fast"}, required=False)
    assert p.default() == "fast"


def test_suno_model_default_is_left_to_the_server():
    service = Service(
        "suno",
        {"endpoints": [{"id": "09a26295-5972-4392-9318-dcd9b218f90d", "path": "/suno/audios"}]},
        Path(__file__).resolve().parents[2] / "scripts/specs",
    )
    model = next(param for param in service.endpoints[0].params if param.name == "model")
    assert model.schema["default"] == "chirp-v6"
    assert model.default() is None
    assert model.enum[:5] == ["chirp-v6", "chirp-v6-wild", "chirp-v6-mini", "chirp-v6.1", "chirp-v6.1-wild"]
    assert model.enum[5:] == model.schema["x-deprecated-enum"]


def test_default_rejects_default_not_in_enum():
    """A default that contradicts the enum is invalid."""
    p = Param("size", {"type": "string", "enum": ["1K", "4K"], "default": "adaptive"}, required=False)
    assert p.default() is None


def test_default_accepts_default_in_enum():
    p = Param("size", {"type": "string", "enum": ["1K", "2K", "4K"], "default": "2K"}, required=False)
    assert p.default() == "2K"


def test_required_param_has_no_default():
    """Required means the caller must supply it."""
    p = Param("prompt", {"type": "string", "example": "a cat"}, required=True)
    assert p.default() is None


def test_endpoint_is_pollable_only_when_schema_or_manifest_declares_it():
    sync_spec = {
        "paths": {
            "/suno/persona": {
                "post": {
                    "requestBody": {"content": {"application/json": {"schema": {"type": "object", "properties": {}}}}}
                }
            }
        }
    }
    async_spec = {
        "paths": {
            "/suno/audios": {
                "post": {
                    "requestBody": {
                        "content": {
                            "application/json": {
                                "schema": {"type": "object", "properties": {"async": {"type": "boolean"}}}
                            }
                        }
                    }
                }
            }
        }
    }

    assert not Endpoint("suno", "/suno/persona", sync_spec).pollable
    assert Endpoint("suno", "/suno/audios", async_spec).pollable
    assert Endpoint("maestro", "/maestro/videos", sync_spec, pollable=True).pollable


def test_array_of_object_union_stays_structured_in_all_languages():
    schema = {
        "type": "array",
        "items": {
            "oneOf": [
                {"type": "object", "properties": {"text": {"type": "string"}}},
                {"type": "object", "properties": {"image_url": {"type": "string"}}},
            ]
        },
    }
    param = Param("content", schema, required=True)

    assert param.py_type() == "list[dict[str, Any]]"
    assert param.ts_type() == "Array<Record<string, unknown>>"
    assert param.go_type() == "[]map[string]any"


def test_schema_can_request_optional_pointer_in_go():
    param = Param("layer_decomposition", {"type": "boolean", "x-go-optional-pointer": True}, required=False)
    assert param.go_type() == "*bool"


def test_plain_optional_boolean_preserves_go_value_type():
    param = Param("watermark", {"type": "boolean"}, required=False)
    assert param.go_type() == "bool"


def test_pattern_string_becomes_precise_typescript_literals():
    param = Param("size", {"type": "string", "pattern": r"^(1K|1\.5K|auto|[0-9]+x[0-9]+)$"}, required=False)
    assert param.py_type() == 'Literal["1K", "1.5K", "auto"] | str'
    assert param.ts_type() == '"1K" | "1.5K" | "auto" | `${number}x${number}`'


def test_string_or_array_union_stays_typed():
    param = Param(
        "image",
        {"oneOf": [{"type": "string"}, {"type": "array", "items": {"type": "string"}}]},
        required=False,
    )
    assert param.py_type() == "str | list[str]"
    assert param.ts_type() == "string | string[]"


def test_optional_union_uses_nil_aware_go_any_type():
    param = Param(
        "image",
        {"oneOf": [{"type": "string"}, {"type": "array", "items": {"type": "string"}}]},
        required=False,
    )
    assert param.go_type() == "any"


def test_strict_reference_array_gets_precise_types():
    schema = {
        "type": "array",
        "items": {
            "type": "object",
            "additionalProperties": False,
            "required": ["audio", "text"],
            "properties": {
                "audio": {"type": "string"},
                "text": {"type": "string"},
            },
        },
    }
    param = Param("references", schema, required=False)
    assert param.py_type() == "list[dict[str, str]]"
    assert param.ts_type() == "Array<{ audio: string; text: string }>"


def test_endpoint_extracts_non_accept_header_parameters():
    spec = {
        "paths": {
            "/fish/tts": {
                "post": {
                    "parameters": [
                        {"in": "header", "name": "accept", "schema": {"type": "string"}},
                        {"in": "header", "name": "model", "schema": {"type": "string"}},
                    ],
                    "requestBody": {
                        "content": {
                            "application/json": {
                                "schema": {"type": "object", "properties": {"text": {"type": "string"}}}
                            }
                        }
                    },
                }
            }
        }
    }
    endpoint = Endpoint("fish", "/fish/tts", spec)
    assert [param.name for param in endpoint.header_params] == ["model"]


def test_hyphenated_header_has_valid_python_parameter_and_wire_name(tmp_path):
    spec = {
        "paths": {
            "/example/generate": {
                "post": {
                    "parameters": [{"in": "header", "name": "X-Request-Tag", "schema": {"type": "string"}}],
                }
            }
        }
    }
    (tmp_path / "example.json").write_text(json.dumps(spec), encoding="utf-8")
    service = Service("example", {"endpoints": [{"id": "example", "path": "/example/generate"}]}, tmp_path)
    source = render(service)
    compile(source, "example-generated", "exec")
    assert "x_request_tag: str | None = None" in source
    assert '"X-Request-Tag": x_request_tag' in source


def test_acemusic_task_generation_keeps_distinct_action_types_and_pagination():
    service = Service(
        "acemusic",
        {
            "endpoints": [
                {"id": "4c52eae4-e361-5ccb-9af4-1892e918649f", "path": "/acemusic/audios"},
                {"id": "cd422d13-3e61-5d2e-88fc-7281ff471565", "path": "/acemusic/tasks"},
            ]
        },
        Path(__file__).resolve().parents[2] / "scripts/specs",
    )
    source = render(service)
    assert 'action: Literal["generate", "upload", "cover", "mashup"] | None = None' in source
    assert 'action: Literal["retrieve", "retrieve_batch", "list"]' in source
    task = next(ep for ep in service.endpoints if ep.path.endswith("/tasks"))
    assert next(p for p in task.params if p.name == "page").default() is None
    assert next(p for p in task.params if p.name == "page_size").default() is None


def test_action_forbidden_defaults_are_left_to_the_server():
    service = Service(
        "acemusic",
        {"endpoints": [{"id": "4c52eae4-e361-5ccb-9af4-1892e918649f", "path": "/acemusic/audios"}]},
        Path(__file__).resolve().parents[2] / "scripts/specs",
    )
    parameters = {parameter.name: parameter for parameter in service.endpoints[0].params}
    for field in ("model", "custom", "audio_influence"):
        assert parameters[field].default() is None
    assert parameters["action"].default() == "generate"
    assert parameters["custom"].schema["x-go-omit-false"] is True
