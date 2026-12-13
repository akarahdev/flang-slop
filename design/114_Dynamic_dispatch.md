# Question

Does flang have runtime values of "some type implementing a trait", whose concrete type is only known at runtime, and how are they written?

Today a list can hold only one type, and code that handles several types must write a `union` and `match` on it (as `AnyEntity` does for entities, [Question 105](105_DiamondFire_entity_types.md)). A trait value would let a `DfList` hold circles and rectangles together and call `area()` on each, with each call going to that value's own implementation.

# Research

- [Rust Reference: trait objects](https://doc.rust-lang.org/reference/types/trait-object.html) — `dyn Trait` is a value of an unknown type implementing `Trait`; it is a pointer to the data plus a pointer to a table of the type's method implementations (a vtable). The `dyn` keyword was added ([RFC 2113](https://rust-lang.github.io/rfcs/2113-dyn-trait-syntax.html)) because a bare trait name in type position was easy to confuse with a concrete type or with `impl Trait`.
- [Swift SE-0335, introduce existential `any`](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0335-existential-any.md) — Swift made `any Shape` mandatory for the same reason: a bare protocol name looked like a cheap concrete type but boxed its value and dispatched dynamically. Swift pairs it with `some Shape` (one hidden type, static).
- [Russ Cox, Go Data Structures: Interfaces](https://research.swtch.com/interfaces) — Go's interface values are a pair (table of methods for the dynamic type, data); the method table is built per (interface, type) pair. Go has no other kind of generic bound until 1.18, so every interface use is dynamic.
- [Wadler and Blott, How to make ad-hoc polymorphism less ad hoc (POPL 1989)](https://dl.acm.org/doi/10.1145/75277.75283) — type classes compiled by passing a "dictionary" of method implementations; a trait value is that dictionary packed with the data.
- [Läufer, Type classes with existential types (JFP 1996)](https://doi.org/10.1017/S0956796800001817) — packing a value with its class dictionary gives a first-class "some type in class C" value, Haskell's existential types.
- DiamondFire: Call Function's name may contain `%var(...)`, read when the block runs (`DynamicCodeData.getDynamicFunction` in the server source), so a call can pick its function at runtime.

# Answers

## A. No trait values

Runtime polymorphism is a `union` plus `match`, written by hand. `impl Trait` stays static ([Question 113](113_Where_impl_Trait_may_appear.md)).

```flang
comp AnyShape = union { Circle: Circle, Rect: Rect };
fn area(s: AnyShape) -> DfNum { match s { .Circle(c) => c.area(), .Rect(r) => r.area() } }
```

## B. `dyn Trait`

A type `dyn Shape` holds a value of any type implementing `Shape`; calls on it go to that type's implementation at runtime.

```flang
let mut shapes: DfList(dyn Shape) = [Circle { r = 2 }, Rect { w = 1, h = 3 }];
for s in shapes { p.send("area {s.area()}"); }
```

## C. `any Trait`

B, spelled as Swift does, reading as "any shape". If [Question 113](113_Where_impl_Trait_may_appear.md) keeps `impl Trait`, the pair is `impl Shape` (one type, static) and `any Shape` (any type, dynamic).

## D. A bare trait name

`DfList(Shape)` with no keyword: a trait in type position means a trait value. Shorter, but it is the spelling Rust and Swift both moved away from.

# Selected answer

**B.** Chosen 2026-12-13. `dyn Trait` is a type holding a value of any type implementing the trait; method calls on it run that type's implementation, chosen at runtime.
