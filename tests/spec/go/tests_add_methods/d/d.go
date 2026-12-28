package d

import (
	"example.com/tests_add_methods/a"
	"example.com/tests_add_methods/b"
)

var _ a.Shape = a.T{} // ERROR missing method Area
var _ a.Shape = b.U{} // ERROR missing method Area
