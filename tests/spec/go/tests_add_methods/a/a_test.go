package a

func (T) Area() int { return helper }

const helper = 2

var _ Shape = T{}
var _ Shape = &T{}
var _ = T{}.Area()
