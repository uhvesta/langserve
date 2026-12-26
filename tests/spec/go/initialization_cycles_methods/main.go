// Package initialization: method values and method expressions count as references.
package p

type T struct{}

func (T) a() int { return v }
func (T) b() int { return 0 }

var u = T.b

var v = T{}.a() // ERROR initialization cycle
