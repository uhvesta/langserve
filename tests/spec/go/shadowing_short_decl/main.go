// Short variable declarations: redeclaration reuses a variable of the same block only.
package p

func two() (int, error) { return 0, nil }

func a() {
	x, err := two()
	y, err := two()
	_, _, _ = x, y, err
	//              ^ def: 7
	x, err := two() // ERROR no new variables
	_, z := two()
	_ = z
}

func b(n int) {
	n, m := 1, 2
	_, _ = n, m
	//     ^ def: 16
	n := 3 // ERROR no new variables
	_ = n
}

func c(n int) {
	{
		n, m := "a", 2
		_, _ = n, m
		//     ^ def: 26
		_ = n
		//  ^ type: string
	}
	k, k := 1, 2 // ERROR k repeated
	_ = k
}

func d() {
	s, ok := "", false
	s, extra := 1, 0 // ERROR cannot use 1 as string
	_, _, _ = s, ok, extra
}

func e() {
	_, _ := 1, 2 // ERROR no new variables
}
