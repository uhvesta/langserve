// 8.4.8.3 overriding may not weaken access, and static and instance methods do not mix
class Base {
    public void open() {}
    protected void half() {}
    void pkg() {}
    private void mine() {}
    static void stat() {}
    void inst() {}
    final void done() {}
    static void hideFinal() {}
    static final void sealedStatic() {}
}

class Good extends Base {
    @Override public void open() {}
    @Override public void half() {}
    @Override protected void pkg() {}
    int mine() { return 0; }
    static void stat() {}
    static void hideFinal() {}

    void done(int i) {}
}

class Bad extends Base {
    void open() {} // ERROR weaker access
    private void half() {} // ERROR weaker access
    private void pkg() {} // ERROR weaker access
    void stat() {} // ERROR instance cannot override static
    static void inst() {} // ERROR static cannot hide instance
    void done() {} // ERROR final method
    static void sealedStatic() {} // ERROR final static cannot be hidden
}

class Anno extends Base {
    @Override // ERROR private methods are not overridden
    void mine() {}
}
