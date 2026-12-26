#!/usr/bin/env bash
# Every compound command, in the ways it can be written.
if true; then :; elif false; then :; else :; fi
if (true) then :; fi
for x in a b; do echo "$x"; done
for x in a b
{
  echo "$x"
}
for x; do echo "$x"; done
for ((i = 0; i < 3; i++)); do echo $((i * 2)); done
for ((;;)) { break; }
while read -r line; do echo "$line"; done < <(printf '%s\n' a b)
until true; do :; done
select choice in one two; do break; done
case $1 in
  a | b) echo ab ;;
  (c) echo c ;&
  "d e") echo d ;;&
  @(f|g)*) echo f ;;
  *) ;;
esac
case x in esac
{ echo a; echo b; } > /dev/null 2>&1
(cd / && ls) | cat |& cat
! true
time -p sleep 0
coproc WORK { cat; }
coproc cat
[[ -f $1 && ! ( $1 == *.txt || $1 =~ ^(a|b c)+$ ) ]]
(( x = x > 1 ? 2 : 3, x <<= 1 ))
f() { :; }
function g { :; }
function h() ( : )
function a-b.c:d { :; } > /dev/null
arr=(one "two three" [5]=five $(ls))
arr+=(six)
declare -A map=([a]=1 ['b c']=2)
map[d e]=3
x=1 y=2 env
echo {a,b}{1..3} a=b --opt=1 if then fi '{' }
echo "${arr[@]:1:2}" "${#arr[@]}" "${!map[@]}" "${x:-${y:=z}}" "${x//a/b}" "${x^^}" "${x@Q}"
diff <(ls a) >(cat)
exec 3<> file {fd}> other 4>&- 5<&3-
echo $[1 + 2] `echo \`echo nested\`` $'a\'b' $"text"
