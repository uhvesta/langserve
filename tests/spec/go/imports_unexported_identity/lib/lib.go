// Types with unexported members.
package lib

type S struct{ x int }

type I interface{ m() }

type E struct{ X int }

type Base struct{}

func (Base) m() {}
