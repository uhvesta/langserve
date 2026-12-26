// Method declarations: the receiver type must be declared in the same package.
package p

import "example.com/c/lib"

type A = lib.T
type B lib.T

func (A) M() {} // ERROR non-local receiver
func (lib.T) N() {} // ERROR non-local receiver
func (B) O() {}

func use(b B) {
	_ = b.V
	b.Hello() // ERROR method not carried over
	lib.T(b).Hello()
}
