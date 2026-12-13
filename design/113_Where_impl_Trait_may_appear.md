# Question

Where may `impl Trait` be written, besides the compile-time binding of [Question 028](028_Comptime_impl_binding.md)?

Today `comp api: impl PlatformApi = ...` is decided: the value is chosen at compile time, must implement the trait, and only the trait's members are visible through it. Nothing is decided for runtime parameters, results, or variables. In every option here, `impl Trait` names *one concrete type chosen at compile time*; values of different types behind the same `impl Trait` need dynamic dispatch, which is [Question 114](114_Dynamic_dispatch.md).

# Research

- [Rust Reference: impl Trait](https://doc.rust-lang.org/reference/types/impl-trait.html) — in argument position, `impl Trait` is an anonymous generic parameter; in return position, it is one hidden concrete type that the function chooses ("opaque"), and every return path must give the same type.
- [Rust RFC 1522, conservative impl Trait](https://rust-lang.github.io/rfcs/1522-conservative-impl-trait.html) — introduced return position: callers see only the trait, so the function can change its concrete type without breaking them.
- [Rust RFC 1951, expand impl Trait](https://rust-lang.github.io/rfcs/1951-expand-impl-trait.html) — added argument position as shorthand for `fn f<T: Trait>(x: T)`, and argued that one keyword should mean "some type implementing Trait" in both positions.
- [Swift SE-0244, opaque result types](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0244-opaque-result-types.md) — `some Shape` as a result: the callee picks the type, the caller sees only the protocol. Swift's argument for the feature is hiding a long concrete type (lazy collection chains) without paying for boxing.
- [Swift SE-0341, opaque parameter declarations](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0341-opaque-parameters.md) — `some P` as a parameter is sugar for an unnamed generic parameter, like Rust's argument position.
- [Question 082](082_Bounds_on_compile_time_type_parameters.md) (pending) — whether a type parameter must name the traits its body uses. `impl Trait` in a parameter is such a bound by construction.

On DiamondFire a function generic over a type has to be specialized: an `inline fn` is expanded per call; a plain `fn` would become one DiamondFire function per concrete type used.

# Answers

## A. Only compile-time bindings

`impl Trait` stays as Question 028 has it. Generic runtime functions use `comp T: type` parameters (with whatever bound syntax Question 082 picks).

## B. Also parameters

`x: impl Shape` in a parameter is an unnamed, inferred type parameter bounded by `Shape`. Each call site's concrete type gives its own specialization. Inside, only `Shape`'s members (and its supertraits') are usable on `x`.

```flang
comp Shape = trait { fn area(self: Self) -> DfNum; };

fn describe(p: Player, s: impl Shape) {
    p.send("area {s.area()}");
}

describe(p, Circle { r = 2 });   // describe for Circle
describe(p, Rect { w = 1, h = 3 });   // describe for Rect
```

## C. Parameters and results

B, plus `-> impl Shape`: the function picks one concrete type, and callers see only `Shape`. All returns in one function must give the same type (a `comp if` picks one branch before the check).

```flang
fn starter_shape() -> impl Shape { Circle { r = 1 } }

let s = starter_shape();
s.area();      // fine
s.r;           // error: `starter_shape`'s result is only known to implement `Shape`
```

## D. Everywhere a type goes

C, plus `let`, fields, and collection elements: `let s: impl Shape = Circle { r = 1 };` hides the concrete type from the rest of the function, and a struct field `shape: impl Shape` makes the struct generic over it.

# Selected answer

**C.** Chosen 2026-12-13. `impl Trait` may also be written as a parameter type, where it is an unnamed type parameter inferred from each call and bounded by the trait, and as a result type, where the function picks one concrete type that callers see only through the trait. It is not allowed in `let`, fields or collection elements.
