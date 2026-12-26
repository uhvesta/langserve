// Type parameters came with 1.18.
package p

type S[T any] struct{} // ERROR type parameter requires go1.18 or later

var s S[int] // ERROR type instantiation requires go1.18 or later

type I interface {
	int // ERROR embedding non-interface type int requires go1.18 or later
}

func use() I { return struct{}{} }

func three(a []int) *[2]int { return (*[2]int)(a) }
func four(a []int) [2]int   { return [2]int(a) } // ERROR conversion of slice to array requires go1.20 or later
