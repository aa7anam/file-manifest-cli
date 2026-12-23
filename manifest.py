"""Create and verify offline SHA-256 file manifests."""
import argparse
import hashlib
import json
from pathlib import Path
import sys


def scan(root: Path) -> dict[str, str]:
    if not root.is_dir():
        raise ValueError(f"Not a directory: {root}")
    result = {}
    def visit(directory: Path) -> None:
        for path in sorted(directory.iterdir()):
            if path.is_symlink():
                continue
            if path.is_dir():
                visit(path)
            elif path.is_file():
                digest = hashlib.sha256()
                with path.open('rb') as stream:
                    for chunk in iter(lambda: stream.read(1024 * 1024), b''):
                        digest.update(chunk)
                result[path.relative_to(root).as_posix()] = digest.hexdigest()
    visit(root)
    return result


def compare(expected: dict[str, str], actual: dict[str, str]) -> list[str]:
    return [f'{"missing" if key not in actual else "unexpected" if key not in expected else "changed"}: {key}'
            for key in sorted(expected.keys() | actual.keys())
            if expected.get(key) != actual.get(key)]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('create').add_argument('directory', type=Path)
    verify = commands.add_parser('verify')
    verify.add_argument('directory', type=Path)
    verify.add_argument('manifest', type=Path)
    args = parser.parse_args()
    try:
        actual = scan(args.directory)
        if args.command == 'create':
            print(json.dumps(actual, indent=2, ensure_ascii=True))
            return 0
        expected = json.loads(args.manifest.read_text(encoding='utf-8-sig'))
        if not isinstance(expected, dict) or not all(isinstance(k, str) and isinstance(v, str) and len(v) == 64 and all(c in '0123456789abcdef' for c in v) for k, v in expected.items()):
            raise ValueError('Invalid manifest format')
        differences = compare(expected, actual)
        print('\n'.join(differences) if differences else 'All files match.')
        return int(bool(differences))
    except (OSError, ValueError) as error:
        print(f'Error: {error}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
