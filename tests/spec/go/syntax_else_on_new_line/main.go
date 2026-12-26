// Semicolons: a newline after the closing brace ends the if statement.
package p

func use(x int) {
	if x > 0 {
	}
	else { // ERROR else must follow the brace
	}
}
