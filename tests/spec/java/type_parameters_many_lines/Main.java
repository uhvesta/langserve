import java.util.List;

interface Info {}

interface Item<I extends Info> {}

interface Table<I extends Info, R extends Item<I>> {}

interface Description<I extends Info, V> {}

abstract class Dialog<ParamInfo extends Info,
                      Method extends CharSequence,
                      Visibility,
                      Descriptor extends Description<ParamInfo, Visibility>,
                      TableItem extends Item<ParamInfo>,
                      TableModel extends Table<ParamInfo, TableItem>>
  extends Thread {
}

class NoParams {}

// All six belong to the class, also where they stand on lines of their own.
class Main extends Dialog<Info, String, String, Description<Info, String>, Item<Info>, Table<Info, Item<Info>>> {
    NoParams<String> bad; // ERROR wrong-type-args
}
