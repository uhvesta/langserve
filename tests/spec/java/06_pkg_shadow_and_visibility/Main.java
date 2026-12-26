// 6.5.2 & 6.6.1 & 8.2: dotted package.Class past shadowing prefix, wildcard visibility, uninherited private field
package p;

import java.lang.*;
import java.io.*;

class BaseWithPrivJava {
    private int java = 1;
}

class ShadowPkg {
    static class foo {}
}

class Main extends BaseWithPrivJava {
    void ok() {
        String s = java.lang.Long.toString(42L);
        int n = s.length();
          //^ type: int
    }

    void bad() {
        int x = java; // ERROR private access
    }
}
