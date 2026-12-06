#!/usr/bin/env bash
# Clean tag trees (git archive = fresh-clone content) + cloc 2.10 with the §5.7 exclusion lists.
set -eu
S=/tmp/claude-1000/-home-ubuntuwsl-projects-forum-dotnet/727a49a1-0bea-4f1e-9a21-d586765bad27/scratchpad/static5
CLOC=~/.npm/_npx/193bf3c6a01f3d46/node_modules/.bin/cloc     # npm cloc@2.10.0-cloc -> "2.10" (the copy npx used on 2026-10-25)
A=/home/ubuntuwsl/projects/forum-dotnet; B=/home/ubuntuwsl/projects/gomx
for spec in "a-v3 $A thesis-v3-a" "a-v5 $A thesis-v5-a" "b-v3 $B thesis-v3-b" "b-v5 $B thesis-v5-b"; do
  set -- $spec; d=$S/trees/$1; rm -rf "$d"; mkdir -p "$d"
  git -C "$2" archive "$3" | tar -x -C "$d"
  git -C "$2" ls-tree -r --name-only "$3" > $S/lists/$1.ls-tree.txt
  # minimal repo so that `cloc --vcs=git` sees exactly the tag's tracked files (-f: keep tracked-but-ignored files)
  ( cd "$d" && git init -q && git add -f --pathspec-from-file=$S/lists/$1.ls-tree.txt )
done
AEX='Migrations,design-reference,src-tauri,.next,node_modules,thesis,docs,k8s,load,scripts'
BEX='db,templbook,templdesign,storyimports,static,src-tauri,loadtest,bruno,deploy,scripts,docs'
BNM='(_templ\.go|zz_generated_.*\.go|_story\.go)$'
for v in v3 v5; do
  ( cd $S/trees/a-$v && $CLOC --vcs=git --json --out=$S/out/cloc-A-$v-whole.json . \
                    && $CLOC --vcs=git --json --out=$S/out/cloc-A-$v-core.json --exclude-dir=$AEX . \
                    && $CLOC --vcs=git --by-file --csv --quiet --exclude-dir=$AEX . > $S/out/byfile-A-$v-core.csv )
  ( cd $S/trees/b-$v && $CLOC --vcs=git --json --out=$S/out/cloc-B-$v-whole.json . \
                    && $CLOC --vcs=git --json --out=$S/out/cloc-B-$v-core.json --exclude-dir=$BEX --not-match-f="$BNM" . \
                    && $CLOC --vcs=git --by-file --csv --quiet --exclude-dir=$BEX --not-match-f="$BNM" . > $S/out/byfile-B-$v-core.csv )
done
