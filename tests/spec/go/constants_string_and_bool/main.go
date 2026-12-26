// Constants: typed string and boolean constants keep their named type.
package p

type Name string
type Flag bool

const hello Name = "he" + "llo"
const on Flag = 1 < 2
const off = !on

var a Name = hello + " world"
var b string = hello // ERROR Name is not string
var c string = "x" + "y"
var d Flag = off
var e bool = off // ERROR Flag is not bool
var f bool = 1 < 2
var g Flag = 1 == 1
var h = hello > "a"
var i Flag = h // ERROR h is bool
var j = hello + Name("!")
var k = string(hello) + hello // ERROR mismatched types

func use() {
	x := off
	_ = x
	//  ^ type: Flag
	y := hello[0]
	_ = y
	//  ^ type: byte
	z := hello[1:]
	_ = z
	//  ^ type: Name
}
