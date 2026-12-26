// 7.5.1 two single-type imports of one simple name clash, repeating one import does not
import p.Item;
import p.Item;
import q.Item; // ERROR a type with this name is already imported
import java.util.List;
import java.util.*;
import java.util.Missing; // ERROR no such type

class Main {
    List<String> items;
}
