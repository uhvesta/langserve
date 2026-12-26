// Logical and unary operators: results keep the operand type.
package p

type B bool

var x B = true
var n int
var p *int = &n

var a = !x
var b = x && false
var c = !n // ERROR operator ! on int
var d = -x // ERROR operator - on bool
var e = ^1.5 // ERROR operator ^ on float
var f = -"a" // ERROR operator - on string
var g = *n // ERROR cannot indirect int
var h = *p + 1
var i = &1 // ERROR cannot take address of constant
var j = +n
var k = <-n // ERROR receive from non-channel

func use() {
	v := a
	_ = v
	//  ^ type: B
}
