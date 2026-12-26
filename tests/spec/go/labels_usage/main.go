// Label scopes: unused, duplicate and misdirected labels.
package p

func a() {
unused: // ERROR label declared and not used
	for {
	}
}

func b() {
x:
	goto x
}

func c() {
	x := 1
x:
	if x > 0 {
		goto x
	}
}

func d() {
L:
	goto L
L: // ERROR label already declared
}

func e() {
L:
	{
		break L // ERROR invalid break label
	}
}

func f() {
L:
	switch {
	default:
		continue L // ERROR invalid continue label
	}
}

func g() {
L:
	for {
		func() {
			break L // ERROR label not in this function
		}()
		break L
	}
}
