// Type identity: unexported field and method names from different packages always differ.
package p

import "example.com/c/lib"

type S struct{ x int }

type T struct{}

func (T) m() {}

var a lib.S = S{} // ERROR different unexported field x
var b lib.I = T{} // ERROR unexported method cannot be implemented here
var c struct{ X int } = lib.E{}

type W struct{ lib.Base }

var d lib.I = W{}
