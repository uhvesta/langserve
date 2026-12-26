// Break, continue and fallthrough: where each is permitted.
package p

func a(x int) {
	break // ERROR break outside loop
}

func b() {
	continue // ERROR continue outside loop
}

func c(x int) {
	switch x {
	case 1:
		fallthrough
	case 2:
		if x > 0 {
			fallthrough // ERROR fallthrough not last
		}
	case 3:
		fallthrough // ERROR cannot fallthrough final case
	}
}

func d(x any) {
	switch x.(type) {
	case int:
		fallthrough // ERROR fallthrough in type switch
	case string:
		break
	}
}

func e(x int) {
	for range 3 {
		switch x {
		case 0:
			continue
		case 1:
			break
		case 2:
		L:
			fallthrough
		default:
			goto L // ERROR jumps into another case block
		}
	}
}
