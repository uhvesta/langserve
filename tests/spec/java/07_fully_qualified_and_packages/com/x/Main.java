// 7.1 and 6.5 qualified names across nested packages
package com.x;

class Main {
    void f() {
        String s = com.x.util.Strings.Joiner.join("a", "b");
                                           //^ def: com/x/util/Strings.java:6
        com.x.util.Strings.Hidden h = null; // ERROR not public
        util.Strings t = null; // ERROR packages are not relative
        com.x.util.Missing m = null; // ERROR no such type
        java.util.List<java.lang.String> l = java.util.List.of(s);
    }
}
