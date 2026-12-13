# Question

Which traits and members can be used through a trait value ([Question 114](114_Dynamic_dispatch.md))?

Some members cannot work when the concrete type is unknown:

- a member without `self` (`fn new() -> Self`): there is no value to tell which type's `new` to run;
- `Self` outside the receiver (`fn add(self: Self, other: Self) -> Self`): with two `dyn` values the types may differ, and the result's type is unknown;
- a member with `comp` parameters: it is specialized per compile-time argument, so there is no single function to call;
- associated types and constants (`comp Out: type`): their value depends on the hidden type.

# Research

- [Rust Reference: dyn compatibility](https://doc.rust-lang.org/reference/items/traits.html#dyn-compatibility) — a trait is usable as `dyn` only if every method has a receiver, does not use `Self` except in the receiver, and has no type parameters; a method can opt out with `where Self: Sized`, which makes it unavailable on `dyn` but keeps the trait usable.
- [Rust RFC 255, object safety](https://rust-lang.github.io/rfcs/0255-object-safety.html) — why whole traits are rejected: the compiler would otherwise have to report a confusing error at every call instead of at the `dyn` type.
- [Swift SE-0309, unlock existentials for all protocols](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0309-unlock-existential-types-for-all-protocols.md) — Swift went the other way: any protocol can be an existential, and only the members that cannot work are unavailable on it, each reported where it is used.

# Answers

## A. Whole traits, Rust's rules

`dyn Trait` is an error unless every member works dynamically. A member can opt out with a marker (provisionally `@static_only`), making it unavailable through `dyn` but keeping the trait usable.

## B. Per member, Swift's rules

Any trait can be `dyn`. Members that cannot work dynamically are simply unavailable on a `dyn` value; using one is an error at that call, naming the reason.

```flang
comp Shape = trait {
    fn area(self: Self) -> DfNum;
    fn unit() -> Self;                 // fine in the trait
};
let s: dyn Shape = Circle { r = 2 };
s.area();          // fine
// dyn Shape.unit() → error: `unit` has no `self`, so a `dyn Shape` cannot pick a type for it
```

## C. Per member, with `Self` arguments checked at runtime

B, but members taking `Self` in other positions are allowed: `a.eq(b)` on two `dyn Equality` values checks at runtime that both have the same type and fails (or returns a fallback) otherwise.

# Selected answer

**A.** Chosen 2026-12-13. `dyn Trait` is an error unless every member of the trait works dynamically; a member can opt out with a marker, which makes it unavailable through `dyn` and keeps the trait usable.
