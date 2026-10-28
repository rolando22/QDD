#!/usr/bin/env python3
"""Check review-loop evidence against current local candidates; not a QA certificate."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess


def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args])


def candidates(repositories, base_ref, repository_bases=None):
    result = []
    for identity, repo in sorted(repositories.items()):
        root = Path(git(repo, 'rev-parse', '--show-toplevel').decode().strip())
        names = git(root, 'ls-files', '-z', '--cached', '--others', '--exclude-standard')
        digest = hashlib.sha256()
        for name in sorted(set(names.split(b'\0')) - {b''}):
            path = root / os.fsdecode(name)
            try:
                mode = path.lstat().st_mode
            except FileNotFoundError:
                continue
            digest.update(name + b'\0' + str(mode).encode() + b'\0')
            if path.is_symlink():
                digest.update(os.fsencode(os.readlink(path)))
            elif path.is_file():
                digest.update(path.read_bytes())
            digest.update(b'\0')
        target = (repository_bases or {}).get(identity, base_ref)
        result.append({
            'repository': identity,
            'base_sha': git(root, 'rev-parse', target + '^{commit}').decode().strip(),
            'content_sha256': digest.hexdigest(),
        })
    return result


def artifact(record_dir, value, label, errors):
    if not isinstance(value, dict) or not isinstance(value.get('path'), str):
        errors.append(label + ': missing artifact')
        return
    path = record_dir / value['path']
    try:
        content = path.read_bytes()
        if not content.strip() or hashlib.sha256(content).hexdigest() != value.get('sha256'):
            errors.append(label + ': empty or changed artifact')
    except OSError:
        errors.append(label + ': artifact unavailable')


def check(record, current, record_dir):
    errors = []
    if record.get('schema_version') != 1:
        errors.append('Unsupported schema_version')
    implementer, reviewer = record.get('implementer_id'), record.get('reviewer_id')
    if not isinstance(implementer, str) or not implementer.strip():
        errors.append('Missing implementer identity')
    if not isinstance(reviewer, str) or not reviewer.strip() or (isinstance(implementer, str) and reviewer.strip() == implementer.strip()):
        errors.append('A distinct reviewer identity is required')
    if record.get('reviewed_candidate') != current:
        errors.append('Review does not cover the current complete candidate')
    if record.get('review_verdict') != 'APPROVED':
        errors.append('Independent review has not approved the candidate')
    artifact(record_dir, record.get('review_report'), 'Review', errors)
    contract_changed = record.get('contract_changed')
    origins = record.get('contract_origins')
    if not isinstance(contract_changed, bool) or not isinstance(origins, list):
        errors.append('Declare contract_changed and contract_origins explicitly')
    elif contract_changed:
        if not origins:
            errors.append('Changed contracts require producer-origin evidence')
        for origin in origins:
            if not isinstance(origin, dict):
                errors.append('Invalid contract origin')
                continue
            for key in ['value', 'producer', 'meaning']:
                if not isinstance(origin.get(key), str) or not origin[key].strip():
                    errors.append('Contract origin needs ' + key)
            artifact(record_dir, origin.get('source'), 'Producer source', errors)
            artifact(record_dir, origin.get('consumer'), 'Consumer source', errors)
    findings = record.get('findings')
    reviewed = record.get('reviewed_finding_ids')
    if not isinstance(findings, list) or not isinstance(reviewed, list):
        errors.append('Explicit findings and reviewed_finding_ids lists are required')
        findings, reviewed = [], []
    identities = set()
    for finding in findings:
        if not isinstance(finding, dict):
            errors.append('Invalid finding record')
            continue
        identity = finding.get('id')
        if not isinstance(identity, str) or not identity.strip() or identity in identities:
            errors.append('Findings need unique nonempty IDs')
        else:
            identities.add(identity)
        if not isinstance(finding.get('blocking'), bool):
            errors.append(str(identity) + ': blocking must be explicit')
            continue
        if not finding['blocking']:
            continue
        if identity not in reviewed:
            errors.append(str(identity) + ': missing independent disposition after correction')
        if finding.get('status') == 'FIXED':
            for key, expected in [('before', 'FAIL'), ('after', 'PASS'), ('regression', 'PASS')]:
                proof = finding.get(key)
                if not isinstance(proof, dict) or proof.get('status') != expected:
                    errors.append(str(identity) + ': missing ' + key + ' result ' + expected)
                artifact(record_dir, proof, str(identity) + ' ' + key, errors)
        elif finding.get('status') == 'DISMISSED':
            artifact(record_dir, finding.get('rationale'), str(identity) + ' disposition', errors)
        else:
            errors.append(str(identity) + ': blocking finding remains open')
    if set(reviewed) - identities:
        errors.append('Reviewed IDs refer to missing findings')
    validation = record.get('validation', {})
    if not isinstance(validation, dict):
        validation = {}
    if validation.get('candidate') != current or validation.get('status') != 'PASSED':
        errors.append('Final validation must pass on the current complete candidate')
    artifact(record_dir, validation.get('report'), 'Final validation', errors)
    return {'status': 'BLOCKED' if errors else 'REVIEW_LOOP_ACCOUNTED', 'errors': errors,
            'scope': 'Evidence completeness and freshness only; not reviewer authenticity, semantic truth, CI or QA PASS'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['snapshot', 'check'])
    parser.add_argument('--repo', action='append', required=True, help='Stable component ID=local path')
    parser.add_argument('--base-ref', default='origin/main')
    parser.add_argument('--repo-base', action='append', default=[], help='Component ID=target ref override')
    parser.add_argument('--record', type=Path)
    args = parser.parse_args()
    try:
        repositories = {}
        for value in args.repo:
            identity, path = value.split('=', 1)
            if not identity.strip() or not path or identity in repositories:
                raise ValueError('Use distinct component IDs and nonempty paths')
            repositories[identity] = Path(path).resolve()
        repository_bases = {}
        for value in args.repo_base:
            identity, ref = value.split('=', 1)
            if identity not in repositories or not ref or identity in repository_bases:
                raise ValueError('Use distinct existing component IDs and nonempty target refs')
            repository_bases[identity] = ref
        current = candidates(repositories, args.base_ref, repository_bases)
        if args.command == 'snapshot':
            print(json.dumps(current, indent=2))
            return 0
        if not args.record:
            raise ValueError('check requires --record')
        record = json.loads(args.record.read_text(encoding='utf-8'))
        if not isinstance(record, dict):
            raise ValueError('Expected a review-loop JSON object')
        result = check(record, current, args.record.resolve().parent)
        print(json.dumps(result, indent=2))
        return 0 if result['status'] == 'REVIEW_LOOP_ACCOUNTED' else 1
    except (ValueError, TypeError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(2, f'ERROR: {error}\n')


if __name__ == '__main__':
    raise SystemExit(main())
