// Conversions from slice to array or array pointer: element types must be identical.
package p

type Arr [2]byte
type B byte

var s []byte
var bs []B

var a = [2]byte(s)
var b = Arr(s)
var c = (*[4]byte)(s)
var d = (*Arr)(s)
var e = [2]byte(bs) // ERROR element types differ
var f = (*[2]B)(s) // ERROR element types differ
var g = [2]B(bs)
var h = []byte(a) // ERROR array to slice is not a conversion
var i = [3]byte(a) // ERROR lengths differ

func use() {
	x := Arr(s[:2])
	_ = x
	//  ^ type: Arr
	y := (*[0]byte)(s)
	_ = y
	//  ^ type: *[0]byte
}
