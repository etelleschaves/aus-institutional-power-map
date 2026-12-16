"""Read-only approval and preservation gate for the approved local implementation."""
from __future__ import annotations
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = HERE.parent / 'identity-review.2026-10-07'
REVIEW_SEAL = 'ac118f0dbe61107c9bc5b78cc154a8675f1a034beeb3c9d3bf3e328c14270949'
INSTRUCTION = 'These are excellent recommendations. Approved. You can now implement them'


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def exact(a, b):
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def safe_path(value):
    result = (ROOT / value).resolve()
    if not result.is_relative_to(ROOT):
        raise ValueError('out-of-repository reference')
    return result


def validate_approval(value=None):
    errors = []
    try:
        a = read(HERE / 'approval.json') if value is None else value
        expected = {
            'version': '0.1.0', 'recorded_on': '2026-10-07', 'recorded_at': None,
            'date_precision': 'day',
            'actor': {'kind': 'user', 'reviewer_codename': None, 'human_reviewer_impersonated': False},
            'user_instruction': INSTRUCTION,
            'approved_review': {'path': str((REVIEW / 'decisions.json').relative_to(ROOT)), 'sha256': REVIEW_SEAL},
            'scope': 'model_and_bounded_local_implementation',
            'decisions': [{'proposal_id': f'b16-ip-{i+1:02d}', 'review_pointer': f'/decisions/{i}',
                           'decision': 'approved', 'includes_recorded_refinements': True} for i in range(5)],
            'boundaries': {'individual_identity_cases_approved': 0, 'holders_authorized': False,
                           'canonical_import_authorized': False, 'existing_snapshots_rewrite_authorized': False,
                           'outreach': 'prohibited', 'mcp_deployment_authorized': False},
        }
        if set(a) != set(expected) | {'interpretation'}:
            errors.append('approval:unexpected-fields')
        for key, value in expected.items():
            if not exact(a.get(key), value):
                errors.append('approval:' + key)
        if not isinstance(a.get('interpretation'), str) or not a['interpretation'].strip():
            errors.append('approval:interpretation-required')
        if sha(REVIEW / 'decisions.json') != REVIEW_SEAL:
            errors.append('approval:review-hash')
        old = read(REVIEW / 'decisions.json')['decisions']
        if any(d['user_decision'] != 'pending' or d['implementation_status'] != 'not_applied' for d in old):
            errors.append('approval:frozen-review-rewritten')
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append('approval:input:' + str(exc))
    return errors


def validate_preservation(baseline=None):
    errors, counts = [], {'receipts': 0, 'package_files': 0, 'canonical_files': 0}
    try:
        b = read(HERE / 'preservation-baseline.json') if baseline is None else baseline
        expected = read(REVIEW / 'preservation-baseline.json')['receipts']
        expected = expected + [{'path': str((REVIEW / 'verification.json').relative_to(ROOT)),
            'sha256': '3954f519a0baca582d38604defc41c894a2b79803fd41ed8bc952da99927d80c',
            'files_checked': 8, 'failures': []}]
        if not exact(b['receipts'], expected):
            errors.append('preservation:receipt-set')
        for item in b['receipts']:
            path = safe_path(item['path'])
            if sha(path) != item['sha256']:
                errors.append('preservation:receipt:' + item['path'])
                continue
            counts['receipts'] += 1
            files = [r for r in read(path)['files'] if safe_path(r['path']).parent == path.parent]
            if len(files) != item['files_checked']:
                errors.append('preservation:receipt-file-count:' + item['path'])
            for row in files:
                if sha(safe_path(row['path'])) != row['sha256']:
                    errors.append('preservation:file:' + row['path'])
                counts['package_files'] += 1
        canonical = read(REVIEW / 'preservation-baseline.json')['canonical_files']
        if not exact(b['canonical_files'], canonical):
            errors.append('preservation:canonical-set')
        for row in canonical:
            if sha(safe_path(row['path'])) != row['sha256']:
                errors.append('preservation:canonical:' + row['path'])
            counts['canonical_files'] += 1
        if counts != {'receipts': 19, 'package_files': 299, 'canonical_files': 5} or b['recorded_package_files'] != 299:
            errors.append('preservation:counts')
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append('preservation:input:' + str(exc))
    return {'ok': not errors, 'errors': errors, 'counts': counts}


def validate():
    errors = validate_approval()
    preservation = validate_preservation()
    errors += preservation['errors']
    try:
        models = module('approved_identity_models', HERE / 'validate_models.py').validate_package()
        if models['status'] != 'passed': errors.append('models:not-passed')
    except Exception as exc:
        models = {'status': 'failed', 'error': str(exc)}
        errors.append('models:' + str(exc))
    return {'ok': not errors, 'errors': errors, 'preservation': preservation, 'models': models,
            'limits': 'Local implementation validation; not source truth, individual identity approval or canonical apply.'}


if __name__ == '__main__':
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(not result['ok'])
