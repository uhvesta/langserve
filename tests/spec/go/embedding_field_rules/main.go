// Struct types: unique field names, and what may be embedded.
package p

import "strings"

type T struct{}
type PT *T
type I interface{}

type a struct {
	T
	*T // ERROR T redeclared
}

type b struct {
	PT // ERROR embedded field cannot be a pointer type
}

type c struct {
	*I // ERROR embedded field cannot be a pointer to an interface
}

type d struct {
	strings.Builder
	Builder int // ERROR Builder redeclared
}

type e struct {
	I
	int
	*string
	_, _ int
}

type f[P any] struct {
	P // ERROR embedded field cannot be a type parameter
}

type g struct {
	x    int
	x, y string // ERROR x redeclared
}

func use(v e) {
	n := v.int
	_ = n
	//  ^ type: int
	s := v.string
	_ = s
	//  ^ type: *string
}
