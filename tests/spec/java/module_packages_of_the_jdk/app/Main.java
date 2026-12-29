package app;

import java.awt.datatransfer.DataFlavor;
import java.rmi.Remote;
import java.awt.Color; // ERROR
import java.util.prefs.Preferences; // ERROR
import javax.management.ObjectName;
import javax.naming.Name; // ERROR

// `java.management.rmi` passes on `java.rmi` and `java.management`, though not `java.naming`.
class Main {
    DataFlavor flavor;
    Remote remote;
    ObjectName name;
}
