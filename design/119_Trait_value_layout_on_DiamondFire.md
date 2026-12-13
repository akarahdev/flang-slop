# Question

What exactly is a `dyn Trait` value in DiamondFire variables?

[Question 115](115_Trait_values_on_DiamondFire.md) decided it holds the type's name and the data, and that a call is `Call Function "Shape.area.%var(type)"`. Different implementing types have different fields, so the data must be one value that any type fits in. Today a struct in a local variable is one DiamondFire variable per field, and a struct in a collection is a dictionary from field name to value, or the value itself when it has one runtime field ([Question 085](085_DiamondFire_lists_and_dictionaries.md)).

The generated `Shape.area.Circle` function receives the data and unpacks it into Circle's fields. For a `mut self` member it writes them back.

# Research

- [Russ Cox, Go Data Structures: Interfaces](https://research.swtch.com/interfaces) — Go's interface value is two words (type/method table, data); a value that fits in one word is stored directly instead of behind a pointer.
- [Rust Reference: pointer types / trait objects](https://doc.rust-lang.org/reference/types/trait-object.html) — a `dyn` reference is a "fat pointer": data pointer plus vtable pointer, two separate words.
- DiamondFire: a Call Function's name is text with `%var(name)` placeholders; `%index(list, 1)` and `%entry(dict, key)` also exist as text codes, so the type name can be read from inside a list or dictionary without a separate block.

# Answers

## A. One variable: a two-element list

`["Circle", data]`, where data is the struct's dictionary (or its single value). The call reads the name with `%index(s, 1)`. Locals, parameters and collection elements all use the same form, so putting a `dyn` value in a list copies one value.

## B. One variable: the data dictionary with a type key

`{"$type": "Circle", "r": 2}`; every implementing type is stored as a dictionary, even one with a single field. The call reads `%entry(s, $type)`. One level less nesting than A.

## C. Two variables in locals, a list in collections

A local or parameter is two variables (type name, data); in a collection it is A's list. Calls on locals need no list reads, at the cost of packing and unpacking at collection boundaries.

# Selected answer

**C.** Chosen 2026-12-13. A `dyn` local or parameter is two DiamondFire variables, the type's name and the data; inside a collection it is a two-element list `[type name, data]`. The data is the struct's dictionary, or its value when it has one runtime field.
