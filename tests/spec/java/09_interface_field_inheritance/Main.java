// 9.3 fields reached through several interface paths are one field, different ones clash
interface Root { String TAG = "root"; }
interface Left extends Root {}
interface Right extends Root {}
interface Other { String TAG = "other"; }

class Diamond implements Left, Right {
    String s = TAG;
             //^ def: 2
}

class Clash implements Left, Other {
    String s = TAG; // ERROR ambiguous
    String t = Other.TAG;
}

interface Own extends Left, Other {
    String TAG = "own";
    default String f() { return TAG; }
}

class UsesOwn implements Own {
    String s = TAG;
             //^ def: 18
}
