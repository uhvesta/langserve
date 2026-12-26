// Embedded interfaces: the same method twice is fine only with an identical signature.
package p

type A interface {
	M()
	N() int
}

type B interface {
	M()
	O()
}

type C interface {
	A
	B
}

type D interface{ M(int) }

type E interface {
	A
	D // ERROR duplicate method M with different signature
}

type F interface {
	M()
	M() // ERROR duplicate method
}

type G interface {
	G // ERROR interface embeds itself
}

type H interface {
	Next() H
	Each(func(H))
}

func use(c C) {
	var a A = c
	var b B = c
	var x C = a // ERROR missing O
	n := c.N
	_ = n
	//  ^ type: func() int
	_, _ = b, x
}
