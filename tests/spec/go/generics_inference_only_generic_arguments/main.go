// Generic functions as arguments are worked out along with the call; something has to say of what.
package p

func f(func(int))   {}
func g[P any](P)    {}
func h[P any]() P   { panic(0) }

func d[P any](...func(P)) {}

func e[P any](func() P, func(P)) {}

func one() int { return 1 }

func _() {
	d(f)
	d(f, g)
	d(g, g, f)
	d(g, g, g) // ERROR cannot infer P
	e(one, g)
	e(h, g) // ERROR cannot infer P
	e(h, func(string) {})
}

var v = g // ERROR cannot use generic function g without instantiation

func _() {
	v = g
}
