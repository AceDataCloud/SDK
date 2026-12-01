"""Emit the TypeScript provider classes."""

from __future__ import annotations

import json
from pathlib import Path

from .model import Param, Service, camel, pascal

HEADER = """/**
 * {title} — generated from the platform OpenAPI spec.
 *
 * Do not edit by hand: run `python scripts/generate_providers.py`. Parameter
 * names, types, enums and required-ness all come from the live spec.
 */

import {{ Transport }} from '../../runtime/transport';
{task_import}"""


def _ts_literal(value: object) -> str:
    return json.dumps(value)


def _options_interface(svc: Service, ep) -> tuple[str, str]:
    name = f"{svc.class_name}{pascal(ep.method)}Options"
    lines = [f"export interface {name} {{"]
    for p in ep.callable_params:
        optional = "" if p.required else "?"
        doc = f"  /** {p.description} */\n" if p.description else ""
        lines.append(f"{doc}  {camel(p.name)}{optional}: {p.ts_type()};")
    if ep.pollable:
        default_note = "The API default applies when omitted." if ep.async_default is None else f"Defaults to {json.dumps(ep.async_default)}."
        lines.append(f"  /** Submit asynchronously and poll. {default_note} */")
        lines.append("  async?: boolean;")
        lines.append("  /** Wait for completion before returning the handle. */")
        lines.append("  wait?: boolean;")
        lines.append("  pollInterval?: number;")
        lines.append("  maxWait?: number;")
    if ep.accepts_callback:
        lines.append("  callbackUrl?: string;")
    lines.append("  /** Any parameter added upstream before the SDK is regenerated. */")
    lines.append("  [key: string]: unknown;")
    lines.append("}")
    return name, "\n".join(lines)


def _body(ep, indent: str = "    ") -> list[str]:
    out = [f"{indent}const body: Record<string, unknown> = {{}};"]
    for p in sorted(ep.body_params, key=lambda p: not p.required):
        prop = camel(p.name)
        if p.required:
            out.append(f"{indent}body[{json.dumps(p.name)}] = options.{prop};")
            continue
        default = p.default()
        if default is None:
            out.append(f"{indent}if (options.{prop} !== undefined) body[{json.dumps(p.name)}] = options.{prop};")
        else:
            out.append(
                f"{indent}body[{json.dumps(p.name)}] = options.{prop} ?? {_ts_literal(default)};"
            )
    known = {camel(p.name) for p in ep.callable_params} | {
        "async", "wait", "pollInterval", "maxWait", "callbackUrl"
    }
    out.append(f"{indent}for (const [key, value] of Object.entries(options)) {{")
    out.append(f"{indent}  if (!{json.dumps(sorted(known))}.includes(key) && value !== undefined) {{")
    out.append(f"{indent}    body[key] = value;")
    out.append(f"{indent}  }}")
    out.append(f"{indent}}}")
    for p in ep.body_params:
        if p.type == "array" and p.schema.get("items", {}).get("type") == "string" and p.schema.get("minItems") == p.schema.get("maxItems") == 1:
            out.append(f'{indent}if ((body["{p.name}"] as string[]).length !== 1) {{')
            out.append(f'{indent}  throw new Error("{p.name} must contain exactly one item");')
            out.append(f"{indent}}}")
    if ep.fixed_action:
        out.append(f'{indent}body.action = {json.dumps(ep.fixed_action)};')
    if ep.accepts_callback:
        out.append(f"{indent}if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;")
    return out


def _method(svc: Service, ep) -> str:
    options_name, _ = _options_interface(svc, ep)
    tasks = svc.tasks_path or f"/{svc.alias}/tasks"
    doc = ep.summary or f"Call {ep.path}."

    lines = [f"  /** {doc} */"]
    required_any = any(p.required for p in ep.callable_params)
    arg = f"options: {options_name}" if required_any else f"options: {options_name} = {{}}"
    method = camel(ep.method) if ep.fixed_action is not None else ep.method
    result_type = ep.result_type or "Record<string, unknown>"
    if ep.pollable:
        lines.append(f"  async {method}({arg}): Promise<TaskHandle> {{")
    else:
        lines.append(f"  async {method}({arg}): Promise<{result_type}> {{")
    if ep.requires_idempotency_key:
        lines.extend([
            "    if (typeof options?.idempotencyKey !== 'string' || !options.idempotencyKey.trim()) {",
            '      throw new Error("Idempotency-Key must be supplied for this operation");',
            "    }",
        ])
    lines.extend(_body(ep))
    header_entries = ", ".join(
        f"{json.dumps(p.name)}: options.{camel(p.name)}" for p in ep.header_params
    )
    if len(ep.header_params) == 1:
        header = ep.header_params[0]
        prop = camel(header.name)
        headers = f", headers: options.{prop} !== undefined ? {{{json.dumps(header.name)}: options.{prop}}} : {{}}"
    elif header_entries:
        headers = f", headers: {{{header_entries}}}"
    else:
        headers = ""

    if ep.pollable:
        if ep.async_default is None:
            lines.append("    if (options.async !== undefined) body.async = options.async;")
        else:
            lines.append(f"    body.async = options.async ?? {json.dumps(ep.async_default)};")
        lines.append(
            f"    const result = (await this.transport.request('POST', {json.dumps(ep.path)}, {{ json: body{headers} }})) as Record<string, unknown>;"
        )
        lines.append(
            f"    const handle = new TaskHandle(taskId(result), {json.dumps(tasks)}, this.transport, result);"
        )
        lines.append("    if (options.wait) {")
        lines.append(
            "      await handle.wait({ pollInterval: options.pollInterval, maxWait: options.maxWait });"
        )
        lines.append("    }")
        lines.append("    return handle;")
    else:
        lines.append(
            f"    return (await this.transport.request('POST', {json.dumps(ep.path)}, {{ json: body{headers} }})) as {result_type};"
        )
    lines.append("  }")
    return "\n".join(lines)


def render(svc: Service) -> str:
    pollable = any(ep.pollable for ep in svc.endpoints)
    task_import = "import { TaskHandle } from '../../runtime/tasks';\n" if pollable else ""
    out = [HEADER.format(title=f"{svc.class_name} ({svc.alias})", task_import=task_import)]
    if any(ep.result_type for ep in svc.endpoints):
        out.append("import type { AcemusicAssetList, AcemusicAssetResult } from '../acemusic-assets';")
    out.append("")
    if pollable:
        out.append("function taskId(result: Record<string, unknown>): string {")
        out.append("  if (typeof result?.task_id === 'string') return result.task_id;")
        out.append("  const data = result?.data as Record<string, unknown> | undefined;")
        out.append("  if (data && typeof data.task_id === 'string') return data.task_id;")
        out.append("  return typeof result?.id === 'string' ? result.id : '';")
        out.append("}")
        out.append("")

    for ep in svc.endpoints:
        _, block = _options_interface(svc, ep)
        out.append(block)
        out.append("")

    out.append(f"/** {svc.alias} client. */")
    out.append(f"export class {svc.class_name} {{")
    out.append("  constructor(private transport: Transport) {}")
    out.append("")
    for ep in svc.endpoints:
        out.append(_method(svc, ep))
        out.append("")
    out.append("}")
    return "\n".join(out).rstrip() + "\n"


def write_all(services: list[Service], root: Path) -> list[Path]:
    written = []
    target = root / "resources" / "providers"
    target.mkdir(parents=True, exist_ok=True)
    for svc in services:
        path = target / f"{svc.py_module.replace('_', '-')}.ts"
        path.write_text(render(svc))
        written.append(path)

    index = ["/** Provider-axis clients, generated from the platform OpenAPI specs. */", ""]
    for svc in services:
        module = svc.py_module.replace("_", "-")
        index.append(f"export {{ {svc.class_name} }} from './{module}';")
    index.append("")
    index.append("import { Transport } from '../../runtime/transport';")
    for svc in services:
        module = svc.py_module.replace("_", "-")
        index.append(f"import {{ {svc.class_name} }} from './{module}';")
    index.append("")
    index.append("/** Bind every generated provider client onto `client`. */")
    index.append("export function attachProviders(client: Record<string, unknown>, transport: Transport): void {")
    for svc in services:
        index.append(f"  client.{svc.attr.replace('_', '')} = new {svc.class_name}(transport);")
    index.append("}")
    path = target / "index.ts"
    path.write_text("\n".join(index) + "\n")
    written.append(path)
    return written
