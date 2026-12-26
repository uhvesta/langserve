// Exported identifiers: only capitalised package-level names, fields and methods cross packages.
package p

import "example.com/c/lib"

func use() {
	v := lib.New()
	var n = v.Name
	_ = n
	//  ^ type: string
	//
	_ = v.secret // ERROR unexported field
	v.hidden() // ERROR unexported method
	v.Visible()
	_ = lib.limit // ERROR unexported constant
	var t lib.inner // ERROR unexported type
	_ = t
	p := v.Get()
	_ = p.Public
	//
}
