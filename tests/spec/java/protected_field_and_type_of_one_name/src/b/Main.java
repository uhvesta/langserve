package b;

import a.Holder;

class Main extends Holder {
    void m() {
        // The field is open through `Main` only (JLS 6.6.2.1).
        Holder.Kind k = Holder.Kind.create("a");
        int no = Holder.Kind.create("a"); // ERROR type-mismatch
        Main.Kind.create("a"); // ERROR static-context
    }
}
