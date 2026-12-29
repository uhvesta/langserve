import lib.Message;

import java.util.List;

// The superclass of the messages is not at hand; still none of them is another one that is final, and one that takes just
// what is given is chosen.
class Main {
    static final class Sinks extends Message {}

    static final class Logs extends Message {}

    static class Open extends Message {}

    static class Wide extends Message {}

    interface Rpc {
        List<Sinks> list(Sinks m);

        List<Logs> list(Logs m);

        List<Wide> list(Wide m);

        List<Open> list(Open m);
    }

    void ok(Rpc rpc, Logs logs, Open open) {
        List<Logs> a = rpc.list(logs);
        List<Open> b = rpc.list(open);
    }

    void no(Rpc rpc, Logs logs, Open open) {
        List<Sinks> a = rpc.list(logs); // ERROR
        List<Sinks> b = rpc.list(open); // ERROR
    }
}
