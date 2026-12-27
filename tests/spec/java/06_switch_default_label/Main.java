// 14.11: disallowed default labels in switch case elements
class SwitchDefaultBad {
    int badCaseDefault(Object o) {
        return switch (o) {
            case default -> 0; // ERROR default label not allowed here
        };
    }

    int badMultiDefault(Object o) {
        return switch (o) {
            case String s, default -> 0; // ERROR default label not allowed here
        };
    }
}
