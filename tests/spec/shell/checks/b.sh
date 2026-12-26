#!/bin/bash
f() {
  exit 1
  echo never
}
[ -z "$1" ] && exit
case $1 in
  *) echo all ;;
  a) echo a ;; # ERROR never tried
esac
for x in 1 2; do continue; done
x=1 command_with_env
x== 
if [ "$a" \> "$b" ]; then :; fi
if [ -n "$a" ] && [ "$b" -gt 3 ]; then :; fi
[ "$(id -u)" -eq 0 ] || exit 1
exit 0
this is not a script ) (
