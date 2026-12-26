// Type inference: typed arguments first, then the default type of the widest untyped constant kind.
package p

func Max[T int | float64 | rune](a, b T) T { return a }
func Id[T any](a T) T                      { return a }
func Two[T any](a, b T)                    {}

type F float64

func use(f F, x float64) {
	a := Max(1, 2)
	_ = a
	//  ^ type: int
	b := Max(1, 2.5)
	_ = b
	//  ^ type: float64
	c := Max('a', 1)
	_ = c
	//  ^ type: rune
	d := Max(x, 1)
	_ = d
	//  ^ type: float64
	e := Id(f + 1)
	_ = e
	//  ^ type: F
	Two(1, "a") // ERROR mismatched constant kinds
	Two(f, 2)
	Two(f, x) // ERROR x does not match F
	var i int
	Two(i, 1.5) // ERROR 1.5 truncated
	_ = Max(f, 1) // ERROR F does not satisfy without tilde
	g := Id[int8](1)
	_ = g
	//  ^ type: int8
	_ = Id[int8](200) // ERROR overflows int8
}
