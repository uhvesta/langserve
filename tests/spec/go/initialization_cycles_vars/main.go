// Package initialization: a variable must not depend on itself through functions or methods.
package p

var a = b
var b = f() // order is by dependency, not by position
var c int = 1

func f() int { return c }

var x = g() // ERROR initialization cycle
func g() int { return x }
