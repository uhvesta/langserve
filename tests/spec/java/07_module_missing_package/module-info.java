// 7.7.2 an exports directive must name a package of the module
module bad {
    exports nothing.here; // ERROR package is empty or missing
    exports p;
    opens p;
}
