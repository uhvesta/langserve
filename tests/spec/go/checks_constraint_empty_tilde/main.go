package p

type A int

type C interface {
	~A // ERROR invalid use of ~
}

func f[_ C]()            {}
func g[_ interface{ C }]() {}
func h[_ C | int]()      {}

var (
	_ = f[int] // ERROR
	_ = g[int] // ERROR
	_ = h[int]
)
