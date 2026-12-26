// Method declarations: receiver base types, unique names across fields and methods.
package p

import "time"

type S struct{ Name string }
type P *int
type I interface{}
type A = S
type AP = *S
type N []int

func (S) Name() {} // ERROR field and method with the same name
func (s S) A()   {}
func (A) B()     {}
func (AP) C()    {}
func (S) A()     {} // ERROR method redeclared
func (P) D()     {} // ERROR pointer base type
func (I) E()     {} // ERROR interface base type
func (int) F()   {} // ERROR non-local type
func (time.Duration) G() {} // ERROR non-local type
func (**S) H()   {} // ERROR pointer to pointer receiver
func (n *N) Len() int { return len(*n) }
func (N) _() {}
func (N) _() {}
func (s S) M(s int) {} // ERROR duplicate name s

func use() {
	var s S
	s.B()
	s.C()
	A{}.B()
}
