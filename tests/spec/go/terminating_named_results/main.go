// Return statements: named results allow a bare return unless one is shadowed at that point.
package p

func a() (x int, err error) {
	return
}

func b() (x int, err error) {
	{
		x := 2
		_ = x
		return // ERROR x is shadowed
	}
}

func c() (n int, _ error) {
	if n := 1; n > 0 {
		return n, nil
	}
	return
}

func d() (x int) {
	for x := range 3 {
		return x
	}
	return
}

func two() (int, error) { return 0, nil }

func e() (int, error) {
	return two()
}

func f() (any, any) {
	return two()
}

func g() (int, string) {
	return two() // ERROR error is not string
}

func h() int {
	return // ERROR not enough return values
}

func i() {
	return 1 // ERROR too many return values
}

func j() (int, int) {
	return 1 // ERROR not enough return values
}
