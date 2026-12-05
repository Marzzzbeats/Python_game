#!/bin/bash
DIR="${1:-.}"

if [ ! -d "$DIR" ]; then
    echo "Erreur : '$DIR' n'est pas un dossier valide." >&2
    exit 1
fi

total=$(find "$DIR" -type f -name "*.py" -exec wc -l {} + | awk '$2 != "total" {sum += $1} END {print sum+0}')

echo "Total de lignes Python dans '$DIR' : $total"