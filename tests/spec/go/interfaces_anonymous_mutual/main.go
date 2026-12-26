// The type checker lets interfaces name each other in the interfaces their methods return; the
// compiler does not when those have no names.
package p

type A interface { // ERROR invalid recursive type
	a() interface {
		AB
	}
}

type B interface { // ERROR invalid recursive type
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

type T interface { // ERROR invalid recursive type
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
