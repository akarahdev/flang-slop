# Question

How does a concrete value become a `dyn Trait` ([Question 114](114_Dynamic_dispatch.md)), and a `dyn Sub` become a `dyn Super` when `Sub` requires `Super` ([Question 094](094_Supertraits.md))?

On DiamondFire the conversion costs a block or two: it pairs the value with its type's name ([Question 115](115_Trait_values_on_DiamondFire.md)). Going from `dyn Display` to `dyn Entity` costs nothing, since the stored type name stays the same.

# Research

- [Rust Reference: type coercions, unsized coercions](https://doc.rust-lang.org/reference/type-coercions.html#unsized-coercions) — `&Circle` becomes `&dyn Shape` implicitly wherever the expected type is a trait object (a "coercion site": `let` with a type, arguments, returns, fields).
- [Rust RFC 3324, dyn upcasting coercion](https://rust-lang.github.io/rfcs/3324-dyn-upcasting.html) — `&dyn Sub` to `&dyn Super` is implicit too (stable since Rust 1.86).
- [Swift: existential types](https://docs.swift.org/swift-book/documentation/the-swift-programming-language/protocols/#Protocols-as-Types) — any value of a conforming type converts to `any P` implicitly.
- [Go spec: assignability](https://go.dev/ref/spec#Assignability) — a value is assignable to an interface type its type implements, with no conversion written.
- [Question 112](112_List_literals_as_runtime_lists.md) — a list literal already becomes a runtime list where a `DfList` is expected, a similar "the expected type decides" rule.

# Answers

## A. Implicit where a `dyn` is expected

Where the expected type is `dyn Shape` (a typed `let`, an argument, a result, a field, a list literal's element where a `DfList(dyn Shape)` is expected), a value of an implementing type converts. Upcasting is implicit the same way.

```flang
let mut shapes: DfList(dyn Shape) = [Circle { r = 2 }, Rect { w = 1, h = 3 }];
shapes.push(Circle { r = 5 });
fn largest(a: dyn Shape, b: dyn Shape) -> dyn Shape { if a.area() > b.area() { a } else { b } }
```

## B. Explicit conversion

A value converts only when written, provisionally `x as dyn Shape`; upcasting is implicit (it changes nothing at runtime).

```flang
shapes.push(Circle { r = 5 } as dyn Shape);
```

## C. Explicit everywhere

B, and upcasting is written too: `display as dyn Entity`.

# Selected answer

**A.** Chosen 2026-12-13. Where the expected type is a `dyn` type, a value of an implementing type converts implicitly, and so does a `dyn` of a trait requiring the expected ones.
