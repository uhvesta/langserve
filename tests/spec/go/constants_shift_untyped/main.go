// Operators: an untyped constant in a non-constant shift takes the type the context would give it.
package p

var s uint

var a int64 = 1 << s
var b = int32(1<<s + 2)
var c float32 = 1 << s // ERROR shifted operand must be integer
var d = 1.0 << s // ERROR shifted operand must be integer
var g = make([]int, 1<<s)
var h = []int{}[1<<s:]

func take(uint8) {}

func use() {
	i := 1 << s
	_ = i
	//  ^ type: int
	var j int16 = 2 + 1<<s
	_ = j
	take(1 << s)
	_ = int8(1<<s) == 1
	var k any = 1 << s
	_ = k
	l := 1<<s == 1.0 // ERROR 1 becomes float64
	_ = l
	m := 1 << s + 1.5 // ERROR shifted operand must be integer
	_ = m
	_ = 'a' << s
}
