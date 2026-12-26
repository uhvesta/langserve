// If and for statements: conditions must have a boolean underlying type.
package p

type B bool

func use(x B, n int, p *bool) {
	if x {
	}
	for x {
		break
	}
	if n { // ERROR non-boolean condition
	}
	for n := 0; n; n++ { // ERROR non-boolean condition
	}
	if p { // ERROR pointer condition
	}
	if *p {
	}
	if y := n; y { // ERROR non-boolean condition
	}
}
