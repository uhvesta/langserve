// Gap test (picocli / commons-io ByteOrder.BIG_ENDIAN.toString()):
// Known gap (definition site): javac records java.nio.ByteOrder, langserve resolves inherited java.lang.Enum.toString().
import java.nio.ByteOrder;

class Main {
    static String f() {
        return ByteOrder.BIG_ENDIAN.toString();
    }
}
