// 7/8 unresolved java.* supertype and non-generic method return type given type arguments
class Plain {}

interface BadSuper extends java.util.NonExistentPkg.Foo {} // ERROR package does not exist

interface BadRet {
    Plain<String> make(); // ERROR type Plain does not take parameters
}
