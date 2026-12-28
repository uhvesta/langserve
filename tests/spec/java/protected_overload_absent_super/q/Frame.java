// 15.12.2.1: a class from a library that is not there may declare another, public `service`
package q;

import lib.missing.*;

public abstract class Frame extends Servlet {
    @Override protected void service(HttpRequest r) {}
    protected void own(HttpRequest r) {}
}
