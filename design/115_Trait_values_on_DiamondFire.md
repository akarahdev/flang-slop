# Question

If flang has trait values ([Question 114](114_Dynamic_dispatch.md)), how does a DiamondFire build store one and call its methods?

A trait value needs two parts: which concrete type it holds, and that type's data. A method call must reach that type's implementation.

DiamondFire facts that matter:

- A whole program is compiled at once, so the compiler knows every type that implements a trait (a "closed world").
- Call Function's name may contain `%var(...)`, evaluated when the block runs (`DynamicCodeData.getDynamicFunction`), so `Shape.area.%var(type)` calls a function picked at runtime. A dynamic call cannot be checked by DiamondFire's editor, and a missing name fails only at runtime.
- An `inline fn` is expanded at each call, so it has no function to call dynamically; a method called through a trait value needs a real DiamondFire function per implementing type.
- A struct inside a collection is already a dictionary from field name to value, or the value itself when it has one runtime field ([Question 085](085_DiamondFire_lists_and_dictionaries.md)).

# Research

- [Dean, Grove and Chambers, Optimization of object-oriented programs using static class hierarchy analysis (ECOOP 1995)](https://doi.org/10.1007/3-540-49538-X_5) — when the compiler sees the whole program, it knows every implementer of a method and can replace a dynamic call with a test of the type and direct calls; with few implementers this is faster than a table.
- [Hölzle, Chambers and Ungar, Optimizing dynamically-typed object-oriented languages with polymorphic inline caches (ECOOP 1991)](https://doi.org/10.1007/BFb0057013) — a call site that sees a few types is best served by a chain of type tests; tables pay off with many.
- [Russ Cox, Go Data Structures: Interfaces](https://research.swtch.com/interfaces) — the open-world alternative: a pair of a method table and a data pointer.
- [Question 108](108_DiamondFire_enum_runtime_representation.md) — enums are stored as numbers on DiamondFire.

# Answers

## A. A closed union, dispatched by `match`

The compiler treats `dyn Shape` as a union of every type in the program implementing `Shape`: a number for the type plus the data. A call `s.area()` becomes an If chain (or the equivalent of a `match`) over the type number, each branch running that type's `area` (inlined or called). No dynamic function names. Adding an implementing type grows every call site.

```
dyn Shape value:  [type: 1, data: {r: 2}]
s.area()   →   if type == 1 { Circle.area(...) } else if type == 2 { Rect.area(...) } ...
```

## B. Dynamic function names

The value stores its type's name and its data; `s.area()` is one Call Function `Shape.area.%var(type)`. The compiler generates one function `Shape.area.Circle`, `Shape.area.Rect`, ... per implementing type, each taking the data. Each call site is one block whatever the number of types.

```
dyn Shape value:  ["Circle", {r: 2}]
s.area()   →   Call Function "Shape.area.%var(s.type)"  (args: s.data)
```

## C. The compiler picks per call site

The language promises only the behavior; the compiler uses A when a trait has few implementing types (say up to four) and B above that. The stored form must then name the type in a way both can use (for example the type's name, which A compares as text).

# Selected answer

**B.** Chosen 2026-12-13. A trait value stores its type's name and its data; a method call is one Call Function whose name includes the type's name through `%var(...)`, and the compiler generates one DiamondFire function per implementing type and method.
