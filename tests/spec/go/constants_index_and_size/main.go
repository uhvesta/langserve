// Index expressions and make: constant indexes must be non-negative ints and in range for arrays.
package p

const n = 4

var arr [n]int
var sl []int
var str = "abcd"

const cs = "abcd"

func use(i int) {
	_ = arr[n-1]
	_ = arr[n] // ERROR out of range
	_ = arr[-1] // ERROR negative index
	_ = arr[2.0]
	_ = arr[1.5] // ERROR truncated
	_ = sl[100]
	_ = sl[-1] // ERROR negative index
	_ = cs[4] // ERROR out of range
	_ = str[4]
	_ = arr[i]
	_ = sl[1:0] // ERROR invalid slice indices
	_ = arr[:5] // ERROR out of bounds
	_ = sl[:5]
	_ = make([]int, 1.0)
	_ = make([]int, -1) // ERROR negative
	_ = make([]int, 10, 0) // ERROR len larger than cap
	_ = make([]int, i, 0)
	b := cs[0]
	_ = b
	//  ^ type: byte
}
