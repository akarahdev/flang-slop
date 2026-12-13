# Question

Can a trait with parameters or associated types be `dyn`?

[Question 093](093_Trait_parameters_and_result_types.md) gives traits parameters (`Mul(Rhs)`) and associated types (`comp Out: type`). A parameter is written by the user, so `dyn Mul(DfNum)` names one trait. An associated type is fixed by each implementation, so for an unknown type the result of `mul` is unknown, unless the `dyn` type fixes it.

[Question 116](116_Which_traits_can_be_trait_values.md)'s rules list associated types among what does not work dynamically.

# Research

- [Rust Reference: trait objects](https://doc.rust-lang.org/reference/types/trait-object.html) — `dyn Iterator<Item = u32>` is allowed: every associated type must be given in the `dyn` type, and only implementations with that value convert.
- [Swift SE-0353, constrained existential types](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0353-constrained-existential-types.md) — `any Collection<Int>` fixes the primary associated type, for the same reason.

# Answers

## A. Parameters yes, associated types fixed in the type

`dyn Mul(DfNum, Out = V2)`; trait parameters are written as usual, and every associated type must be given. A value converts only if its implementation's associated types match.

```flang
comp Source = trait { comp Item: type; fn next(mut self: Self) -> Option(Item); };
let mut sources: DfList(dyn Source(Item = DfNum)) = [counter, dice];
```

## B. Parameters yes, associated types no

A trait with an associated type cannot be `dyn` (unless the member using it opts out).

## C. Neither

Only traits without parameters or associated types can be `dyn`.

# Selected answer

**A.** Chosen 2026-12-13. A `dyn` type writes the trait's parameters as usual and must give every associated type (`dyn Source(Item = DfNum)`); only implementations with those associated types convert.
