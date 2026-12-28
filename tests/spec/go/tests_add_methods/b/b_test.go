package b

import "example.com/tests_add_methods/a"

func (U) Area() int { return 1 }

var _ a.Shape = U{}
var _ a.Shape = a.T{} // ERROR missing method Area
var _ = a.T{}.Area()  // ERROR undefined
