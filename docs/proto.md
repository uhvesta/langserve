# .proto files and what is generated from them

A `.proto` file declares names once, and a generator writes them down again in every language. For whoever reads the code both are
the same thing: one goes from a use to the declaration or to the generated source, and "who uses this field" means everywhere.

## What is indexed
`.proto` is a language of its own (`Lang.Proto`, `engine/plain/proto.blood`), one of the plain ones: declarations are symbols of the
index (message, enum, value, field, oneof, group, extension, service, rpc), names used elsewhere go into `uses`, imports and the file
options that generators read (`java_package`, `go_package`, ...) into `imports`. A name is searched as protoc does it, from the
innermost scope outwards, in the files that the imports lead to. An import is looked for next to the importing file and in every
directory above it, then as the only file whose path ends that way. Reported is only what protoc certainly refuses: syntax, a name or
number given twice, a type that no import declares although every import was found.

Nothing about generated code is stored. A file knows only its own text, and the link follows from both sides' names.

## How one side finds the other
For each language there is one function that writes down what its generator makes of a `.proto` file: a list of
(path of the generated declaration, number of the `.proto` symbol). `Order.order_id` gives for Go `Order.OrderId`, `Order.GetOrderId`;
for Java `Order.getOrderId`, `Order.Builder.setOrderId`, `OrderOrBuilder.getOrderId` and so on. The rules are those of the
generators' documentation, and the tests compare with their real output. All questions read this one list:

- **Generated to `.proto`.** Generated files say where they come from: `// source: shop/v1/shop.proto`. (prost names only the package,
  gRPC for Python and `.pyi` files the module; there the file's name leads on.) `.proto` files whose path ends that way are candidates;
  the one closest to the generated file wins, but only when its list has the declaration. No header, no entry in the list: no link.
- **`.proto` to generated.** The index is asked for the top names in the list (a hash lookup), and files whose header leads back
  to this `.proto` file are its generated files. In them the declarations with the listed paths are looked up.

Both are worked out when asked and remembered for the question, never for the whole workspace. Without `.proto` files in the
index every step ends at the first test (`x.protos` is empty).

## What the questions answer
- **Definition** of a use resolves as always, in its own language, to the generated declaration. If that is linked, the answer is two
  places: the `.proto` declaration, then the generated one. In the MCP and command line answers each line says which it is. From within
  a `.proto` file, a type leads to its declaration; on a declaration, to itself and to what is generated for it.
- **References** first find the `.proto` declaration, then all that is generated for it, then the uses of any of them in one pass
  over the files that mention one of the names, plus the uses in `.proto` files, plus Python's strings (`HasField("x")`,
  `ClearField`, `WhichOneof`) and constructor keywords. So the start does not matter. Uses inside generated files are left out
  unless asked for (`generated`): those are files with a generator's header, whose text the search has read anyway.
- **Hover** shows the generated declaration, and the comment of the `.proto` when the generated one has none.
- **Rename** is refused when the name is linked: the generated files would have to be made anew, and `.proto` names are API.

## Without generated code
Then there is nothing to resolve to, and the types of all that follows would be lost. So what the generator would write is made from
the `.proto` file as declarations without bodies, and enters the index as an external file in memory where the real one would be found
(Java by package, Python as `x_pb2.pyi` beside or in place of `x_pb2.py`, Go by `go_package` within a module of the workspace, Rust where
`include_proto!` reads it). Such a file is never shown: a definition in it answers with the `.proto` place alone. It exists only
where the real one is missing.

## What a kept answer rests on
Kept between runs are results of checks only, and definitions and references are always worked out from the index. A check of a
`.proto` file rests on the names it mentions, like every other: names of `.proto` files are in the sums of declared names, with the
shortest reach (they make no type of another language different). Made files are not part of the workspace; what makes them is, so a
change of a `.proto` file counts for its made declarations as a change of the types themselves. What a session remembers (hovers,
answers found ahead) is dropped with every edit already.

## Decisions
1. One list per language, used in both directions, instead of a rule for each direction: they cannot disagree.
2. The link is proven by the header and the list, not guessed from names alone. A class that looks generated but has no header stays
   what it is.
3. A field of a oneof is a member of the message (as in protobuf), and in Rust and Go also the variant or wrapper type.
4. Methods that every message has (`newBuilder`, `Reset`, `SerializeToString`) are linked to nothing.
