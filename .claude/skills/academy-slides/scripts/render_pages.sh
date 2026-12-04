#!/usr/bin/env bash
# Render the pages/NN-*.md files for outline slides FIRST..LAST to PNGs, one per click state.
# Works while other pages are still missing, so section agents can render in parallel.
# Usage (from the repo root): render_pages.sh FIRST LAST OUTDIR
set -euo pipefail
first=$1 last=$2 out=$3
deck=".render-$first-$last.md"
trap 'rm -f "$deck"' EXIT
mkdir -p "$out"
head="theme: ./theme\n"
for n in $(seq "$first" "$last"); do
  page=$(ls pages/$(printf %02d "$n")-*.md 2>/dev/null | head -1) || true
  [ -n "$page" ] && printf -- "---\n${head}src: ./%s\n---\n\n" "$page" >> "$deck" && head=""
done
[ -f "$deck" ] || { echo "No pages found for $first-$last"; exit 1; }
npx slidev export "$deck" --format png --with-clicks --output "$out" --timeout 60000 > "$out.log" 2>&1
echo "Rendered to $out ($(ls "$out"/*.png | wc -l | tr -d ' ') images, $(grep -c 'Vue warn' "$out.log" || true) Vue warnings)"
echo "Images are numbered by position in this render: NNN-MM.png = slide NNN, click state MM (01 = before any click). Slide NNN is:"; grep -o "pages/[^ ]*" "$deck" | nl -w3 -nrz -s" = "
