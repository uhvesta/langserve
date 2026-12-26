// 7.5.1 a single-type import names a type, not a package or an unknown member
import p; // ERROR cannot import a package
import p.Nothing; // ERROR no such type
import p.Thing;
import p.Thing.*;

class Main {
    Thing t;
}
