// Allocation: new takes a type or an expression (Go 1.26).
package p

type T struct{ a int }

func two() (int, int) { return 1, 2 }

func use(s string) {
	a := new(int)
	b := new(123)
	c := new(s)
	d := new('x')
	e := new(1.5)
	f := new(T{1})
	g := new(a == b)
	_, _, _, _, _, _, _ = a, b, c, d, e, f, g
	//                       ^ type: *int
	_ = d
	//  ^ type: *rune
	_ = e
	//  ^ type: *float64
	_ = f
	//  ^ type: *T
	_ = g
	//  ^ type: *bool
	_ = new(nil) // ERROR nil
	_ = new(two()) // ERROR multiple values
	var x int64 = *new(5) // ERROR int is not int64
	_ = x
}
