// Type identity: field names, tags, embedding and order all take part.
package p

type E struct{}

var a struct {
	x int "k"
}
var b struct {
	x int `k`
}
var c struct {
	x int
}
var d struct {
	x int ""
}
var e struct{ E }
var f struct{ E E }
var g struct {
	x, y int
}
var h struct {
	y, x int
}

func use() {
	a = b
	c = d
	a = c // ERROR different tags
	e = f // ERROR embedded and not embedded
	g = h // ERROR field order differs
	var i struct {
		x int
		y int
	} = g
	_ = i
}
