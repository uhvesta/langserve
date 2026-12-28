package p;

import lib.missing.libdraw;

// The import names a class, whatever letters it is written in, so the name is one that is not at hand.
class Main {
    int m(byte[] in) {
        int n = libdraw.size(in);
        return n + libother.size(in); // ERROR undefined
    }
}
