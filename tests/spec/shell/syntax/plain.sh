#!/bin/sh
# POSIX, with the traps of quoting.
echo it\'s "a \"b\" 'c'" 'a "b" \' "`echo "x y"`"
echo "${x:-'}" a#b # comment ' "
echo $# ${#} ${#x} ${##a} $$ $! $? $- $@ $*
echo "$(echo ")" # comment )
)" $(( (1 + 2) * 3 )) $((x)) $( (echo a); (echo b) )
[ "$a" = b ] && echo yes
[ ! -e "$a" -a -n "$b" ]
case "$x" in [a-z]*|\)) ;; esac
for if in then do; do echo $if; done
