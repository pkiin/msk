#!/usr/bin/env bash
#
# Sequentially collect r/vibecoding threads month by month, newest first,
# from 2026-06 back to 2025-06 (the full range we want).
#
# - Comments are fetched for threads with >=1 reported comment (--min-comments 1).
# - A month whose raw file already exists is skipped, so this is safe to
#   re-run: it resumes and only fills in the missing / previously-failed months.
# - A failed month does NOT stop the run; it is recorded and can be retried by
#   simply running this script again (no file was written for it).
#
# Each month takes roughly as long as the thread count implies (~2.6s per
# comment-bearing thread). June 2026 was ~2h48m for 8021 threads; older months
# are typically smaller, so the whole range should be well under a full day.
#
# Usage:
#   bash scripts/collect_months.sh
#   nohup bash scripts/collect_months.sh > data/collect_months.log 2>&1 &

set -u
cd "$(dirname "$0")/.." || exit 1

# Ordered newest-first: "label after before"
MONTHS=(
  "2026-06 2026-06-01 2026-07-01"
  "2026-05 2026-05-01 2026-06-01"
  "2026-04 2026-04-01 2026-05-01"
  "2026-03 2026-03-01 2026-04-01"
  "2026-02 2026-02-01 2026-03-01"
  "2026-01 2026-01-01 2026-02-01"
  "2025-12 2025-12-01 2026-01-01"
  "2025-11 2025-11-01 2025-12-01"
  "2025-10 2025-10-01 2025-11-01"
  "2025-09 2025-09-01 2025-10-01"
  "2025-08 2025-08-01 2025-09-01"
  "2025-07 2025-07-01 2025-08-01"
  "2025-06 2025-06-01 2025-07-01"
)

MIN_COMMENTS="${MIN_COMMENTS:-1}"
COMMENTS_PER_POST="${COMMENTS_PER_POST:-60}"
LIMIT="${LIMIT:-20000}"

done_list=()
skip_list=()
fail_list=()
run_start=$(date +%s)

echo "=== collect_months start $(date -u '+%Y-%m-%d %H:%M:%SZ') ==="
echo "min_comments=$MIN_COMMENTS comments_per_post=$COMMENTS_PER_POST limit=$LIMIT"
echo

for entry in "${MONTHS[@]}"; do
  read -r label after before <<< "$entry"
  out="data/raw/vibecoding_${label}.json"

  if [[ -f "$out" ]]; then
    echo "--- $label: already exists ($out) -> skip"
    skip_list+=("$label")
    continue
  fi

  echo "--- $label: fetching ($after .. $before) ..."
  m_start=$(date +%s)

  uv run python main.py fetch \
    --after "$after" --before "$before" \
    --limit "$LIMIT" \
    --min-comments "$MIN_COMMENTS" \
    --comments-per-post "$COMMENTS_PER_POST" \
    --label "$label" --no-estimate
  rc=$?

  m_elapsed=$(( $(date +%s) - m_start ))
  if [[ $rc -eq 0 && -f "$out" ]]; then
    echo "--- $label: done in ${m_elapsed}s"
    done_list+=("$label")
  else
    echo "!!! $label: FAILED (rc=$rc, ${m_elapsed}s) -> will retry on next run"
    fail_list+=("$label")
  fi
  echo
done

total=$(( $(date +%s) - run_start ))
echo "=== collect_months finished in ${total}s ($(( total / 3600 ))h $(( (total % 3600) / 60 ))m) ==="
echo "done : ${done_list[*]:-(none)}"
echo "skip : ${skip_list[*]:-(none)}"
echo "fail : ${fail_list[*]:-(none)}"
[[ ${#fail_list[@]} -eq 0 ]]
