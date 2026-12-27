package a

import (
	"ex.com/b"
	"ex.com/rep"
)

func A() int { return b.B() + rep.R() }
