package work

type Workspace struct{ Name string }

func (w *Workspace) Open(root string) error { return nil }

func Only() int { return 1 }

type A struct{}

func (A) Close() {}

type B struct{}

func (B) Close() {}
