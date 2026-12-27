package p

func lookup() struct{ value, pointer int } {
	return struct{ value, pointer int }{}
}

type cache struct{}

func (c *cache) lookup() struct{ value, pointer int } {
	return struct{ value, pointer int }{}
}

func namedLookup() (out struct {
	step  int
	value int
}) {
	return out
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
	ns := namedLookup().step
	//                  ^ def: 14
	ns2 := namedLookup().step
	//                   ^ type: int
	nv := namedLookup().value
	//                  ^ def: 15
	nv2 := namedLookup().value
	//                   ^ type: int
	_, _, _, _, _, _, _, _, _, _ = p, p2, cv, cp, cp2, v, ns, ns2, nv, nv2
}
