// Redeclarations in a second file.
package p

var A = 2 // ERROR A redeclared

func B() {} // ERROR B redeclared

func (B) M() {} // ERROR M redeclared
