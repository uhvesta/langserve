// Basic interfaces: blank and repeated method names, and method signatures.
package p

type A interface {
	_() // ERROR blank method name
}

type B interface {
	M(a, a int) // ERROR duplicate parameter
}

type C interface {
	M(int, string) (x, y int)
}

type D struct{}

func (D) M(n int, s string) (int, int) { return 0, 0 }

var c C = D{}

func use() {
	a, b := c.M(1, "")
	_ = a
	//  ^ type: int
	_ = b
	c.M(1) // ERROR not enough arguments
}
