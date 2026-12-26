#!/bin/bash
while [ $# -gt 0 ]; do
  case $1 in
    -h | --help) echo help ;;
    -v) echo version ;;
    -h) echo again ;; # ERROR taken above
    --file=*) echo file ;;
    --file=a*) echo a ;; # ERROR taken above
    --all) echo all ;;&
    --all) echo more ;;
    "$x") ;;
    "$x") ;;
  esac
  shift
done
[[ $1 > 10 ]] && echo # ERROR text
[[ $1 > b && $1 < 1 ]] && echo
