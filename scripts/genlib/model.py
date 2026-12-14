#!/usr/bin/env python3
"""Generate the SDK's provider-axis classes from the platform's OpenAPI specs.

The SDK was kept in sync by hand (in practice, by an LLM agent reading Docs),
which is why Go drifted, why Midjourney was deleted rather than modeled, and why
`model` enums went stale. The specs already describe every parameter precisely;
this turns them into code so the three languages cannot disagree.

Usage:
    python scripts/generate_providers.py --manifest <services.json> --specs <dir>

The curated manifest says which services and endpoints to expose. The pinned
specs are imported from an exact PlatformBackend checkout by
`sync_from_platformbackend.py`, which uses the canonical OpenAPI normalizer
to resolve source translation tokens before generation.
"""

from __future__ import annotations

import json
import keyword
import re
from pathlib import Path
from typing import Any

# Parameters the SDK owns rather than the caller.
CONTROL = {"async", "callback_url", "webhook_url"}

PY_TYPES = {"string": "str", "integer": "int", "number": "float", "boolean": "bool"}
TS_TYPES = {
    "string": "string",
    "integer": "number",
    "number": "number",
    "boolean": "boolean",
}
GO_TYPES = {
    "string": "string",
    "integer": "int",
    "number": "float64",
    "boolean": "bool",
}


def snake(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def camel(name: str) -> str:
    head, *rest = snake(name).split("_")
    return head + "".join(p.title() for p in rest)


def pascal(name: str) -> str:
    return "".join(p.title() for p in snake(name).split("_"))


def py_param(name: str) -> str:
    """`async` and friends are reserved; the SDK's convention is a trailing _."""
    normalized = re.sub(r"[^a-zA-Z0-9_]", "_", name)
    if normalized != name:
        normalized = normalized.lower()
    return f"{normalized}_" if keyword.iskeyword(normalized) else normalized


def operation(spec: dict) -> dict:
    for _path, methods in (spec.get("paths") or {}).items():
        for method, op in (methods or {}).items():
            if method.lower() == "post":
                return op or {}
    return {}


def request_schema(spec: dict) -> dict:
    content = (operation(spec).get("requestBody") or {}).get("content") or {}
    schema = (content.get("application/json") or {}).get("schema") or {}
    def resolve(node, seen=()):
        ref = node.get("$ref")
        if ref and ref.startswith("#/") and ref not in seen:
            value = spec
            for part in ref[2:].split("/"):
                value = value[part.replace("~1", "/").replace("~0", "~")]
            return resolve(value, (*seen, ref))
        if "allOf" in node and not node.get("properties"):
            result = dict(node)
            properties = dict(node.get("properties", {}))
            required = list(node.get("required", []))
            for child in node["allOf"]:
                value = resolve(child, seen)
                properties.update(value.get("properties", {}))
                required.extend(value.get("required", []))
            result.update(properties=properties, required=list(dict.fromkeys(required)))
            return result
        variants = node.get("oneOf") or node.get("anyOf")
        if (not node.get("properties") or set(node.get("properties", {})) == {"action"}) and isinstance(variants, list) and variants:
            branches = [resolve(child, seen) for child in variants]
            properties = dict(node.get("properties", {}))
            required = set(branches[0].get("required", []))
            for branch in branches:
                required &= set(branch.get("required", []))
                for name, field in branch.get("properties", {}).items():
                    if name not in properties:
                        properties[name] = dict(field)
                    elif properties[name] != field:
                        previous = properties[name]
                        if previous.get("type") == field.get("type") and previous.get("enum") and field.get("enum"):
                            properties[name] = {**previous, "enum": list(dict.fromkeys(previous["enum"] + field["enum"]))}
                        else:
                            properties[name] = {"anyOf": [previous, field]}
            return {**node, "properties": properties, "required": sorted(required | set(node.get("required", [])))}
        return node
    resolved = resolve(schema)
    properties = dict(resolved.get("properties") or {})
    for name, field in properties.items():
        items = field.get("items")
        if field.get("type") == "array" and isinstance(items, dict) and "$ref" in items:
            properties[name] = {**field, "items": resolve(items)}
    return {**resolved, "properties": properties} if properties else resolved


def summary(spec: dict) -> str:
    for _path, methods in (spec.get("paths") or {}).items():
        for _method, op in (methods or {}).items():
            text = op.get("summary") or op.get("description") or ""
            if text and not text.startswith("$t("):
                return " ".join(text.split())[:200]
    return ""


def _array_items_are_objects(schema: dict[str, Any]) -> bool:
    items = schema.get("items") or {}
    if items.get("type") == "object":
        return True
    for union in ("oneOf", "anyOf"):
        variants = items.get(union)
        if (
            isinstance(variants, list)
            and variants
            and all(
                isinstance(variant, dict) and variant.get("type") == "object"
                for variant in variants
            )
        ):
            return True
    return False


class Param:
    def __init__(self, name: str, schema: dict, required: bool) -> None:
        self.name = name
        self.schema = schema or {}
        self.required = required
        self.type = self.schema.get("type")
        self.enum = [e for e in (self.schema.get("enum") or []) if isinstance(e, str)]
        self.description = " ".join(str(self.schema.get("description") or "").split())

    @property
    def is_control(self) -> bool:
        return self.name in CONTROL

    def default(self) -> Any:
        """Return a valid schema default, never an illustrative example."""
        if self.schema.get("x-sdk-server-default") is True:
            return None
        enum = self.enum
        if "default" in self.schema and (not enum or self.schema["default"] in enum):
            return self.schema["default"]
        return None

    def py_type(self) -> str:
        variants = self.schema.get("oneOf") or []
        if {variant.get("type") for variant in variants} == {"string", "array"}:
            return "str | list[str]"
        if self.enum:
            return "Literal[" + ", ".join(json.dumps(e) for e in self.enum) + "]"
        pattern = self.schema.get("pattern")
        if (
            self.type == "string"
            and isinstance(pattern, str)
            and pattern.startswith("^(")
            and pattern.endswith(")$")
        ):
            values = [
                part.replace("\\.", ".")
                for part in pattern[2:-2].split("|")
                if re.fullmatch(r"[A-Za-z0-9.\\-]+", part)
            ]
            if values:
                return (
                    "Literal["
                    + ", ".join(json.dumps(value) for value in values)
                    + "] | str"
                )
        variants = self.schema.get("oneOf") or self.schema.get("anyOf")
        if isinstance(variants, list):
            types = [
                Param(self.name, variant, self.required).py_type()
                for variant in variants
                if isinstance(variant, dict)
            ]
            if types:
                return " | ".join(dict.fromkeys(types))
        if self.type == "array":
            item = (self.schema.get("items") or {}).get("type")
            if item == "string" and self.schema["items"].get("nullable"):
                return "list[str | None]"
            if _array_items_are_objects(self.schema):
                items = self.schema.get("items") or {}
                properties = items.get("properties") or {} if items.get("additionalProperties") is False else {}
                if properties:
                    value_types = {PY_TYPES.get(prop.get("type"), "Any") for prop in properties.values()}
                    value_type = next(iter(value_types)) if len(value_types) == 1 else "Any"
                    return f"list[dict[str, {value_type}]]"
                return "list[dict[str, Any]]"
            return f"list[{PY_TYPES.get(item, 'Any')}]"
        if self.type == "object":
            return "dict[str, Any]"
        return PY_TYPES.get(self.type, "Any")

    def ts_type(self) -> str:
        variants = self.schema.get("oneOf") or []
        if {variant.get("type") for variant in variants} == {"string", "array"}:
            return "string | string[]"
        if self.enum:
            return " | ".join(json.dumps(e) for e in self.enum)
        variants = self.schema.get("oneOf") or self.schema.get("anyOf")
        if isinstance(variants, list):
            types = [
                Param(self.name, variant, self.required).ts_type()
                for variant in variants
                if isinstance(variant, dict)
            ]
            if types:
                return " | ".join(dict.fromkeys(types))
        pattern = self.schema.get("pattern")
        if (
            self.type == "string"
            and isinstance(pattern, str)
            and pattern.startswith("^(")
            and pattern.endswith(")$")
        ):
            parts = pattern[2:-2].split("|")
            rendered = []
            for part in parts:
                if part == "[0-9]+x[0-9]+":
                    rendered.append("`${number}x${number}`")
                elif re.fullmatch(r"[A-Za-z0-9.\\-]+", part):
                    rendered.append(json.dumps(part.replace(r"\.", ".")))
            if rendered:
                return " | ".join(rendered)
        if self.type == "array":
            item = (self.schema.get("items") or {}).get("type")
            if item == "string" and self.schema["items"].get("nullable"):
                return "(string | null)[]"
            if _array_items_are_objects(self.schema):
                items = self.schema.get("items") or {}
                properties = items.get("properties") or {} if items.get("additionalProperties") is False else {}
                required = set(items.get("required") or [])
                fields = "; ".join(
                    f"{camel(name)}{'' if name in required else '?'}: {TS_TYPES.get(prop.get('type'), 'unknown')}"
                    for name, prop in properties.items()
                )
                return f"Array<{{ {fields} }}>" if fields else "Array<Record<string, unknown>>"
            return f"{TS_TYPES.get(item, 'unknown')}[]"
        if self.type == "object":
            return "Record<string, unknown>"
        return TS_TYPES.get(self.type, "unknown")

    def go_type(self) -> str:
        if self.type == "array":
            item = (self.schema.get("items") or {}).get("type")
            if item == "string" and self.schema["items"].get("nullable"):
                return "[]*string"
            if _array_items_are_objects(self.schema):
                return "[]map[string]any"
            return f"[]{GO_TYPES.get(item, 'any')}"
        if self.type == "object":
            return "map[string]any"
        scalar = GO_TYPES.get(self.type, "any")
        if self.schema.get("x-go-optional-pointer") is True:
            return f"*{scalar}"
        return scalar


# The last path segment names the artifact ("/flux/images"), but a method reads
# better as a verb. Exactly one endpoint per service becomes `generate`; the
# others keep their own noun, which is what distinguishes them.
_PRIMARY = {"images", "videos", "audios", "tts"}

# Which artifact a service is really about. Producer exposes /producer/videos
# (render a finished track to video) alongside /producer/audios (write the
# music) — picking whichever came first in the spec listing made
# `producer.generate` mean "render a video", so calling it demanded an audio_id
# the caller had no way to have.
_MODALITY_PRIMARY = {
    "AI Image": "images",
    "AI Video": "videos",
    "AI Audio": "audios",
    "AI 3D": "generations",
}


def _method_name(path: str) -> str:
    tail = snake(path.rsplit("/", 1)[-1])
    return "generate" if tail in _PRIMARY else (tail or "generate")


class Endpoint:
    def __init__(
        self, alias: str, path: str, spec: dict, *, pollable: bool = False
    ) -> None:
        self.alias = alias
        self.path = path
        self.method = _method_name(path)
        schema = request_schema(spec)
        required = set(schema.get("required") or [])
        props: dict[str, dict] = schema.get("properties") or {}
        self.summary = summary(spec)
        self.params = [Param(n, s, n in required) for n, s in props.items()]
        # Action branches may explicitly forbid a field with a global default.
        # Let the server apply those defaults rather than injecting a generate
        # model/custom value into upload, cover or mashup requests.
        branches = schema.get("oneOf") or []
        for param in self.params:
            if any(
                any(param.name in item.get("required", []) for item in branch.get("not", {}).get("anyOf", []))
                for branch in branches
            ):
                param.schema = {key: value for key, value in param.schema.items() if key != "default"}
                if param.type == "boolean":
                    param.schema["x-go-omit-false"] = True
        # ACE Music offers mutually exclusive pagination shapes. Server defaults
        # apply only when neither shape is sent; materializing page defaults
        # beside an explicit limit/offset would create an invalid request.
        if alias == "acemusic" and path.endswith("/tasks"):
            for param in self.params:
                if param.name in {"page", "page_size"}:
                    param.schema = {key: value for key, value in param.schema.items() if key != "default"}
        # These endpoints are discriminated unions. The server applies defaults
        # only to the selected action and rejects keys belonging to other actions.
        if alias == "tripo" and path in {"/tripo/models", "/tripo/animations"}:
            for param in self.params:
                if not param.required:
                    param.schema = {key: value for key, value in param.schema.items() if key != "default"}
                    if param.type in {"boolean", "integer", "number"}:
                        param.schema["x-go-optional-pointer"] = True
        header_parameters = [
            p for p in (operation(spec).get("parameters") or [])
            if p.get("in") == "header" and p.get("name") != "accept"
        ]
        self.header_params = [
            Param(p["name"], p.get("schema") or {}, bool(p.get("required")))
            for p in header_parameters
        ]
        # ACE Music documents this retry option in its guides and omits it from
        # the request forms. Preserve the SDK argument for paid submissions.
        if path in {"/acemusic/audios", "/acemusic/assets"} and not any(
            param.name.lower() == "idempotency-key" for param in self.header_params
        ):
            self.header_params.append(Param("Idempotency-Key", {"type": "string"}, False))
        self.pollable = "async" in props or pollable
        self.async_default: bool | None = True
        self.fixed_action: str | None = None
        self.accepts_callback = "callback_url" in props if path == "/magi/tasks" else True
        self.result_type: str | None = None

    @property
    def requires_idempotency_key(self) -> bool:
        return any(p.required and p.name.lower() == "idempotency-key" for p in self.header_params)

    @property
    def body_params(self) -> list[Param]:
        return [p for p in self.params if not p.is_control]

    @property
    def callable_params(self) -> list[Param]:
        """Required first — a Python signature cannot put a defaulted arg before one."""
        return sorted(self.body_params + self.header_params, key=lambda p: not p.required)


def acemusic_asset_operations(alias: str, path: str, spec: dict) -> list[Endpoint]:
    """The asset endpoint mixes a paid task submission with two synchronous reads."""
    endpoints = []
    for method, action, required, optional in (
        ("upload_asset", "upload", {"type", "url"}, {"name", "async", "callback_url"}),
        ("get_asset", "retrieve", {"id"}, set()),
        ("list_assets", "retrieve", set(), {"page", "page_size", "type"}),
    ):
        endpoint = Endpoint(alias, path, spec)
        endpoint.method = method
        endpoint.fixed_action = action
        fields = required | optional
        available = {param.name for param in endpoint.params}
        if not fields <= available:
            raise ValueError(f"{path}: {method} missing spec fields {sorted(fields - available)}")
        endpoint.params = [p for p in endpoint.params if p.name in fields]
        for param in endpoint.params:
            param.required = param.name in required
        endpoint.pollable = action == "upload"
        endpoint.accepts_callback = endpoint.pollable
        if not endpoint.pollable:
            endpoint.header_params = []
            endpoint.result_type = "AcemusicAssetResult" if method == "get_asset" else "AcemusicAssetList"
        endpoint.summary = {
            "upload_asset": "Import one MIDI, image or video asset as a priced task where enabled.",
            "get_asset": "Read one owned reference asset by its platform asset ID for free.",
            "list_assets": "List owned reference assets with optional type filtering for free.",
        }[method]
        endpoints.append(endpoint)
    return endpoints


SUNO_BETA_METHODS = {
    "/suno/custom-models": {
        "create": "create_custom_model",
        "generate": "generate_with_custom_model",
        "retrieve": "get_custom_model",
        "retrieve_batch": "list_custom_models",
        "delete": "archive_custom_model",
    },
    "/suno/projects": {
        "create": "create_project",
        "retrieve": "get_project",
        "save": "save_project",
        "upload": "upload_project_audio",
        "add_track": "add_project_track",
        "generate_track": "generate_project_track",
        "replace_section": "replace_project_section",
        "commit_candidate": "commit_project_candidate",
        "remove_track": "remove_project_track",
        "render": "render_project",
    },
}


def suno_beta_operations(alias: str, path: str, spec: dict) -> list[Endpoint]:
    """Use each action schema and its result shape rather than merging their fields."""
    methods = SUNO_BETA_METHODS[path]
    endpoints = []
    for variant in request_schema(spec)["oneOf"]:
        schema = spec["components"]["schemas"][variant["$ref"].split("/")[-1]] if "$ref" in variant else variant
        properties = schema["properties"]
        action, = properties["action"]["enum"]
        endpoint = Endpoint(alias, path, spec)
        endpoint.method = methods[action]
        endpoint.fixed_action = action
        endpoint.summary = f"Suno Beta {action} operation on {path}."
        required = set(schema["required"])
        endpoint.params = []
        for name, field in properties.items():
            if name == "action":
                continue
            if name not in required and name not in CONTROL:
                # The server applies defaults after checking the original request's
                # idempotency fingerprint. Keep omitted fields identical in all SDKs.
                field = {key: value for key, value in field.items() if key != "default"}
                if field.get("type") in {"boolean", "integer", "number"}:
                    field["x-go-optional-pointer"] = True
            endpoint.params.append(Param(name, field, name in required))
        endpoint.pollable = "async" in properties
        endpoint.async_default = properties.get("async", {}).get("default")
        endpoint.accepts_callback = "callback_url" in properties
        if path == "/suno/projects":
            key, = [p for p in endpoint.header_params if p.name.lower() == "idempotency-key"]
            key.required = action != "retrieve"
            key.description = "Caller-supplied key for this project operation. Reuse it with the original payload."
        elif action == "create" and not any(p.name.lower() == "idempotency-key" for p in endpoint.header_params):
            # Custom-model creation supports this header in the worker and native MCP.
            endpoint.header_params.append(Param("Idempotency-Key", {"type": "string"}, False))
        endpoints.append(endpoint)
    if {op.fixed_action for op in endpoints} != set(methods):
        raise ValueError(f"{path}: public action schemas differ from the SDK method list")
    return endpoints


class Service:
    def __init__(self, alias: str, meta: dict, specs: Path) -> None:
        self.alias = alias
        self.category = meta.get("category") or ""
        self.tasks_path = meta.get("tasks")
        self.endpoints: list[Endpoint] = []
        for ep in meta["endpoints"]:
            spec_file = specs / f"{ep['id']}.json"
            if not spec_file.exists():
                continue
            spec = json.loads(spec_file.read_text())
            if alias == "acemusic" and ep["path"] == "/acemusic/assets":
                self.endpoints.extend(acemusic_asset_operations(alias, ep["path"], spec))
                continue
            if alias == "suno" and ep["path"] in SUNO_BETA_METHODS:
                self.endpoints.extend(suno_beta_operations(alias, ep["path"], spec))
                continue
            self.endpoints.append(
                Endpoint(
                    alias,
                    ep["path"],
                    spec,
                    pollable=bool(ep.get("pollable")),
                )
            )
        self._name_methods()

    def _name_methods(self) -> None:
        """Give exactly one endpoint the name `generate`, and make it the right one."""
        want = _MODALITY_PRIMARY.get(self.category)
        primary = None
        if want:
            primary = next(
                (e for e in self.endpoints if snake(e.path.rsplit("/", 1)[-1]) == want),
                None,
            )
        if primary is None:
            primary = next((e for e in self.endpoints if e.method == "generate"), None)

        for ep in self.endpoints:
            if ep is primary:
                ep.method = "generate"
            elif ep.method == "generate":
                # Lost the claim; fall back to its own noun.
                ep.method = snake(ep.path.rsplit("/", 1)[-1]) or snake(
                    ep.path.replace("/", "_")
                )

        seen: set[str] = set()
        for ep in self.endpoints:
            # Two endpoints under one service can still end in the same word.
            if ep.method in seen:
                ep.method = snake(ep.path.replace("/", "_"))
            seen.add(ep.method)

    @property
    def py_module(self) -> str:
        return snake(self.alias)

    @property
    def class_name(self) -> str:
        return pascal(self.alias)

    @property
    def attr(self) -> str:
        return snake(self.alias)


# Services whose hand-written class knows things the spec does not — Kling's
# cross-field validation ("4k mode requires kling-v3"), OpenAI's chat/embeddings
# surface, Veo's upsample/extend/reshoot/objects endpoints (absent from the
# generation manifest), the search and shortener helpers. Generating over them
# would trade real knowledge for a mechanical translation.
HAND_WRITTEN = {"kling", "openai", "serp", "shorturl", "webextrator", "veo"}


def load(manifest: Path, specs: Path) -> list[Service]:
    data = json.loads(manifest.read_text())
    services = [
        Service(a, m, specs) for a, m in sorted(data.items()) if a not in HAND_WRITTEN
    ]
    return [s for s in services if s.endpoints]
