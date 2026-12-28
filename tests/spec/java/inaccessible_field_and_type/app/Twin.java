package app;

import lib.Dto;

class Twin {
    static int f(Dto d) { return d.count; } // ERROR protected, and no type is called so
}
