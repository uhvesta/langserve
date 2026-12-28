// 13.1 / 8.8.9: the outer instance of a library's inner class is no parameter of its constructor
import javax.swing.*;
import javax.swing.text.*;

class Main extends JComponent {
    class Acc extends AccessibleJComponent {
    }

    class Acc2 extends AccessibleJComponent {
        Acc2() { }
    }

    Object f(PlainDocument doc) {
        Object o = new AccessibleJComponent() { };
        return doc.new LeafElement(null, null, 0, 0);
    }

    Object bad(PlainDocument doc) {
        return doc.new LeafElement(doc, null, null, 0, 0); // ERROR one argument too many
    }
}
