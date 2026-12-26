// General interfaces: what a term may be and which unions are illegal.
package p

type MyInt int
type Float interface{ ~float32 | ~float64 }

type A interface {
	~MyInt // ERROR underlying type of MyInt is int
}

type B interface {
	~error // ERROR interface in tilde term
}

type C interface {
	~int | MyInt // ERROR overlapping terms
}

type D interface {
	int | comparable // ERROR comparable in union
}

type E interface {
	int | interface{ M() } // ERROR method interface in union
}

type G interface {
	float32 | Float
}

type H interface {
	int
	string
}

func f[P any]() {
	type I interface {
		P // ERROR term cannot be a type parameter
	}
}

func h[T H](T) {}

func use() {
	h(1) // ERROR empty type set
}
