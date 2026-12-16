"""Read-only full gate for the P1-P9 review application and batch eighteen.

Historical statuses are preserved. The appended ledger records claim-scoped
acceptance, not permanent identity, currentness or canonical approval.
"""
import argparse
import copy
import hashlib
import importlib.util
import json
from collections import Counter
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
AREA = HERE.parent
PARENT = AREA / 'population-batch-17.2026-10-07'
REVIEW = AREA / 'review-application.2026-10-07'
SCHEMA_PATH = AREA / 'population-batch-16.2026-10-07/schema.json'
CORE = AREA / 'spine.v0.1.0'
APPROVAL_SHA = '4a9198cc3b57766922a0b3b415df638cb812364f4876e6452a34f7519ea79309'
BASELINE_SHA = 'c6189ead0ae435a76b08a8951132d2d947c7f0cb59d75df98acfbce766ecdbc1'
ADDITIONS_SHA = '1031c47213ae11fc28e18b9bc5d3912b8740940e8432e39bc76b72d60110f45a'
PARENT_SHA = 'a91752ef22d47d49c59bc6215e6fc7f87695cf6573b4a242189864a20ec737b1'
TARGETS = [('P3a','b17-st-012','gpo-0630','Shadow Minister for Environment'),
           ('P3b','b17-st-064','gpo-0631','Shadow Special Minister of State'),
           ('P3c','b17-st-076','gpo-0632','Shadow Minister for Urban Infrastructure and Cities'),
           ('P3d','b17-st-077','gpo-0633','Shadow Minister for Brisbane 2032 Olympic and Paralympic Games')]
HOLDS = ['b17-st-035','b17-st-058','b17-st-059','b17-st-081']
REVIEW_FILES = ('approval.json','recommendations.json','preservation-baseline.json','review-ledger.json',
    'validate_reviews.py','continuity-schema.v0.2.0.json','continuity-proposals.v0.2.0.json','validate_continuity.py')
PARENT_FILES = ('catalog.json','verification.json','batch-manifest.json','validate_batch.py',
    'shadow-research.json','shadow-overlay.json','house-contexts.json','house-research.json')


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def exact(a,b):
    return json.dumps(a,sort_keys=True)==json.dumps(b,sort_keys=True)


def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
    return value


def safe(value):
    p=(ROOT/value).resolve()
    if not p.is_relative_to(ROOT):raise ValueError('out-of-repository path')
    return p


def preservation():
    errors=[];counts={'receipts':0,'package_files':0,'canonical_files':0}
    try:
        if sha(REVIEW/'preservation-baseline.json')!=BASELINE_SHA:
            return {'ok':False,'errors':['preservation:baseline-changed'],'counts':counts}
        base=read(REVIEW/'preservation-baseline.json')
        for record in base['receipts']:
            p=safe(record['path'])
            if sha(p)!=record['sha256']:
                errors.append('receipt:'+record['path']);continue
            counts['receipts']+=1
            entries=[r for r in read(p)['files'] if safe(r['path']).parent==p.parent]
            if len(entries)!=record['files_checked']:errors.append('receipt:file-count')
            for r in entries:
                if sha(safe(r['path']))!=r['sha256']:errors.append('historical:'+r['path'])
                counts['package_files']+=1
        for r in base['canonical_files']:
            if sha(safe(r['path']))!=r['sha256']:errors.append('canonical:'+r['path'])
            counts['canonical_files']+=1
        if counts!={'receipts':21,'package_files':329,'canonical_files':5}:
            errors.append('preservation:counts')
    except (OSError,ValueError,KeyError,TypeError) as exc:
        errors.append('preservation:input:'+str(exc))
    return {'ok':not errors,'errors':errors,'counts':counts}


def validate_catalog(data=None, additions=None, check_parent=True):
    errors=[]
    try:
        c=read(HERE/'catalog.json') if data is None else data
        a=read(HERE/'shadow-additions.json') if additions is None else additions
        p=read(PARENT/'catalog.json')
        if sha(PARENT/'catalog.json')!=PARENT_SHA:errors.append('parent:hash')
        if sha(HERE/'shadow-additions.json')!=ADDITIONS_SHA:errors.append('additions:file-seal')
        if not exact(a,read(HERE/'shadow-additions.json')):errors.append('additions:loaded-object-seal')
        if sha(REVIEW/'approval.json')!=APPROVAL_SHA:errors.append('approval:seal')
        approval=read(REVIEW/'approval.json')
        if sha(REVIEW/approval['approved_recommendations']['file'])!=approval['approved_recommendations']['sha256']:
            errors.append('approval:recommendations-seal')
        schema=read(SCHEMA_PATH)
        Draft202012Validator.check_schema(schema)
        errors.extend('schema:'+str(e.message) for e in Draft202012Validator(schema,format_checker=FormatChecker()).iter_errors(c))
        if errors:return errors
        for key in p.keys()-{'positions','coverage'}:
            if not exact(c[key],p[key]):errors.append('inheritance:'+key)
        if not exact(c['positions'][:629],p['positions']):errors.append('inheritance:positions')
        if not exact(c['positions'][629:],a['positions']):errors.append('additions:positions')
        if len(c['positions'])!=633:errors.append('catalogue:633-descriptions')
        if len(c['coverage'])!=len(p['coverage']):errors.append('coverage:cell-count')
        for old,new in zip(p['coverage'],c['coverage']):
            expected=copy.deepcopy(old)
            if (old['jurisdiction_id'],old['domain'])==('AU','legislature'):
                expected['record_ids'] += [t[2] for t in TARGETS]
            if not exact(new,expected):errors.append('coverage:exact-append-only')
        research=read(PARENT/'shadow-research.json')
        by_id={r['id']:r for r in research['table_occurrences']}
        if len(a['admission_mappings'])!=4:errors.append('mapping:count')
        for index,(sub,obs,pid,title) in enumerate(TARGETS):
            row=a['positions'][index];mapping=a['admission_mappings'][index];source=by_id[obs]
            expected={'id':pid,'title':title,'body_id':'gpb-0269','jurisdiction_id':'AU',
                'role_type_ids':['shadow_minister'],'function_facets':['parliamentary'],
                'classification_status':'analyst_proposed','identity_status':'provisional',
                'canonical_entity_id':None,'current_status':'not_assessed','vacancy_status':'not_assessed',
                'capacity':None,'valid_from':None,'valid_to':None,'review_status':'unreviewed'}
            for key,value in expected.items():
                if not exact(row.get(key),value):errors.append('position:'+pid+':'+key)
            if source['title']!=title or source['disposition']!='deferred_variant':errors.append('source:approved-label')
            if row['evidence']!=[{'source_id':source['source_id'],'locator':source['locator'],'claim_scope':'existence_and_label_only'}]:
                errors.append('source:exact-evidence')
            if (mapping['subdecision'],mapping['source_observation_id'],mapping['new_position_id'],mapping['exact_title'])!=(sub,obs,pid,title):
                errors.append('mapping:approved-target')
            if mapping['variant_identity_outcome'] is not None or mapping['alias_relationship_approved'] is not False:
                errors.append('mapping:no-alias-or-identity')
        if a['continuing_holds']!=HOLDS or a['aliases_approved']!=[]:errors.append('holds:unchanged')
        if a['new_source_reads_claimed']!=0:errors.append('source:no-fresh-read-claim')
        expected=module('b18_assembler',HERE/'assemble_batch.py').build()
        if not exact(c,expected):errors.append('reproduction:catalogue')
        if errors:return errors
        if check_parent:
            parent=module('b18_parent_full_gate',PARENT/'validate_batch.py').validate_release()
            if not parent['ok']:errors += ['parent17:'+e for e in parent['errors']]
        # Generic core checks run only on a private compatibility projection;
        # actual inherited PDF provenance is validated through the real parent.
        projected=copy.deepcopy(c);projected['schema_version']='0.1.0'
        for source in projected['sources']:
            if source['access_state']=='pdf_read':source['access_state']='html_read'
        errors += module('b18_core',CORE/'validate.py').validate_catalog(projected,read(CORE/'schema.json'))
    except (OSError,ValueError,KeyError,TypeError,IndexError,StopIteration) as exc:
        errors.append('input:'+type(exc).__name__+':'+str(exc))
    return errors


def summary():
    c=read(HERE/'catalog.json')
    return {'descriptions':len(c['positions']),
        'identifiable_descriptions':sum(r['record_kind']=='identifiable_position' for r in c['positions']),
        'pools':57,'role_templates':len(c['role_types']),'contexts':len(c['bodies']),
        'sources':len(c['sources']),'sources_by_access':dict(Counter(r['access_state'] for r in c['sources'])),
        'new_descriptions':4,'new_templates':0,'new_contexts':0,'new_sources':0,
        'coverage':dict(Counter(r['status'] for r in c['coverage'])),
        'accepted_shadow_source_descriptions':46,'accepted_house_geographic_contexts':150,
        'accepted_derived_house_descriptions':150,'house_catalogue_additions':0,
        'continuing_shadow_label_holds':4,'individual_identity_cases_approved':0,'canonical_import':False}


def dependencies():
    return [SCHEMA_PATH]+[PARENT/f for f in PARENT_FILES]+[REVIEW/f for f in REVIEW_FILES]+[HERE/'shadow-additions.json']


def validate_manifest(manifest=None):
    errors=[]
    try:
        m=read(HERE/'batch-manifest.json') if manifest is None else manifest
        expected={str(p.relative_to(ROOT)) for p in dependencies()}
        actual=[r['path'] for r in m['dependencies']]
        if set(actual)!=expected or len(actual)!=len(expected):errors.append('manifest:dependency-set')
        for r in m['dependencies']:
            if sha(safe(r['path']))!=r['sha256']:errors.append('manifest:hash:'+r['path'])
        if not exact(m['counts'],summary()):errors.append('manifest:counts')
        if m['added_position_ids']!=[t[2] for t in TARGETS]:errors.append('manifest:position-ids')
        if m['continuing_holds']!=HOLDS:errors.append('manifest:holds')
    except (OSError,ValueError,KeyError,TypeError) as exc:
        errors.append('manifest:input:'+str(exc))
    return errors


def validate_release(catalog=None):
    errors=validate_catalog(catalog);results={}
    results['preservation']=preservation();errors+=results['preservation']['errors']
    for label,filename in [('reviews','validate_reviews.py'),('continuity','validate_continuity.py')]:
        try:
            result=module('b18_'+label,REVIEW/filename).validate();results[label]=result
            if result.get('ok') is not True and result.get('valid') is not True and result.get('status') not in ('pass','passed'):
                errors.append(label+':'+str(result))
        except Exception as exc:
            errors.append(label+':'+str(exc))
    errors+=validate_manifest()
    return {'ok':not errors,'errors':errors,'checks':results,'summary':summary() if not errors else None}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog',type=Path,default=HERE/'catalog.json')
    args=parser.parse_args();result=validate_release(read(args.catalog))
    print(json.dumps(result,indent=2));raise SystemExit(not result['ok'])
