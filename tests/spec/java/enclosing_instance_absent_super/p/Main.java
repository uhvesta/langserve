package p;

import javax.swing.JPanel;
import lib.missing.Panel;

// `Panel`, which is not at hand, is a `JPanel`, so an instance of it is there for the inner class.
class Main extends Panel {
    private final class Mine extends JPanel.AccessibleJPanel {}
}

class Known extends JPanel {
    private final class Mine extends JPanel.AccessibleJPanel {}
}

class Plain {
    private final class Mine extends JPanel.AccessibleJPanel {} // ERROR no-enclosing-instance
}
