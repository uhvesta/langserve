// 7.7 readability follows the requires directives, including transitive ones
package app;

import java.sql.Connection;
import java.util.logging.Logger;
import javax.swing.JPanel; // ERROR module java.desktop is not read

class Main {
    Connection c;
    Logger log;
}
