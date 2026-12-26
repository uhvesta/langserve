// 8.4.8.3 an overrider may throw fewer or narrower checked exceptions, and any unchecked one
import java.io.*;

class Base {
    void a() throws IOException {}
    void b() {}
    <E extends Exception> void c() throws E {}
    Base() throws Exception {}
}

interface Other {
    void a() throws FileNotFoundException;
}

class Good extends Base {
    Good() throws Exception {}
    @Override void a() throws FileNotFoundException, EOFException, IllegalStateException {}
    @Override void b() throws RuntimeException, Error {}
    @Override <X extends Exception> void c() throws X {}
}

class Bad extends Base {
    Bad() throws Throwable { super(); }
    @Override void a() throws Exception {} // ERROR broader checked exception
    @Override void b() throws IOException {} // ERROR new checked exception
}

abstract class Both extends Base implements Other { // ERROR even an abstract class is checked
    Both() throws Exception {}
}

class Clash extends Base implements Other { // ERROR inherited a throws more than Other allows
    Clash() throws Exception {}
}

class Fixed extends Base implements Other {
    Fixed() throws Exception {}
    @Override public void a() throws FileNotFoundException {}
}
