#!/bin/bash
# Same as ci_mut.sh, but without the gh CLI (its token fails in this session): push the job to the lane, then poll branch ci-out with git
# until out/<label>/<run id>/summary.txt appears (cap about 60 min). Usage: ci_git.sh <label> <job.json> [repo-dir]
set -euo pipefail
LABEL=$1; JOB=$2; REPO=${3:-/home/claude/wt-int}; LANE=ci-run
for t in git python3 tar flock; do command -v $t >/dev/null || { echo "PREFLIGHT missing tool $t"; exit 2; }; done
[ -f "$JOB" ] || { echo "PREFLIGHT missing job file $JOB"; exit 2; }
[ -f "$REPO/index.html" ] && [ -f "$REPO/tests/run.mjs" ] || { echo "PREFLIGHT missing index.html or tests/run.mjs in $REPO"; exit 2; }
python3 -c "import json,sys; json.load(open(sys.argv[1]))" "$JOB" || { echo "PREFLIGHT job file is not JSON"; exit 2; }
WT=/home/claude/ci-wt
exec 9>/home/claude/citools/.lock-$LANE; flock 9
cd "$WT"; git fetch -q origin +refs/heads/ci-run:refs/remotes/origin/ci-run; git reset -q --hard origin/ci-run
KEEP=$(mktemp -d); cp -r .github ci "$KEEP"/
find "$WT" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +; (cd "$REPO" && tar --exclude=.git --exclude=node_modules --exclude=backup --exclude="*_before_*" --exclude=__pycache__ --exclude="*.pyc" --exclude=tests/run_shard.mjs -cf - .) | (cd "$WT" && tar -xf -)
cp -r "$KEEP"/.github "$KEEP"/ci "$WT"/; rm -rf "$WT"/ci/__pycache__; python3 - "$JOB" "$LABEL" <<'PY'
import json,sys; j=json.load(open(sys.argv[1],encoding='utf-8')); j['label']=sys.argv[2]; json.dump(j,open('ci/job.json','w',encoding='utf-8'),ensure_ascii=False)
PY
git add -A; git -c user.name=Claude -c user.email=noreply@anthropic.com commit -qm "ci job $LABEL"
SHA=$(git rev-parse HEAD); git -c push.negotiate=true push -q -f origin HEAD:$LANE 2>&1 | grep -iE "error|reject" || true
echo "pushed lane $LANE sha ${SHA:0:7} label $LABEL"
for k in $(seq 1 180); do
  git fetch -q --depth=1 origin +refs/heads/ci-out:refs/remotes/origin/ci-out 2>/dev/null || true
  F=$(git ls-tree -r --name-only origin/ci-out -- "out/$LABEL/" 2>/dev/null | grep summary.txt | head -1 || true)
  [ -n "$F" ] && { echo "result $F"; git show "origin/ci-out:$F"; exit 0; }
  sleep 20
done
echo "TIMEOUT waiting for out/$LABEL"; exit 1
