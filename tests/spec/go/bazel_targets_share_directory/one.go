// Two Bazel targets in one directory: each has its own main and run.
package main

func main() { println(run(1), shared) }

func run(n int) int { return n + "" } // ERROR mismatched types
