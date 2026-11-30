#!/bin/sh
set -eu

source_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT

spin -V
mkdir "$work/normal" "$work/broken"
cp "$source_dir/journal.pml" "$work/normal/"
cp "$source_dir/journal.pml" "$work/broken/"

cd "$work/normal"
spin -a journal.pml
cc -O2 -o pan pan.c
for property in order progress; do
    printf '\nМодель переходов, свойство %s\n' "$property"
    ./pan -a -N "$property" > "$property.txt"
    cat "$property.txt"
    grep -Eq 'errors: 0([[:space:]]|$)' "$property.txt"
done

cd "$work/broken"
spin -DBROKEN -a journal.pml
cc -O2 -o pan pan.c
printf '\nКонтрольный вариант с разрешением оценки черновика\n'
./pan -a -N order > order.txt
cat order.txt
grep -Eq 'errors: [1-9][0-9]*' order.txt
spin -DBROKEN -t -p -g journal.pml
