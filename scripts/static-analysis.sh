#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."
report=static-analysis-report.md

initialize_report() {
  {
    printf '# Результаты статического анализа и тестов\n\n'
    if [[ -n "${GITHUB_SHA:-}" ]]; then
      printf 'Коммит: `%s`\n\n' "$GITHUB_SHA"
      printf '[Запуск GitHub Actions](%s/%s/actions/runs/%s)\n\n' \
        "$GITHUB_SERVER_URL" "$GITHUB_REPOSITORY" "$GITHUB_RUN_ID"
    fi
    printf '```text\n'
    python --version
    java -version 2>&1
    printf '```\n'
  } > "$report"
}

run_check() {
  local title=$1
  shift
  local output status
  output=$(mktemp)

  printf '\n%s\n' "$title"
  printf '$ %s\n' "$*"
  # A failing analyzer must fail its step even when tee writes successfully.
  if "$@" 2>&1 | tee "$output"; then
    status=0
  else
    status=$?
  fi
  {
    printf '\n## %s\n\n' "$title"
    printf '````text\n$ %s\n' "$*"
    if [[ -s "$output" ]]; then
      cat "$output"
    else
      printf '(вывод отсутствует)\n'
    fi
    printf '\nExit code: %s\n````\n' "$status"
  } >> "$report"
  rm -f "$output"
  return "$status"
}

run_stage() {
  case "$1" in
    init) initialize_report ;;
    black) run_check "1. Black" black --check --diff src tests vulture_whitelist.py ;;
    flake8) run_check "2. Flake8" flake8 src --extend-ignore=CCR001 ;;
    complexity) run_check "3. Когнитивная сложность" \
      flake8 src --max-cognitive-complexity=7 --select=CCR001 ;;
    pyrefly) run_check "4. Pyrefly" pyrefly check ;;
    vulture) run_check "5. Vulture" vulture src vulture_whitelist.py ;;
    bandit) run_check "6. Bandit" bandit -r src ;;
    pytest) run_check "7. Pytest" python -m pytest -q -rA ;;
    *) printf 'Unknown stage: %s\n' "$1" >&2; return 2 ;;
  esac
}

if [[ $# -eq 0 ]]; then
  for stage in init black flake8 complexity pyrefly vulture bandit pytest; do
    run_stage "$stage"
  done
else
  run_stage "$1"
fi
