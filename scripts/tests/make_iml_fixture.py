"""Limited offline expression evaluation; this is not the Make IML runtime."""

import json
import subprocess

EVALUATOR = r"""
const vm = require('node:vm');
let input = '';
process.stdin.on('data', chunk => input += chunk);
process.stdin.on('end', () => {
  const { communication, body, taskId, parameters } = JSON.parse(input);
  const get = (value, path) => path.split('.').reduce((v, key) =>
    v?.[Array.isArray(v) && /^\d+$/.test(key) ? Number(key) - 1 : key], value);
  const context = {
    body, parameters: parameters ?? { task_id: taskId }, temp: {}, emptyarray: [],
    add: (values, ...items) => [...values, ...items],
    pick: (obj, ...keys) => Object.fromEntries(keys.filter(k => k in obj).map(k => [k, obj[k]])),
    omit: (obj, ...keys) => Object.fromEntries(Object.entries(obj).filter(([k]) => !keys.includes(k))),
    get, keys: value => Object.keys(value ?? {}),
    ifempty: (v, fallback) => v === undefined || v === null || v === '' ? fallback : v,
    choose: (condition, yes, no) => condition ? yes : no,
    length: value => value?.length ?? 0,
    contains: (values, value) => values.includes(value),
  };
  const evaluate = text => typeof text !== 'string' || !text.startsWith('{{')
    ? text : vm.runInNewContext(text.slice(2, -2).replace(/\bif\(/g, 'choose('), context);
  if (parameters) {
    const request = {};
    for (const [key, value] of Object.entries(communication.body)) {
      if (key === '{{...}}') Object.assign(request, evaluate(value));
      else request[key] = evaluate(value);
    }
    process.stdout.write(JSON.stringify(request)); return;
  }
  if (!evaluate(communication.response.valid.condition)) {
    process.stdout.write(JSON.stringify({ rejected: true })); return;
  }
  for (const [key, expression] of Object.entries(communication.response.temp))
    context.temp[key] = evaluate(expression);
  process.stdout.write(JSON.stringify(Object.fromEntries(
    Object.entries(communication.response.output).map(([key, expr]) => [key, evaluate(expr)]))));
});
"""


def evaluate_task(communication, body, task_id="same-task"):
    return _evaluate(communication, body=body, taskId=task_id)


def evaluate_request_body(communication, parameters):
    return _evaluate(communication, parameters=parameters)


def _evaluate(communication, **context):
    result = subprocess.run(
        ["node", "-e", EVALUATOR],
        input=json.dumps({"communication": communication, **context}),
        text=True,
        capture_output=True,
        check=True,
    )
    return json.loads(result.stdout)
