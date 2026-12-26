// Map literals and omitted element types, including through pointers.
package p

type Point struct{ x, y int }
type PP *Point

var a = map[string]Point{"o": {0, 0}}
var b = map[Point]string{{0, 0}: "o", {0, 1}: "p"}
var c = [2]*Point{{1, 2}, {}}
var d = [2]PP{{1, 2}, {}}
var e = [][]Point{{{0, 1}}, {}}
var f = map[*Point][]*Point{{1, 1}: {{2, 2}}}
var g = map[string]int{"a": 1, "a": 2} // ERROR duplicate key
var h = []Point{{1}} // ERROR too few values
var i = []any{{1, 2}} // ERROR no type for element
var j = []int{{1}} // ERROR invalid composite literal type
var k = map[any]int{1: 1, int8(1): 2}
var l = map[int]int{1.5: 0} // ERROR truncated

func use() {
	v := c[0]
	_ = v
	//  ^ type: *Point
	w := d[0]
	_ = w
	//  ^ type: PP
	x := a["o"]
	_ = x
	//  ^ type: Point
}
