#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
export NO_COLOR=1
report=static-analysis-report.md

initialize_report() {
    {
        printf '# Фактический отчёт по ДЗ 6\n\n'
        printf 'Среда: %s (%s)\n\n' "$(uname -s)" "$(uname -m)"
        if [[ -n "${GITHUB_SHA:-}" ]]; then
            printf 'Коммит: `%s`\n\n' "$GITHUB_SHA"
        fi
        printf '~~~text\n'
        python --version
        java -version 2>&1
        printf '~~~\n'
    } > "$report"
}

record_check() {
    local title="$1" status=0
    shift
    {
        printf '\n## %s\n\n~~~text\n$ ' "$title"
        printf '%q ' "$@"
        printf '\n'
    } >> "$report"

    if "$@" 2>&1 | tee -a "$report"; then
        status=0
    else
        status=$?
    fi

    printf '\n~~~\n\nКод возврата: **%s**\n' "$status" >> "$report"
    return "$status"
}

run_check() {
    case "$1" in
        black)
            initialize_report
            record_check '1. Black' black --check --diff src tests
            ;;
        flake8)
            record_check '2. Flake8' flake8 src --extend-ignore=CCR001
            ;;
        complexity)
            record_check '3. Когнитивная сложность' flake8 src --select=CCR001 --max-cognitive-complexity=7
            ;;
        pyrefly)
            record_check '4. Pyrefly' pyrefly check --config pyrefly.toml
            ;;
        vulture)
            record_check '5. Vulture' vulture src vulture_whitelist.py
            ;;
        bandit)
            record_check '6. Bandit' bandit -r src
            ;;
        pytest)
            record_check '7. Pytest' python -m pytest -q
            ;;
        *)
            printf 'Неизвестная проверка: %s\n' "$1" >&2
            return 2
            ;;
    esac
}

if [[ "$#" -gt 0 ]]; then
    run_check "$1"
else
    for check in black flake8 complexity pyrefly vulture bandit pytest; do
        run_check "$check"
    done
fi
