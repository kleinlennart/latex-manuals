#!/usr/bin/env bash
# What happens to LaTeX manuals in TinyTeX? Tested in two
# throwaway copies of TinyTeX (macOS). The installed one is not touched. Downloads about 5 MB.
#   bash tests/tinytex-manuals.sh
set -uo pipefail
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
archive=https://www.texlive.info/tlnet-archive
old=$archive/2026/12/05/tlnet # the package `appendix` changed between these two days
new=$archive/2026/12/22/tlnet
default=https://tlnet.yihui.org # where TinyTeX gets packages from
curl -fsSL https://github.com/rstudio/tinytex-releases/releases/download/v2026.12.04/TinyTeX-0-darwin-v2026.12.04.tar.xz -o "$work/tinytex.txz" || exit 1

try() { # name, docfiles option
  local root="$work/$1/TinyTeX" log="$work/$1.log" tl
  mkdir -p "$work/$1" && tar -xf "$work/tinytex.txz" -C "$work/$1"
  tl="$(echo "$root"/bin/*/tlmgr)"
  PATH="$(dirname "$tl"):/usr/bin:/bin"
  manual() { [[ -f "$root/texmf-dist/doc/latex/$1/$1.pdf" ]] && echo "manual there" || echo "no manual"; }
  "$tl" --repository $new update --self >"$log" 2>&1
  "$tl" --repository $old install --with-doc appendix >>"$log" 2>&1
  echo "docfiles $2, installed --with-doc:     $(manual appendix)"
  "$tl" option docfiles "$2" >>"$log" 2>&1
  "$tl" --repository $new update appendix >>"$log" 2>&1
  echo "docfiles $2, after an update:          $(manual appendix)"
  "$tl" --repository $default update --self >"$log.self" 2>&1
  if grep -q "error has occurred" "$log.self"; then
    echo "docfiles $2, tlmgr updates itself:     fails ($(grep -oE '[a-z.]+\.doc\.tar\.xz' "$log.self" | head -1) is missing)"
  else echo "docfiles $2, tlmgr updates itself:     works"; fi
}
(try a 0 >"$work/a.txt") & (try b 1 >"$work/b.txt") & wait
cat "$work/a.txt" "$work/b.txt"
