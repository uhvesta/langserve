// Min and max: same typing as binary operators, constant if all arguments are.
package p

type Age int

var a Age
var i int
var f float64

const c = max(1, 2.5, 'a')

var x = min(a, 3)
var y = max(a, i) // ERROR mismatched types
var z = max(f, 1, 2)
var w = min(i, 1.5) // ERROR truncated
var s = max("a", "b")
var t = min(complex(1, 1), 2) // ERROR complex not ordered
var u = max([]int{1}...) // ERROR invalid use of ...
var v = min() // ERROR not enough arguments

var arr [int(min(3, 2))]int = [2]int{}

func use() {
	g := c
	_ = g
	//  ^ type: float64
	h := x
	_ = h
	//  ^ type: Age
	max(1, 2) // ERROR result unused
}
