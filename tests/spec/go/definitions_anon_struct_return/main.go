package p

func lookup() struct{ value, pointer int } {
	return struct{ value, pointer int }{}
}

type cache struct{}

func (c *cache) lookup() struct{ value, pointer int } {
	return struct{ value, pointer int }{}
}

func use(c *cache) {
	v := lookup().value
	//            ^ def: 3
	_ = v
	//  ^ type: int
	p := lookup().pointer
	//            ^ type: int
	p2 := lookup().pointer
	//             ^ def: 3
	cv := c.lookup().value
	//               ^ def: 9
	cp := c.lookup().pointer
	//               ^ type: int
	cp2 := c.lookup().pointer
	//                ^ def: 9
	_, _, _, _, _, _ = p, p2, cv, cp, cp2, v
}
