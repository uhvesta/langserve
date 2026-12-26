// 7.7 module declarations: unknown modules, empty packages and duplicate directives
module bad {
    requires java.sql;
    requires java.sql; // ERROR duplicate requires
    requires no.such.module; // ERROR module not found
    exports p;
}
