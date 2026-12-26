// Comparison operators: one operand assignable to the other, and the type comparable.
package p

type K struct{ a, b int }
type S struct{ f []int }
type I interface{ M() }
type T int
type U []int

func (T) M() {}
func (U) M() {}

var k1, k2 K
var s1, s2 S
var i I
var u U
var t T
var sl []int
var f func()
var arr [2]any

var a = k1 == k2
var b = s1 == s2 // ERROR struct containing slice
var c = i == t
var d = i == u // ERROR U is not comparable
var e = sl == sl // ERROR slice compared to slice
var g = sl == nil
var h = f != nil
var j = f == f // ERROR func compared to func
var l = arr == arr
var m = k1 < k2 // ERROR struct not ordered
var n = t == 1
var o = i == 1 // ERROR 1 does not implement I
var q = any(1) == 1
var r = "a" < "b"
var v = complex(1, 1) < 2 // ERROR complex not ordered

func use() {
	type B bool
	var x B = k1 == k2
	y := k1 != k2
	_ = y
	//  ^ type: bool
	_ = x && y // ERROR mismatched B and bool
}
