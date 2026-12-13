# Question

Does `dyn Shape` itself implement `Shape`, so that a `dyn Shape` can be passed where `impl Shape` is expected ([Question 113](113_Where_impl_Trait_may_appear.md))?

```flang
fn describe(p: Player, s: impl Shape) { p.send("area {s.area()}"); }

for s in shapes {          // shapes: DfList(dyn Shape)
    describe(p, s);        // allowed?
}
```

If yes, `describe` gets one more specialization, for `dyn Shape`, in which every `s.area()` is a dynamic call.

# Research

- [Rust Reference: trait objects](https://doc.rust-lang.org/reference/types/trait-object.html) — "the trait object type `dyn Trait` implements `Trait`" automatically, so generic code bounded by `Trait` accepts trait objects (for `?Sized` parameters).
- [Swift SE-0352, implicitly opened existentials](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0352-implicit-open-existentials.md) — Swift instead "opens" an `any P` when passed to a `some P` parameter: the generic function runs with the value's real type. Before this, `any P` did not conform to `P`, a long-standing complaint.

# Answers

## A. Yes, automatically

Every `dyn` type implements its traits (and their supertraits); a function taking `impl Shape` accepts it and is specialized for `dyn Shape`.

## B. No

`impl Shape` takes only concrete types; code holding a `dyn Shape` writes a second version or makes the parameter `dyn Shape`.

# Selected answer

**A.** Chosen 2026-12-13. Every `dyn` type implements its traits and their supertraits, so it can be passed where `impl Trait` is expected; the function is specialized for the `dyn` type, with dynamic calls inside.
