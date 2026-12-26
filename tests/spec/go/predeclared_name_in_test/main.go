// A test declares its own `new` and `max`: the package itself still has the predeclared ones.
package p

func use() *int {
	n := new(int32(1))
	_ = n
	//  ^ type: *int32
	m := max(1, 2.5)
	_ = m
	//  ^ type: float64
	return new(3)
}
