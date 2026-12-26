// A label a `break` names in vain counts as used.
package p

func f() {
L:
	;
	for {
		break L // ERROR invalid break label L
	}
M: // ERROR label M defined and not used
	for {
	}
}
