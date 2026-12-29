import tags.Tag;

@Tag({"one", "two"})
module m {
    exports tags;
    exports nosuch; // ERROR empty-package
}
