// Long fluent method chains must not trip declaration resolution depth limits.
package p

type Builder struct{}

func New() *Builder { return &Builder{} }
func (b *Builder) Step(int) *Builder { return b }
func (b *Builder) Done() int { return 1 }

func Use() {
	_ = New
	//  ^ type: func() *Builder
	b := New().
		Step(1).Step(2).Step(3).Step(4).Step(5).
		Step(6).Step(7).Step(8).Step(9).Step(10).
		Step(11).Step(12).Step(13).Step(14).Step(15).
		Step(16).Step(17).Step(18).Step(19).Step(20).
		Step(21).Step(22).Step(23).Step(24).Step(25).
		Step(26).Step(27).Step(28).Step(29).Step(30).
		Step(31).Step(32).Step(33).Step(34).Step(35).
		//                                  ^ type: func(int) *Builder
		    Done()
		//  ^ def: 8
	_ = b
	//  ^ type: int
}
