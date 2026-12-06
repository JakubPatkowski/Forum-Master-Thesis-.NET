"""lizard over the cloc CORE file set (C#, TypeScript/TSX, Go) of one extracted tree.
usage: lizard_core.py <tree> <filelist> <side A|B> <out.json>"""
import sys, re, json, os, collections
import lizard
tree, flist, side, out = sys.argv[1:5]
TEST = {
 'A': re.compile(r'^backend/tests/|(^|/)e2e/|\.(test|spec)\.tsx?$|^frontend/(playwright|vitest)\.config\.ts$|^frontend/vitest\.setup\.ts$'),
 'B': re.compile(r'_test\.go$|(^|/)e2e/|\.(test|spec)\.tsx?$|\.e2e\.pw\.ts$|^playwright\.config\.ts$|^shared/test-setup\.ts$|/storetest/'),
}[side]
def lang(p):
    if p.endswith('.cs'): return 'C#'
    if p.endswith('.go'): return 'Go'
    if p.endswith('.tsx'): return 'TSX'
    if p.endswith(('.ts', '.mts', '.cts')): return 'TypeScript'
    return None
files = [l.strip() for l in open(flist) if l.strip()]
agg = collections.defaultdict(lambda: {'files':0,'nloc':0,'functions':0,'ccn_sum':0,'ccn_gt10':0,'max_ccn':0,'max_fn':''})
skipped = []
top = []
for rel in files:
    L = lang(rel)
    if L is None: skipped.append(rel); continue
    scope = 'test' if TEST.search(rel) else 'prod'
    info = lizard.analyze_file(os.path.join(tree, rel))
    for key in ((L, scope), ('ALL', scope)):
        a = agg[key]
        a['files'] += 1; a['nloc'] += info.nloc
        for f in info.function_list:
            a['functions'] += 1; a['ccn_sum'] += f.cyclomatic_complexity
            if f.cyclomatic_complexity > 10: a['ccn_gt10'] += 1
            if f.cyclomatic_complexity > a['max_ccn']:
                a['max_ccn'] = f.cyclomatic_complexity; a['max_fn'] = f'{rel}:{f.start_line} {f.name}'
    if scope == 'prod':
        for f in info.function_list: top.append((f.cyclomatic_complexity, f'{rel}:{f.start_line} {f.name}'))
def fin(a):
    a = dict(a)
    a['ccn_per_kloc'] = round(1000 * a['ccn_sum'] / a['nloc'], 1) if a['nloc'] else None
    a['share_ccn_gt10_pct'] = round(100 * a['ccn_gt10'] / a['functions'], 2) if a['functions'] else None
    a['avg_ccn'] = round(a['ccn_sum'] / a['functions'], 2) if a['functions'] else None
    return a
res = {}
langs = sorted({k[0] for k in agg})
for L in langs:
    p, t = agg.get((L,'prod')), agg.get((L,'test'))
    both = collections.Counter()
    for x in (p, t):
        if x:
            for k in ('files','nloc','functions','ccn_sum','ccn_gt10'): both[k] += x[k]
    both['max_ccn'] = max((x['max_ccn'] for x in (p, t) if x), default=0)
    res[L] = {'core_incl_tests': fin(both), 'prod_only': fin(p) if p else None, 'tests_only': fin(t) if t else None}
res['_skipped_non_lizard'] = len(skipped)
res['_top10_prod_ccn'] = sorted(top, reverse=True)[:10]
res['_lizard_version'] = lizard.version if hasattr(lizard, 'version') else None
json.dump(res, open(out, 'w'), indent=1)
