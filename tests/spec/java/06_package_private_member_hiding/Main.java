// 6.6 package-private inherited member hiding and protected overload filtering across packages
import p.Base;

class Sub extends Base {
    public String pkgMethod() {
        return "unrelated";
    }
}

class Main {
    void use(Base b) {
        String s = b.pick("a");
        String t = b.pick("a", "b");
    }
}
