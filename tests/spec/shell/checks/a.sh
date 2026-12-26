#!/bin/bash
x = 1 # ERROR blanks around =
$y=2 # ERROR $ on the left
local z=1 # ERROR outside a function
if [ "$x" == 1 ]; then echo; fi
if ["$x" = 1 ]; then echo; fi # ERROR no blank after [
if [ "$x" = 1]; then echo; fi # ERROR no blank before ]
if [[ $x =~ "^a+$" ]]; then echo; fi # ERROR quoted pattern
if [[ $x =~ ^a+$ ]]; then echo; fi
if [ $x > 3 ]; then echo; fi # ERROR a redirection
if [ "$x" && "$y" ]; then echo; fi # ERROR && in [
f() {
  return 256 # ERROR above 255
}
g() {
  return "text" # ERROR no number
}
h() {
  return $((x + 1))
}
echo "$10" # ERROR ten
echo "${$x}" # ERROR nested
break # ERROR no loop
later_on # ERROR above its definition
later_on() { :; }
if [ -n "$x" ] ; then later_too; fi
later_too() { :; }
