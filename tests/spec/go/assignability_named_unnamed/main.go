// Assignability: identical underlying types when at least one side is not a named type.
package p

type List []int
type Other []int
type M map[string]int
type F func(int) string
type P *int

func take(List) {}

var s []int
var l List = s
var o Other = l // ERROR two named types
var s2 []int = l
var m M = map[string]int{}
var f F = func(int) string { return "" }
var g func(int) string = f
var n int = 0
var p P = &n
var ip *int = p

type N int

var bad N = n // ERROR int is named
var badFloat float64 = n // ERROR int is not float64

func use() {
	take(s)
	take(nil)
	take(Other{}) // ERROR Other is not List
	take([]int{1})
}
