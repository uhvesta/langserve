// Slice expressions: result types for strings, arrays, pointers and full slices.
package p

type S string
type B []byte
type A [4]int

func use(s S, b B, a A, p *A, m map[int]int) {
	x := s[1:]
	_ = x
	//  ^ type: S
	y := b[:2:3]
	_ = y
	//  ^ type: B
	z := a[1:]
	_ = z
	//  ^ type: []int
	w := p[:]
	_ = w
	//  ^ type: []int
	const c = "hello"
	v := c[1:3]
	_ = v
	//  ^ type: string
	_ = s[1:2:3] // ERROR 3-index slice of string
	_ = b[::1] // ERROR middle index required
	_ = m[1:] // ERROR cannot slice map
	_ = a[3:2] // ERROR invalid indices
	_ = a[:5] // ERROR out of range
	_ = b[2:1:3] // ERROR invalid indices
}
