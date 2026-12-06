# Static maintainability metrics (H3) on the v5 tags, 2026-11-22

Trees: `thesis-v3-a` = `64cd5e2`, `thesis-v5-a` = `1ae3c46` (forum-dotnet); `thesis-v3-b` = `46b342c`,
`thesis-v5-b` = `cdabf42` (gomx). Each tree = `git -C <repo> archive <tag> | tar -x` (fresh-clone content) in
`trees/<side>-<ver>/`, plus a throw-away `git init` + `git add -f --pathspec-from-file=<git ls-tree -r --name-only <tag>>`
so that `cloc --vcs=git` lists exactly the tag's tracked files. Neither repository was touched.
Reference: `forum-dotnet/thesis/results/campaign-20261024-2129/04-static/` (2026-10-25).

Tools: cloc **2.10** (npm `cloc@2.10.0-cloc`, the same cached npx copy that produced the reference), trivy **0.72.0**
(vulnerability DB v2 UpdatedAt **2026-11-22 12:38:44 UTC**, downloaded 2026-11-22 14:23 UTC; check bundle
`sha256:b591e919…` = the same bundle as the reference), lizard **1.26.1** (Python 3.10.12, venv in `venv/`).

## Commands

```bash
scripts/extract-and-cloc.sh      # trees + cloc whole/core (+ per-file CSV of the core set)
#   whole: cloc --vcs=git --json .
#   A core: cloc --vcs=git --json --exclude-dir=Migrations,design-reference,src-tauri,.next,node_modules,thesis,docs,k8s,load,scripts .
#   B core: cloc --vcs=git --json --exclude-dir=db,templbook,templdesign,storyimports,static,src-tauri,loadtest,bruno,deploy,scripts,docs \
#           --not-match-f='(_templ\.go|zz_generated_.*\.go|_story\.go)$' .
python3 -I scripts/deps.py trees            # -> out/dependency-counts.json
scripts/trivy-all.sh                         # trivy fs --scanners vuln,secret,misconfig --severity HIGH,CRITICAL --ignore-unfixed
                                             #   --skip-dirs <security-scan.sh list> --format json (same flags as scripts/security-scan.sh pass 1)
python3 -I scripts/trivy_summary.py trivy/trivy-*.json   # -> trivy/trivy-summary.json
venv/bin/python -I scripts/ccn_core_set.py trees/<t> lists/lizard-<S>-<v>-core.txt <S> out/lizard-<S>-<v>.json
#   file list = the C#/TypeScript(.ts,.tsx)/Go rows of the cloc core per-file CSV
```

## Reproduction of the reference (v3)

- **B: exact.** core 298 files / 30 575 code, whole 775 / 96 044; every language row identical (blank/comment too).
  Dependencies 29 + 105 Go modules, 9 + 27 bun, 1 320 bun.lock entries: exact.
- **A: all non-Markdown rows exact; Markdown differs.** core 797 / **53 913** (reference 53 914), whole 1 471 / **192 426**
  (reference 192 594). Cause, verified: cloc reads the working tree, and at 02:58 CET the reference scan's tree held
  uncommitted edits to three tracked Markdown files (the campaign's Phase 5 doc edits started 02:55, PROGRESS.md).
  Swapping in their next committed versions (`9641bdd`) closes the gap exactly: CLAUDE.md +1 code +1 blank (core and
  whole), AB-START-HERE.md +17 code, AB-COMPARISON-v1.md +150 code +16 blank → +168 code, +17 blank. So the reference's
  "working tree clean" held for code but not for these docs. Dependencies 42 NuGet, 9 + 15 npm, 669 lockfile packages: exact.
- trivy: A v3 and B v3 re-scanned with today's DB give the same 0 secrets and the same 5 + 5 misconfigurations. The
  reference A scan also walked untracked/ignored files (load/results, the campaign folder; 23 extra targets, no findings);
  the tag trees don't contain them. New since the reference DB: B gets 1 HIGH (below).

## Table

| metric | A v3 (reproduced) | A v5 | B v3 (reproduced) | B v5 |
|---|---|---|---|---|
| cloc core: files | 797 | 812 | 298 | 440 |
| cloc core: code lines | 53 913 (ref 53 914) | **55 738** | 30 575 | **45 848** |
| core top languages | C# 23 922, TS 11 382, JSON 10 345, CSS 4 917, MD 1 940, HTML 728 | C# 25 595, TS 11 484, JSON 10 353, CSS 4 942, MD 1 951, HTML 728 | Go 18 885, TS 2 846, templ 2 646, TOML 1 393, SQL 1 163, MD 1 147 | Go 28 824, TS 6 530, templ 3 223, TOML 1 507, SQL 1 339, MD 1 252 |
| cloc whole: files | 1 471 | 3 066 | 775 | 969 |
| cloc whole: code lines | 192 426 (ref 192 594) | 545 630 | 96 044 | 113 478 |
| whole top languages | JSON 89 594, C# 30 951, SVG 21 509, MD 14 572 | JSON 387 671, SVG 45 310, C# 33 727, Text 29 274, MD 18 231 | Go 64 215, CSS 11 743, TS 4 782, templ 4 763 | Go 74 661, CSS 12 059, TS 8 970, templ 5 279 |
| backend deps | 42 NuGet versions (CPM) | 43 (+ Microsoft.Extensions.Caching.Hybrid) | 29 direct + 105 indirect | 34 direct + 108 indirect |
| frontend deps | 9 + 15 | 9 + 15 | 9 + 27 | 6 + 29 |
| lockfile packages | 669 (package-lock) | 669 | 1 320 (bun.lock) | 1 276 |
| trivy: fixable HIGH/CRITICAL vulns (DB 2026-11-22) | 0 | **0** | 1 HIGH | **1 HIGH** |
| trivy: secrets | 0 | 0 | 0 | 0 |
| trivy: HIGH misconfigurations | 5 | **5** | 5 | **6** |

B's HIGH: `golang.org/x/net v0.61.0` (go.mod), CVE-2026-78661 (x/net/html DoS on crafted HTML), fixed in 0.62.0,
published 2026-10-27 (after the reference DB). Misconfigurations: A v5 = A v3 (KSV-0014 ×3 on `k8s/gomx-bench/app-patch.yaml`,
`postgres-patch.yaml`, `k8s/rabbitmq/statefulset.yaml`; KSV-0118 ×2 on `app-patch.yaml`); B v5 = B v3 (DS-0002
`ci/e2e.Dockerfile`, KSV-0014 ×2 + KSV-0118 ×2 on the bench overlay) **+ KSV-0014 on `deploy/k8s/base/pgbouncer.yaml`**.
Reference (DB 2026-10-25): 0 / 0 / 5 / 5.

## lizard on the core file set (C#, TypeScript/TSX, Go)

Same files as the cloc core set (so Migrations, `*_templ.go`, sqlc output under `db/` are already out; `.templ`, CSS,
JSON are not measured by lizard). The cloc core set **includes tests**, so two scopes are reported: core as is, and
production only (tests removed: A `backend/tests/**`, `frontend/e2e/**`, `*.test|spec.ts(x)`, vitest/playwright config;
B `*_test.go`, `**/e2e/**`, `*.e2e.pw.ts`, `*.test.ts`, `shared/test-setup.ts`, `playwright.config.ts`, the test-only
`app/forum/shared/storetest/` package).

| v5 | scope | files | NLOC | functions | CCN sum | CCN / 1 000 NLOC | functions CCN > 10 | max CCN |
|---|---|---|---|---|---|---|---|---|
| A all | core | 711 | 36 443 | 2 917 | 5 364 | 147.2 | 37 (1.27 %) | 28 |
| A all | production | 625 | 27 782 | 2 158 | 4 394 | 158.2 | 37 (1.71 %) | 28 |
| A C# | production | 514 | 18 647 | 1 117 | 2 236 | 119.9 | 11 (0.98 %) | 17 |
| A TS | production | 40 | 2 555 | 420 | 713 | 279.1 | 5 (1.19 %) | 16 |
| A TSX | production | 71 | 6 580 | 621 | 1 445 | 219.6 | 21 (3.38 %) | 28 |
| B all | core | 307 | 35 370 | 2 734 | 8 499 | 240.3 | 89 (3.26 %) | 40 |
| B all | production | 189 | 22 307 | 1 834 | 5 257 | 235.7 | 39 (2.13 %) | 27 |
| B Go | production | 134 | 16 642 | 1 298 | 3 735 | 224.4 | 25 (1.93 %) | 20 |
| B TS | production | 55 | 5 665 | 536 | 1 522 | 268.7 | 14 (2.61 %) | 27 |

Core per language (incl. tests): A C# 25 635 NLOC / 2 933 CCN (114.4, 0.66 %), A TS 4 101 / 952 (232.1, 0.82 %),
A TSX 6 707 / 1 479 (220.5, 3.22 %); B Go 28 827 / 6 877 (238.6, 3.55 %), B TS 6 543 / 1 622 (247.9, 2.25 %).
For the record, v3 (same method): A production 27 082 NLOC / 4 284 CCN (158.2, 1.76 %); B production 14 495 / 3 368
(232.4, 1.40 %). Highest production CCN: A `ThreadPage` (`frontend/src/app/t/[id]/page.tsx`) 28; B anonymous handler in
`shared/providers/provide-shortcuts.ts` 27, Go `SendDirectMessage` 20. Raw: `out/lizard-{A,B}-{v3,v5}.json`.

## Caveats

1. A's core counts `frontend/package-lock.json` (10 096 JSON lines, unchanged v3 → v5); cloc does not recognise
   `bun.lock`, so B's lockfile is not in its core. A core without it: 43 817 (v3) / 45 642 (v5). Method quirk inherited
   from the reference, not changed here.
2. B v5's core grew 15 273 lines (+50 %). Part of it is not forum code: `app/site` + `cmd/site` + `cmd/portal`
   (the gomx framework showcase site and a multi-app portal) = 1 236 lines, and `pkg/*` thin public re-exports of
   `internal/*` = 638 lines. The rest is forum, providers (`shared/providers` 3 529 TS) and server/infra packages,
   tests included. The §5.7 exclusion list was applied unchanged.
3. Both core sets include tests and editor/CI config (B: `.vscode`, `.gemini`, `.cursor`, `.zed`, `.idea`, `.claude`).
   A excludes generated EF migrations, B keeps hand-written SQL migrations: same as the reference.
4. A whole-repository size is dominated by committed result archives (JSON 387 671 lines). It does not measure code.
5. trivy ran on the tag trees, which is the fresh-clone surface. The reference A scan also covered untracked files.
   The difference in B's vulnerability count is due to the DB date (one advisory published 2026-10-27).
   It is not a code change: x/net is v0.61.0 in both B tags.
6. lizard: B's `.templ` files (3 223 lines) and CSS are not measured. Go table-driven tests push B's test CCN up
   (tests-only CCN > 10 share 6.1 %), hence the production scope.
