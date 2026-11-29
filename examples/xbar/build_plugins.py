import argparse
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PRODUCTS = {
    'ace-music-task.5m.py': {
        'title': 'ACE Music', 'description': 'Follow an existing ACE Music task and play completed tracks.',
        'image': 'https://cdn.acedata.cloud/acemusic-icon-52deddfc87b9.png',
        'guide': 'https://docs.acedata.cloud/en/mcp/acemusic', 'keychain': 'ACE Music xbar',
        'operation': 'submit', 'submit': '/acemusic/audios', 'lookup': '/acemusic/tasks',
    },
    'suno-task.5m.py': {
        'title': 'Suno', 'description': 'Follow an existing Suno task and play completed tracks.',
        'image': 'https://cdn.acedata.cloud/l3ffw7.jpg',
        'guide': 'https://docs.acedata.cloud/en/mcp/suno', 'keychain': 'Suno xbar',
        'operation': 'submit', 'submit': '/suno/audios', 'lookup': '/suno/tasks',
    },
    'ace-google-search.5m.py': {
        'title': 'Google Search', 'description': 'Run a Google Search from the xbar menu when you choose.',
        'image': 'https://cdn.acedata.cloud/27e11e555d.png',
        'guide': 'https://docs.acedata.cloud/en/mcp/serp', 'keychain': 'Google Search xbar',
        'operation': 'search', 'submit': '/serp/google',
    },
}


def render(spec: dict, runtime: str) -> str:
    metadata = {
        'title': spec['title'], 'version': 'v1.0', 'author': 'Ace Data Cloud', 'author.github': 'acedatacloud-dev',
        'desc': spec['description'], 'image': spec['image'], 'dependencies': 'python3', 'abouturl': spec['guide'],
    }
    fields = [f'# <xbar.{key}>{value}</xbar.{key}>' for key, value in metadata.items()]
    if spec['operation'] == 'search':
        fields.append('# <xbar.var>string(VAR_QUERY=""): Query for an explicit Google Search from the menu.</xbar.var>')
    else:
        fields.extend([
            '# <xbar.var>string(VAR_TASK_ID=""): Original task ID. Clear it to stop polling.</xbar.var>',
            '# <xbar.var>string(VAR_PROMPT=""): Prompt for an optional explicit generation.</xbar.var>',
            '# <xbar.var>string(VAR_MODEL=""): Public model ID for an optional explicit generation.</xbar.var>',
        ])
    return '#!/usr/bin/env python3\n' + '\n'.join(fields) + f'\n\nPRODUCT = {spec!r}\n\n' + runtime


def main() -> None:
    parser = argparse.ArgumentParser(description='Build the standalone executable xbar scripts.')
    parser.add_argument('--check', action='store_true')
    check = parser.parse_args().check
    runtime = (ROOT / 'runtime.py').read_text()
    for name, spec in PRODUCTS.items():
        path = ROOT / 'plugins' / name
        expected = render(spec, runtime)
        if check:
            if path.read_text() != expected:
                raise SystemExit(f'Stale generated plugin: {name}')
        else:
            path.write_text(expected)
            path.chmod(0o755)


if __name__ == '__main__':
    main()
