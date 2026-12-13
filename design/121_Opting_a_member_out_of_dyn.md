# Question

How is a trait member marked as unavailable through `dyn`?

[Question 116](116_Which_traits_can_be_trait_values.md) decided that a trait can be `dyn` only if every member works with an unknown type, and that a member can opt out with a marker. The marker's spelling is open. Without it, a trait with a constructor (`fn unit() -> Self`) or a `comp` parameter could never be `dyn`.

# Research

- [Rust Reference: dyn compatibility](https://doc.rust-lang.org/reference/items/traits.html#dyn-compatibility) — the opt-out is `where Self: Sized`: a `dyn` value has no compile-time size, so the bound excludes it. It works but reads as a puzzle; the reason is about sizes, not dispatch.
- flang's existing markers are `@`-builtins (`@lang`, `@dfir`, `@import`); compile-time-only code is marked with `comp`.

# Answers

## A. An `@static` marker on the member

```flang
comp Shape = trait {
    fn area(self: Self) -> DfNum;
    @static fn unit() -> Self;
};
```

## B. A `where Self: Static` bound

A std marker trait `Static` that only concrete types implement (no `dyn` type does), written as a bound on the member, as Rust does with `Sized`. Needs member-level `where` clauses, which flang does not have yet.

## C. Automatic

No marker: any member that cannot work dynamically is left out of `dyn` silently, and only used members are reported. This reverses Question 116's A toward its B.

# Selected answer

**A.** Chosen 2026-12-13. A member marked `@static` is unavailable through `dyn`, and does not stop the trait from being `dyn`.
