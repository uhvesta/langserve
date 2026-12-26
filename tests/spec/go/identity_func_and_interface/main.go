// Type identity: parameter names do not matter, variadic does; interfaces compare by type set.
package p

type M interface {
	A()
	B()
}

var f func(x int, y ...string) (n int)
var g func(int, ...string) int
var h func(int, []string) int
var i func() interface {
	B()
	A()
}
var j func() M
var k func() interface{ M }
var l func() any
var m func() interface{}
var n []byte
var o []uint8
var q []rune
var r []int32
var s [2 + 1]int
var t [3]int

func use() {
	f = g
	f = h // ERROR variadic differs
	i = j // ERROR M is a named type
	j = i // ERROR M is a named type
	i = k
	l = m
	n = o
	q = r
	s = t
	var x *[]func(M) = new([]func(interface { // ERROR M is not the literal
		A()
		B()
	}))
	_ = x
}
