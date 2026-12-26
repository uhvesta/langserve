#!/bin/bash
cat <<A <<'B' > out
one $x $(echo "a)")
A
two $( ' "
B
if true; then
	cat <<-END
	indented ${x:-"}"}
	END
fi
x=$(cat <<EOF
it's ( unbalanced
EOF
)
y=$(cat <<'EOF'
case x in a) ;;
EOF
)
cat <<"E O F"
text
E O F
cat <<\END | tr a b
if then
END
cat <<< "$x" <<< word
echo "$(cat <<EOF
"quoted" text
EOF
)"
