// What is wrong with an operator is said at the operand it is about, which may be lines below.
package main

func main() {
	var r rune
	var s []int
	var t string
	_ = r > 1 &&
		r == '_' +
			0x80 <= r // ERROR mismatched types untyped bool and rune
	_ = r ==
		t // ERROR mismatched types rune and string
	_ = s == // ERROR slice can only be compared to nil
		s
	_ = r == // no error here
		nil // ERROR mismatched types rune and untyped nil
	_ = r + // ERROR mismatched types rune and string
		t
}
