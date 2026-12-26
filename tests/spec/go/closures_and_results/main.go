// Function literals: they capture by reference and check returns against their own signature.
package p

func use() (s string) {
	n := 0
	inc := func() int { n++; return n }
	_ = inc
	//  ^ type: func() int
	f := func() (int, int) { return inc(), inc() }
	a, b := f()
	_ = a + b
	g := func() int {
		return "s" // ERROR string is not int
	}
	h := func() {
		return 1 // ERROR too many return values
	}
	i := func() int {
	} // ERROR missing return
	_, _, _ = g, h, i
	return
}
