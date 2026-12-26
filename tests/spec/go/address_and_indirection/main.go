// Address operators: what is addressable.
package p

type T struct{ a [2]int }

func get() T         { return T{} }
func sl() []int      { return nil }
func ptr() *T        { return nil }
const c = 1
var m map[int]T

func use(x T, s string) {
	_ = &x
	_ = &x.a
	_ = &x.a[1]
	_ = &sl()[0]
	_ = &ptr().a
	_ = &(T{})
	_ = &[]int{1}
	_ = &get() // ERROR not addressable
	_ = &get().a // ERROR not addressable
	_ = &m[0] // ERROR map element
	_ = &m[0].a // ERROR field of map element
	_ = &s[0] // ERROR string byte
	_ = &c // ERROR constant
	_ = &use // ERROR function is not addressable
	_ = &[2]int{}[0] // ERROR element of literal array
	_ = &[]int{1}[0]
	_ = get().a[:] // ERROR slicing unaddressable array
	b := x.a[:]
	_ = b
	//  ^ type: []int
	_ = [2]int{}[1]
}
