package m

import "strings"

type S struct{ n int }

func (s S) Get() int { return s.n }

type I interface{ Put() }

func two() (int, error) { return 1, nil }

func f() string {
	var a int = "x" // ERROR wrong type
	b := S{}.Get() + "y" // ERROR mismatched operands
	var c I = S{} // ERROR does not implement
	d := two() // ERROR two values, one variable
	e := strings.ToUpper(3) // ERROR wrong argument
	S{}.Get(1) // ERROR too many arguments
	S{}.nope() // ERROR no such method
	_, _, _, _, _ = a, b, c, d, e
	return 5 // ERROR wrong return
}

func g() int { } // ERROR missing return
