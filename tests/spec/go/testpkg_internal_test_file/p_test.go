// In-package test file.
package p

import "testing"

const helper = 1

func TestInc(t *testing.T) {
	c := counter{}
	c.inc()
	var n = c.n
	//  ^ def: 11
	_ = n
	//  ^ type: int
	var s string = c.n // ERROR int is not string
	t.Log(s)
}
