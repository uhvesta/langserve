// 15.12.2: an overload chosen with arguments of an unknown type
import java.text.MessageFormat;

class Main {
    static String f(gone.Bundle b) {
        return MessageFormat.format(b.getString("k"), b.a(), b.b());
    }
}
