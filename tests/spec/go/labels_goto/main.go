// Goto statements: no jumping over declarations in scope or into blocks.
package p

func a() {
	goto L // ERROR jumps over declaration
	v := 3
	_ = v
L:
}

func b() {
	{
		v := 1
		_ = v
		goto L
	}
L:
}

func c(n int) {
	if n > 0 {
		goto L // ERROR jumps into block
	}
	for n > 0 {
	L:
		n--
	}
}

func d() {
	for {
		goto out
	}
out:
}

func e() {
	x := 0
L:
	y := x
	x = y + 1
	if x < 3 {
		goto L
	}
}

func f() {
	goto M // ERROR label not declared
}
