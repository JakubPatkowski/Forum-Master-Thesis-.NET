import json,sys,collections
def summ(p):
    d=json.load(open(p)); v=[];sec=0;mis=[]
    for r in d.get('Results') or []:
        for x in r.get('Vulnerabilities') or []: v.append((x['Severity'],x['PkgName'],x.get('InstalledVersion'),x.get('FixedVersion'),x['VulnerabilityID'],r['Target']))
        sec+=len(r.get('Secrets') or [])
        for m in r.get('Misconfigurations') or []:
            if m.get('Status','FAIL')=='FAIL': mis.append(f"{m['Severity']} {m['ID']} {m['Title']} ({r['Target']})")
    return {'vulns_total':len(v),'vulns_by_severity':dict(collections.Counter(s for s,*_ in v)),
            'vulns':[f"{s} {n}@{i} fix {f} {cve} [{t}]" for s,n,i,f,cve,t in v],'secrets':sec,
            'misconfig_total':len(mis),'misconfig':sorted(mis),'created':d.get('CreatedAt'),
            'targets':sorted({r['Target']+' ('+r.get('Type','')+')' for r in d.get('Results') or [] if r.get('Class')=='lang-pkgs'})}
out={}
for p in sys.argv[1:]:
    out[p.split('/')[-1]]=summ(p)
print(json.dumps(out,indent=1))
