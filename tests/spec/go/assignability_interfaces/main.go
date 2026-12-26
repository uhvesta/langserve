// Assignability: untyped constants become their default type in interfaces.
package p

type Num interface{ M() }
type I int

func (I) M() {}

var a any = 1
var b any = 'r'
var c any = 2.5
var d Num = I(1)
var e Num = 1 // ERROR int does not implement Num
var f any = 1 << 70 // ERROR overflows int
var g Num
var h any = g
var i Num = h // ERROR needs type assertion
var j = h.(Num)
var k error = 1 // ERROR missing Error

func use() {
	x, ok := a.(int)
	_ = x
	//  ^ type: int
	_ = ok
	//  ^ type: bool
}
