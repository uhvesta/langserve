// Selectors: auto-dereference one level, and named pointer types give fields but not methods.
package p

type T struct{ x int }

func (T) M()   {}
func (*T) PM() {}

type Q *T
type I interface{ M() }

func use(t *T, q Q, pp **T, pi *I) {
	_ = t.x
	t.M()
	t.PM()
	_ = q.x
	q.M() // ERROR method through named pointer
	(*q).M()
	_ = pp.x // ERROR no auto-deref of two levels
	_ = (*pp).x
	pi.M() // ERROR pointer to interface
	(*pi).M()
	_ = t._ // ERROR blank selector
	var v = q.x
	_ = v
	//  ^ type: int
}
