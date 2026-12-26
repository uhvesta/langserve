// Type definitions: a defined type gets no methods from its source, embedded ones stay.
package p

type Base struct{}

func (Base) Hello() {}

type Outer struct{ Base }
type Copy Base
type Outer2 Outer
type Ptr *Outer

type I interface{ Hello() }
type J I

func use(c Copy, o Outer2, p Ptr, j J) {
	c.Hello() // ERROR undefined method
	o.Hello()
	j.Hello()
	p.Hello() // ERROR no method through named pointer
	(*p).Hello()
	_ = p.Base
	var a I = o
	var b I = p // ERROR Ptr has no methods
	_, _ = a, b
}
