// Terminating statements: if needs both branches; blocks and labels pass termination through.
package p

func a(x int) int {
	if x > 0 {
		return 1
	} else if x < 0 {
		return -1
	} else {
		return 0
	}
}

func b(x int) int {
	if x > 0 {
		return 1
	} else if x < 0 {
		return -1
	}
} // ERROR missing return

func c() int {
	{
		panic("x")
	}
}

func d() int {
L:
	{
		goto L
	}
}

func e() int {
	return 1
	;
}

func f() int {
	return 1
	println()
} // ERROR missing return

func g() int {
	(panic(1))
}

func h() int {
	panic := func(int) {}
	panic(1)
} // ERROR missing return, panic is shadowed
