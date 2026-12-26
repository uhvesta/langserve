// Interfaces may name each other in the interfaces their methods return.
package p

type A interface {
	a() interface {
		AB
	}
}

type B interface {
	b() interface {
		AB
	}
}

type AB interface {
	a() interface {
		A
		B
	}
	b() interface {
		A
		B
	}
}

type T interface {
	m() interface{ T }
	E
}

type E interface {
	e() int
}

var n = T.m(nil).m().e()

func use(x AB) {
	r := x.a().b()
	_ = r.a()
}
