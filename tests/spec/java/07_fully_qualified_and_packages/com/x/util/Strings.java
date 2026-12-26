// 7.1 and 6.5 qualified names across nested packages
package com.x.util;

public class Strings {
    public static final class Joiner {
        public static String join(String a, String b) { return a + b; }
    }
    static class Hidden {}
}
