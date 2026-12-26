// A _test package imports the package and sees only exported names, plus exports from in-package tests.
package p

type T struct{ Pub, priv int }

func New() T { return T{} }

const secret = 1
