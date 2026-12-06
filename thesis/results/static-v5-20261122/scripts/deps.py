"""Dependency counts, same definitions as campaign-20261024-2129/04-static/dependency-counts.json. usage: deps.py <trees dir>"""
import json, re, sys
T = sys.argv[1]; out = {}
for v in ('v3', 'v5'):
    a = f'{T}/a-{v}'; b = f'{T}/b-{v}'
    p = json.load(open(f'{a}/frontend/package.json')); lock = json.load(open(f'{a}/frontend/package-lock.json'))
    out[f'A-{v}'] = {'nuget_central_package_versions': len(re.findall(r'<PackageVersion ', open(f'{a}/backend/Directory.Packages.props').read())),
                     'npm_direct': {'dependencies': len(p.get('dependencies', {})), 'devDependencies': len(p.get('devDependencies', {}))},
                     'npm_lockfile_packages': len([k for k in lock['packages'] if k])}   # non-root keys of lockfileVersion 3
    direct = indirect = 0; inreq = False
    for line in open(f'{b}/go.mod'):
        s = line.strip()
        if s.startswith('require ('): inreq = True; continue
        if inreq and s == ')': inreq = False; continue
        if inreq or s.startswith('require '):
            body = s[8:] if s.startswith('require ') else s
            if not body or body.startswith('//'): continue
            if '// indirect' in body: indirect += 1
            else: direct += 1
    pb = json.load(open(f'{b}/package.json')); bl = open(f'{b}/bun.lock').read()
    out[f'B-{v}'] = {'go_modules': {'direct': direct, 'indirect': indirect},
                     'bun_direct': {'dependencies': len(pb.get('dependencies', {})), 'devDependencies': len(pb.get('devDependencies', {}))},
                     'bun_lock_packages': len(re.findall(r'^\s{4}"[^"]+": \[', bl[bl.find('"packages": {'):], re.M))}
print(json.dumps(out, indent=1))
