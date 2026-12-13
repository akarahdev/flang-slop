# Question

Can code get the concrete value back out of a `dyn Trait` ([Question 114](114_Dynamic_dispatch.md)), and how?

The stored type name ([Question 115](115_Trait_values_on_DiamondFire.md)) makes a runtime check cheap: compare it with a type's name. The entity types already narrow the same way: `AnyEntity.as_kind(K) -> Option(K)` ([Question 105](105_DiamondFire_entity_types.md)).

# Research

- [Rust std: `Any::downcast_ref`](https://doc.rust-lang.org/std/any/trait.Any.html) — Rust narrows only through the separate `Any` trait, returning `Option<&T>`; a `dyn Shape` cannot be downcast unless `Shape` requires `Any`, on purpose, so that a trait stays the only interface.
- [Swift: type casting](https://docs.swift.org/swift-book/documentation/the-swift-programming-language/typecasting/) — `shape as? Circle` gives an optional, and `switch shape { case let c as Circle: ... }` matches on the dynamic type.
- [Go spec: type switches](https://go.dev/ref/spec#Type_switches) — `switch s := shape.(type) { case Circle: ... }`, plus the checked assertion `c, ok := shape.(Circle)`.
- [Question 045](045_Enums_and_tagged_unions.md) — `match` is already exhaustive for unions; a `dyn` value's set of types is open in the language (any file may add an implementer), so a `match` on one would need a `_` arm.

# Answers

## A. No way back

The trait is the only interface; code that needs the type uses a union instead.

## B. A checked conversion

`s.as_type(Circle) -> Option(Circle)` on every `dyn` value, as entities do with `as_kind`.

```flang
if let .Some(c) = s.as_type(Circle) { p.send("radius {c.r}"); }
```

## C. Checked conversion and type match

B, plus `match` arms on types, with a required `_` arm:

```flang
match s {
    Circle as c => p.send("radius {c.r}"),
    Rect as r => p.send("{r.w} by {r.h}"),
    _ => p.send("some shape"),
}
```

# Selected answer

**B.** Chosen 2026-12-13. Every `dyn` value has a checked conversion, provisionally `s.as_type(Circle) -> Option(Circle)`. There is no match on types.
