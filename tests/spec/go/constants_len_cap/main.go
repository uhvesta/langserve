// Length and capacity: len of an array expression without calls or receives is constant.
package p

type T struct{ a [5]byte }

var ch chan [3]int
var t T
var pt *T

func get() [3]int { return [3]int{} }

const a = len(t.a)
const b = cap(pt.a)
const c = len("héllo")
const d = len(get()) // ERROR not constant
const e = len(<-ch) // ERROR not constant
const f = len([]int{1}) // ERROR not constant

var buf [a + b + c]int
var ok [16]int = buf
var bad [15]int = buf // ERROR mismatched array length

func use() {
	v := len(get())
	_ = v
	//  ^ type: int
	const s = len([2]string{})
	var x [s]int
	_ = x
	//  ^ type: [2]int
}
