package a

type T struct{}

func (T) m() {}

type I interface{ m() }
