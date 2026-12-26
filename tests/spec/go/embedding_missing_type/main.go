// An embedded field whose type does not exist brings no members, but nobody can say
// which methods it would have brought.
package main

import "io"

type A struct {
	*io.PipeReadZ // ERROR undefined: io.PipeReadZ
	*io.PipeWriter
}

type B struct {
	Gone // ERROR undefined: Gone
	n    int
}

type R interface{ Rd() }

func main() {
	var a A
	var b B
	a.PipeReader.Close() // ERROR a.PipeReader undefined
	b.Rd()               // ERROR b.Rd undefined
	_ = a.PipeWriter
	_ = b.Gone
	_ = b.n
	var _ io.Reader = a
	var _ R = &b
	_ = R(b)
}
