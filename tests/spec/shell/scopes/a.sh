#!/usr/bin/env bash
total=0
name=outer

add() {
  local n=$1
  total=$((total + n))
# ^ def: 2
#                   ^ def: 6
}

show() {
  local name=inner
  helper
}

helper() {
  # Reads what its caller declared.
  echo "$name"
#        ^ def: 13
}

outer() {
  echo "$name"
#        ^ def: 3
}

add 3
# ^ def: 5
show
outer
trap cleanup EXIT
#    ^ def: 34
cleanup() { echo "$total"; }
#                  ^ def: 2
declare -r LIMIT=5
for item in a b; do echo "$item $LIMIT"; done
#                          ^ def: 37
#                                ^ def: 36
while read -r first rest; do echo "${first}${rest:-}"; done < file
#                                    ^ def: 40
#                                            ^ def: 40
