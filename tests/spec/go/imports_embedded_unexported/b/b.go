package b

import "example.com/c/a"

type T struct{ a.T }

func (T) m() {}

func F(i interface {
	m()
	a.I
}) {
	i.m()
}
