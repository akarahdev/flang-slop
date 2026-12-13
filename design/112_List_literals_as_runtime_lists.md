# Question

How does code pass a few values where a `DfList` is expected?

`DfItem`'s generated methods ([scripts/gen_df_items.py](../scripts/gen_df_items.py)) take a `DfList` wherever DiamondFire's argument is plural ("Styled Text(s)"): `add_lore`, `set_lore`, `set_book_text`, `set_potion_effects`, and others. DiamondFire spreads a list over a plural slot (`VarargsNode` with a `ListArgument`, Hypercube's `SetItemLoreAction`).

Today a `DfList` exists only by building one:

```flang
let mut lines = df.list(DfStyled);
lines.push("<gray>Buy upgrades");
lines.push("<gray>Level {level}");
item.add_lore(lines);
```

A literal `["<gray>Buy upgrades", "<gray>Level {level}"]` is a compile-time sequence ([Question 101](101_Compile_time_sequences.md)). It cannot hold runtime values like `level`, and it is not a `DfList(DfStyled)`.

On DiamondFire, Create List takes up to 26 values per block (Append Value adds more). A list written in place costs one block, and so does the list in a game variable.

# Research

- [Question 085](085_DiamondFire_lists_and_dictionaries.md): `DfList(T)` is DiamondFire's own list, copied on assignment.
- [Question 101](101_Compile_time_sequences.md): `[a, b, c]` is a compile-time sequence.
- [Question 103](103_Runtime_copies_of_compile_time_tables.md): a compile-time table indexed at runtime gets a runtime copy that the compiler infers.
- [Rust: `vec!`](https://doc.rust-lang.org/std/macro.vec.html): a growable runtime list is written with an explicit macro, separate from array literals.
- [Swift: `ExpressibleByArrayLiteral`](https://developer.apple.com/documentation/swift/expressiblebyarrayliteral): one literal syntax builds whatever collection type the context expects.
- [Pierce & Turner, *Local Type Inference* (TOPLAS 22(1), 2000)](https://doi.org/10.1145/345099.345100): types flowing from the expected type into an expression (bidirectional checking), which A relies on.

# Answers

## A. A list literal becomes a `DfList` where one is expected

Where the expected type is `DfList(T)` (a parameter, a typed `let`, a field), `[a, b, c]` is built as a runtime list. Its elements may be runtime values and are converted to `T`, as `"text"` becomes `DfStyled`:

```flang
item.add_lore(["<gray>Buy upgrades", "<gray>Level {level}"]);   // one Create List block
let mut lines: DfList(DfStyled) = [];
```

Elsewhere, `[...]` stays a compile-time sequence. Writing a list costs a visible `[...]`; which kind it is depends on context, as in Swift.

## B. An explicit runtime list constructor

`df.list_of(DfStyled, ["<gray>Buy", "<gray>Level {level}"])` builds the list. The literal inside may then hold runtime values, but only as that constructor's argument. Nothing is implicit, at the cost of naming the element type each time.

## C. No language change: the generator also writes one-value methods

The generator adds a single-value method next to each plural one: `add_lore_line("<gray>Buy")` next to `add_lore(lines)`. Several values still need `df.list` and `push`.

## D. A and C together

The literal for several values, and the one-value method for the common single line.

# Selected answer

**D.** Chosen 2026-12-09. A list literal is a runtime `DfList` where one is expected, and the item generator also writes one-value methods for the common plural arguments: `add_lore_line`, `set_potion_effect`, `set_model_number` and `set_model_string`.

`set_name` takes one `DfStyled` even though DiamondFire's name argument is plural: a name is one text, and DiamondFire joins several.
