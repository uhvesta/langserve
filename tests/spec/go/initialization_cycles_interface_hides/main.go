// Package initialization: a call through an interface is no dependency; an unrun closure is one.
package p

type I interface{ get() int }
type T struct{}

func (T) get() int { return x }

var x = I(T{}).get()

var lazy = func() int { return y }
var y = 1

var rec func() = nil

func r() { r() }

var _ = r

var h = func() { _ = h } // ERROR initialization cycle
