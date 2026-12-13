# Question

May a trait value require several traits, `dyn A + B`?

[Question 028](028_Comptime_impl_binding.md) already allows `impl A + B` for compile-time bindings, and [Question 029](029_Composite_trait_member_collisions.md) requires naming the trait when both have a member of the same name. With dynamic function names ([Question 115](115_Trait_values_on_DiamondFire.md)), a call to `A.f` or `B.g` uses the same stored type name, so combining traits costs nothing at runtime.

# Research

- [Rust Reference: trait objects](https://doc.rust-lang.org/reference/types/trait-object.html) — Rust allows only one non-auto trait in a `dyn` (plus auto traits like `Send`); the workaround is a new trait requiring both, implemented for every type that has both. The limit comes from Rust's single vtable pointer, which a stored type name does not have.
- [Swift: protocol composition](https://docs.swift.org/swift-book/documentation/the-swift-programming-language/protocols/#Protocol-Composition) — `any Named & Aged` is allowed directly.
- [Go spec: interface types](https://go.dev/ref/spec#Interface_types) — an interface can embed others; a combined one is a new named interface.

# Answers

## A. Yes, `dyn A + B`

Any number of traits, each passing [Question 116](116_Which_traits_can_be_trait_values.md)'s rules. A value converts if its type implements all of them. Name clashes follow Question 029.

```flang
let mut things: DfList(dyn Shape + Named) = [Circle { r = 2 }];
for t in things { p.send("{t.name()}: {t.area()}"); }
```

## B. One trait per `dyn`

Combining needs a new trait requiring both, as in Rust; types must implement that trait too.

```flang
comp NamedShape = trait: Shape + Named {};
```

# Selected answer

**A.** Chosen 2026-12-13. `dyn A + B` requires every listed trait; members with the same name need the trait named, as Question 029 decided.
