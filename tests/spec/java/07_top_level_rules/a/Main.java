// 7.6 top level types: duplicates, public type file names and illegal modifiers
package a;

public class Other {} // ERROR public type in a differently named file
class Dup {}
interface Dup {} // ERROR duplicate class
private class Hidden {} // ERROR private top level
static class Stat {} // ERROR static top level
protected interface Prot {} // ERROR protected top level
abstract class Fine {}
