// 6.4.2, 6.6: a field that is not accessible here does not hide the member type of the same name
package app;

import lib.Dto;

class Main {
    static Object f(String s) { return Dto.Kind.create(s); }
}
