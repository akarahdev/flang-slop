# Question

When a function returns `impl Shape` ([Question 113](113_Where_impl_Trait_may_appear.md)), are two of its results the same type?

```flang
fn starter_shape() -> impl Shape { Circle { r = 1 } }

let mut s = starter_shape();
s = starter_shape();                       // same type?
let both: DfList(???) = [starter_shape(), starter_shape()];
let c: Circle = starter_shape();           // error either way: the type is hidden
```

# Research

- [Rust Reference: impl Trait, return position](https://doc.rust-lang.org/reference/types/impl-trait.html#abstract-return-types) — each function with `-> impl Trait` defines one opaque type; all calls to it (with the same generic arguments) return that type, so `s = starter_shape()` type-checks. Two different functions returning `impl Shape` have different types, even if both are `Circle` underneath.
- [Swift SE-0244, opaque result types](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0244-opaque-result-types.md) — same rule: the opaque type is identified by the function (and its generic arguments).

# Answers

## A. One hidden type per function

All results of `starter_shape()` share a type; it can be named as the function's result type, provisionally `@result(starter_shape)`, for a list's element type. Results of different functions are different types.

## B. A fresh type per call

Every call's result is its own type; `s = starter_shape()` is an error, and storing results together needs `dyn Shape`.

# Selected answer

**A, qualified.** Chosen 2026-12-13. The user's words: "it just has to enforce that they are all the same concrete type otherwise it needs to be dyn". Every return of a `-> impl Trait` function gives one concrete type, and all its results share that hidden type, so `s = starter_shape()` type-checks; a function whose results differ in type must return `dyn Trait`. Whether and how the hidden type can be named (provisionally `@result(f)`) is not chosen.
