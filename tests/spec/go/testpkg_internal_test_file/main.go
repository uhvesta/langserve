// Test files of the same package see unexported names; ordinary files do not see test declarations.
package p

type counter struct{ n int }

func (c *counter) inc() { c.n++ }

var x = helper // ERROR declared only in the test file
