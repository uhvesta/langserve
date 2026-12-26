package main

func main() {
	println(run("two").n, shared)
	run(1) // ERROR cannot use 1 as string
	//^ def: 9
}

func run(s string) twice { return twice{len(s)} }

func again() {} // ERROR again redeclared in this block
