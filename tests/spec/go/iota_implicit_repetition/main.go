// Iota: the index of the ConstSpec, with the previous expression list and type repeated.
package p

type Level uint8

const (
	a Level = iota * 100
	b
	c
	d // ERROR 300 overflows Level
)

const (
	x, y = iota, iota + 10
	_, _
	z, w
)

var arr [w]int
var ok [12]int = arr

const (
	k = iota
	s = "s"
	t
	u = iota
)

var str string = t
var num [u]int = [3]int{}

const (
	e, f = iota, iota
	g // ERROR one name for two expressions
)
