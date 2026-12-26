// Two packages may each have a method m: one does not hide the other.
package main

import (
	"example.com/c/a"
	"example.com/c/b"
)

func main() {
	b.F(b.T{})
	b.F(a.T{}) // ERROR missing method m
}
