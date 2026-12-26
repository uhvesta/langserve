// 7.7 a module reads java.base implicitly and other modules only when required
module app {
    requires java.sql;
}
