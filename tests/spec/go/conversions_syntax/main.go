// Conversions: parentheses decide what a leading star or arrow binds to.
package p

type T int

var p *int
var v T
var pv = &v

var a = *T(3) // ERROR cannot dereference a non-pointer
var b = (*T)(p)
var c = *(*T)(p)
var d = T(*pv)
var e = (func())(nil)
var f = func() int(nil)
var g = (<-chan int)(nil)
var h = (*int)(pv)
var i = (*string)(p) // ERROR cannot convert
var j = []int(nil)
var k = int(nil) // ERROR cannot convert nil

func use() {
	x := f
	_ = x
	//  ^ type: func() int
	y := g
	_ = y
	//  ^ type: <-chan int
}
