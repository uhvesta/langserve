// Non-constant conversions: identical underlying types ignoring struct tags, also behind pointers.
package p

type A struct {
	x int `json:"x"`
}
type B struct {
	x int
}
type C struct {
	y int
}
type PA *A
type PB *B
type Chan chan int

var a A
var pa *A
var ab = B(a)
var pb = (*B)(pa)
var aa A = ab // ERROR B is not A
var lit struct{ x int } = a // ERROR tags differ
var litb struct{ x int } = ab
var conv = struct{ x int }(a)
var ac = C(a) // ERROR field names differ
var p1 PA
var p2 = PB(p1) // ERROR named pointer types
var p3 = (*B)(p1) // ERROR PA is named
var ch Chan
var ro = (<-chan int)(ch)
var back = Chan(ro) // ERROR cannot convert receive-only
