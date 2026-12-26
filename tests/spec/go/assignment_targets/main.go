// Assignment statements: left sides must be addressable, map index expressions or blank.
package p

type S struct{ f int }

const c = 1

func get() S     { return S{} }
func ptr() *S    { return &S{} }
func fn()        {}
func arr() [2]int { return [2]int{} }

var m map[string]S
var mi map[string]int
var ma map[string][2]int
var str = "abc"

func use() {
	ptr().f = 1
	(*ptr()).f++
	get().f = 1 // ERROR not addressable
	m["a"] = S{}
	m["a"].f = 1 // ERROR cannot assign to field in map
	mi["a"]++
	mi["a"] += 2
	ma["a"][0] = 1 // ERROR cannot assign to array in map
	c = 2 // ERROR cannot assign to constant
	str[0] = 'x' // ERROR strings are immutable
	arr()[0] = 1 // ERROR not addressable
	fn = nil // ERROR cannot assign to func
	_ = &mi["a"] // ERROR cannot take address
	_ = &S{}
	_ = &get() // ERROR cannot take address
	(mi)["b"] = 1
}
