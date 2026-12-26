// Variable declarations: a local must be used; assigning to it is not a use.
package p

var global = 1

func a() {
	x := 1 // ERROR declared and not used
	var y int // ERROR declared and not used
	y = 2
	z := 0
	z++ // counts as a use
	w := 0
	w += 1
}

func b(param int) (res int) {
	s := struct{ f int }{}
	s.f = 1 // field store counts as not using
	arr := []int{0}
	arr[0] = 1
	p := new(int)
	*p = 2
	m := map[int]int{}
	m[0] = 1
	const unused = 1
	type alsoUnused int
	return
}

func c() {
	v := 1 // ERROR declared and not used
	func() { v = 2 }() // closure assignment is not a use
}

func d() {
	n := 1
	func() { _ = n }()
	q := 2
	_ = &q
}
