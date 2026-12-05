#!/bin/bash
set -e
cd "$(dirname "${BASH_SOURCE[0]}")"

if ! python -c "import pandas, rapidfuzz" 2>/dev/null; then
    echo "pandas/rapidfuzz not found, attempting install..." >&2
    python -m pip install --quiet -r requirements.txt
fi

python reconcile.py "$1" "$2" "$3"