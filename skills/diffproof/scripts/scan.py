#!/usr/bin/env python3
"""Read-only Git change inventory. No network, no project code execution."""
import argparse
import json
import re
import subprocess
from pathlib import Path, PurePosixPath


def git(root, *args):
    p = subprocess.run(['git', '-C', str(root), *args], stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, check=False)
    if p.returncode:
        raise RuntimeError(p.stderr.decode('utf-8', 'replace').strip() or 'Git failed')
    return p.stdout


def parse_status(raw):
    parts = raw.decode('utf-8', 'surrogateescape').split('\0')
    rows = []
    i = 0
    while i < len(parts) and parts[i]:
        status, path = parts[i][:2], parts[i][3:]
        i += 1
        old = None
        if 'R' in status or 'C' in status:
            if i >= len(parts) or not parts[i]:
                raise ValueError('Incomplete rename record')
            old = parts[i]
            i += 1
        rows.append((status, path, old))
    return rows


def classify(path):
    p = PurePosixPath(path.lower())
    name, suffix = p.name, p.suffix
    words = set(re.split(r'[^a-z0-9]+', str(p)))
    tags = set()
    if words & {'auth', 'authentication', 'authorization', 'oauth', 'jwt', 'session', 'permissions', 'security', 'secrets', 'credential', 'credentials', 'login', 'password'} or name.startswith('.env'):
        tags.add('security-sensitive')
    if words & {'migration', 'migrations', 'schema', 'database', 'db'} or suffix == '.sql':
        tags.add('data-schema')
    if name in {'package.json','package-lock.json','pnpm-lock.yaml','yarn.lock','pyproject.toml','poetry.lock','uv.lock','go.mod','go.sum','cargo.toml','cargo.lock','requirements.txt','gemfile','gemfile.lock','composer.json','composer.lock'} or name.startswith('requirements-'):
        tags.add('dependencies')
    if '.github/workflows/' in str(p) or name.startswith('dockerfile') or name in {'compose.yaml','docker-compose.yml','makefile','.gitlab-ci.yml'}:
        tags.add('build-deploy')
    if suffix in {'.yaml','.yml','.toml','.ini','.cfg','.json'} or name.startswith('.env'):
        tags.add('configuration')
    if words & {'test','tests','spec','specs','__tests__'} or name.startswith('test_') or '.test.' in name or '.spec.' in name or name.endswith('_test.go'):
        tags.add('test')
    if suffix in {'.md','.rst','.adoc'}:
        tags.add('documentation')
    if not tags:
        tags.add('other')
    return sorted(tags)


CHECKS = {
    'security-sensitive': 'Inspect trust boundaries, secret handling, and negative authorization cases.',
    'data-schema': 'Check migration compatibility, data preservation, and rollback assumptions in a disposable database.',
    'dependencies': 'Check manifest/lock consistency and inspect dependency changes before installing anything.',
    'build-deploy': 'Review CI/build changes; validate locally or in an approved isolated environment.',
    'configuration': 'Validate configuration syntax, defaults, and missing-value behavior.',
    'test': 'Inspect assertion quality and run targeted tests using trusted project commands.',
    'documentation': 'Verify changed examples and documented behavior against implementation.',
    'other': 'Inspect the diff and identify targeted regression tests.',
}


def inventory(root):
    root = Path(root).resolve()
    top = Path(git(root, 'rev-parse', '--show-toplevel').decode('utf-8', 'surrogateescape').rstrip('\n'))
    raw = git(top, '--no-optional-locks', 'status', '--porcelain=v1', '-z', '--untracked-files=all', '--ignore-submodules=none')
    files = []
    for status, path, old in parse_status(raw):
        tags = sorted(set(classify(path)) | (set(classify(old)) if old else set()))
        item = {'path': path, 'status': status, 'tags': tags}
        if old is not None:
            item['previous_path'] = old
        files.append(item)
    files.sort(key=lambda r: (r['path'], r['status']))
    tags = sorted({tag for f in files for tag in f['tags']})
    return {'schema_version': 1, 'scope': 'working tree and index (not committed branch differences)',
            'changed_files': len(files), 'files': files,
            'suggested_checks': [{'tag': t, 'suggestion': CHECKS[t]} for t in tags],
            'verification': 'not_run', 'limitations': ['Filename heuristics only; inspect actual diff and repository instructions.',
             'Ignored files are excluded. Submodules require separate inspection.',
             'No tests, security audit, or dependency analysis are executed by this scanner.']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', default='.', help='Path within a Git working tree')
    args = parser.parse_args()
    try:
        print(json.dumps(inventory(args.repo), ensure_ascii=True, indent=2))
    except (OSError, RuntimeError, ValueError) as e:
        parser.exit(2, f'diffproof: {e}\n')


if __name__ == '__main__':
    main()
