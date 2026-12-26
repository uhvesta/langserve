// Selectors: the same field reached twice at one depth is ambiguous, even from one type.
package p

type Core struct{ V int }

func (Core) Ping() {}

type L struct{ Core }
type R struct{ Core }

type D struct {
	L
	R
}

type E struct {
	D
	Core
}

type Pinger interface{ Ping() }

func use(d D, e E) {
	_ = d.V // ERROR ambiguous
	d.Ping() // ERROR ambiguous
	d.L.Ping()
	_ = e.V
	e.Ping()
	var p Pinger = e
	var q Pinger = d // ERROR no Ping in method set
	_, _ = p, q
}
