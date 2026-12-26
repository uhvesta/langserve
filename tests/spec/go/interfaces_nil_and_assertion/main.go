// Type assertions: only on interfaces; the comma-ok form yields two values.
package p

import "fmt"

type S struct{}

func (S) String() string { return "" }

func use(x any, s S) {
	_ = s.(fmt.Stringer) // ERROR s is not an interface
	v := x.(fmt.Stringer)
	_ = v
	//  ^ type: fmt.Stringer
	w, ok := x.(*S)
	_ = w
	//  ^ type: *S
	var a, b any = x.(int)
	_, _, _ = a, b, ok
	var c int = x.(string) // ERROR string is not int
	var d, e = x.(S)
	_ = d
	//  ^ type: S
	_ = e
	//  ^ type: bool
	_ = c
	x.(int) // ERROR result unused
}
