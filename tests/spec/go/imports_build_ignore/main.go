package main

import "example.com/c/missing_real" // ERROR cannot find package

func f() { _ = missing_real.Run }
