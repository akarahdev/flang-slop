#!/usr/bin/env python3
"""Generate std/df_items.fl: `DfItem`'s methods, from the bundled action dump.

Every Set Variable action that works on an item becomes a method of
`DfItem` (marked `@lang("DfItem", struct { ... })`):
  - an action that changes the item ("Set Item Durability") takes `mut self`
    and writes the item back in place: `sword.set_durability(10, .SetDamage)`;
  - an action that reads something ("Get Item Durability") returns it, named
    without "get": `sword.durability(.GetDamage)`.
Each tag becomes a parameter of a generated enum type (`df.ItemRarity`), the
first argument layout gives the other parameters, and a plural argument
("Styled Text(s)") takes a `DfList`, whose values DiamondFire spreads over
the slot. Names drop the word "Item": "Set Item Name" is `set_name`.

The tables below rename methods, skip actions that don't fit, give the
element types of lists and dictionaries, and hold the methods written by
hand (HANDWRITTEN), which replace the generated ones of the same actions.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
dump = json.loads((ROOT / "actiondump.json").read_text())

# Action -> method name, where the generated name is worse.
RENAMES = {
    "SetItemAmount": "set_count",
    "GetItemAmount": "count",
    "SetMaxAmount": "set_max_count",
    "GetMaxAmount": "max_count",
    "GetMaxItemAmount": None,          # the same as GetMaxAmount
    "SetItemType": "set_material",
    "GetItemType": "material",
    "SetItemHideTooltip": "set_tooltip_visible",
    "HiddenComponents": "set_hidden_components",
    "SetItemFlags": "set_visibility_flags",
    "SetItemLeftover": "set_use_leftover",
    "GetItemLeftover": "use_leftover",
    "SetItemDura": "set_durability",
    "GetItemDura": "durability",
    "SetItemMaxDura": "set_max_durability",
    "SetItemFood": "set_food",
    "SetItemTool": "set_tool",
    "SetItemWeapon": "set_weapon",
    "GetItemWeapon": "weapon_property",
    "AddItemToolRule": "add_tool_rule",
    "GetLoreLine": "lore_line",
    "GetItemLoreLine": None,           # the plain-text twin of GetLoreLine
    "GetItemColor": "color",
    "SetBreakability": "set_breakable",
    "GetCanDestroy": "breakable_blocks",
    "GetCanPlaceOn": "placeable_blocks",
    "SetCanDestroy": "set_breakable_blocks",
    "SetCanPlaceOn": "set_placeable_blocks",
    "SetModelData": "set_model_data",
    "SetModelDataNums": "set_model_numbers",
    "SetModelDataStrs": "set_model_strings",
    "GetModelDataNums": "model_numbers",
    "GetModelDataStrs": "model_strings",
    "SetLodestoneLoc": "set_lodestone",
    "GetLodestoneLoc": "lodestone",
    "SetCrossbowProj": "set_crossbow_projectiles",
    "GetCrossbowProj": "crossbow_projectiles",
    "SetBundleItems": "set_bundle_items",
    "GetBundleItems": "bundle_items",
    "GetItemEffects": "potion_effects",
    "SetItemEffects": "set_potion_effects",
    "RemItemEnchant": "remove_enchant",
    "AddItemEnchant": "add_enchant",
    "ClearEnchants": "clear_enchants",
    "SetItemEnchants": "set_enchants",
    "GetItemEnchants": "enchants",
    "ClearItemTag": "clear_tags",
    "RemoveItemTag": "remove_tag",
    "ClearItemAttrs": "clear_attributes",
    "RemoveItemAttrs": "remove_attributes",
    "AddItemAttribute": "add_attribute",
    "GetItemAttribute": "attribute",
    "SetPotSherds": "set_pot_sherds",
}

# Actions that are not methods of one item, or don't fit a signature.
SKIP = {
    "DialogBodyItem",      # adds to a dialog, not to the item
    "SetParticleMat",      # changes a particle
    "GetBlockDrops",       # starts from a location
    "BlockHardness",       # a block at a location
    "BlockResistance",
    "GetAllItemTags",      # values of mixed types
    "SetAllItemTags",
    "GetConsumable",       # returns a number, text or sound by tag
    "GetBookText",         # alternative layouts that return different types
}

# Element types of list and dictionary arguments and results, by action.
ELEMENTS = {
    "GetItemLore": "DfList(DfStyled)",
    "SetItemLore": "DfList(DfStyled)",
    "GetBundleItems": "DfList(DfItem)",
    "GetCrossbowProj": "DfList(DfItem)",
    "GetModelDataStrs": "DfList(DfString)",
    "GetModelDataNums": "DfList(DfNum)",
    "GetItemEffects": "DfList(DfPotion)",
    "GetCanDestroy": "DfList(DfItem)",
    "GetCanPlaceOn": "DfList(DfItem)",
    "SetItemEnchants": "DfDict(DfString, DfNum)",
    "GetItemEnchants": "DfDict(DfString, DfNum)",
}

# Plural arguments that take one value anyway: a name is one text, even if
# DiamondFire joins several.
SINGLE = {"SetItemName"}

# One-value methods next to plural ones (Question 112, answer D): the same
# action with a single value in the plural slot.
ONE_VALUE = {
    "AddItemLore": "add_lore_line",
    "SetItemEffects": "set_potion_effect",
    "SetModelDataNums": "set_model_number",
    "SetModelDataStrs": "set_model_string",
}

# Results whose type depends on a tag: the type for the tag's default.
RESULTS = {
    "GetItemType": "DfString",
}

# Tags fixed to one option, and left out of the method's parameters.
FIXED_TAGS = {
    "GetItemType": {"Return Value Type": "Item ID (golden_apple)"},   # text, as `material` returns
}

# Enum names for tags that share a name with another action's tag but have
# other options, by (action, tag).
ENUM_NAMES = {
    ("SetItemDura", "Durability Type"): "ItemDurabilityChange",
    ("RemoveItemAttrs", "Attribute"): "ItemAttributeFilter",
    ("RemoveItemAttrs", "Slot"): "ItemSlotFilter",
}

# Tags whose options are just these share one enum.
SHARED_ENUMS = {
    ("Hide", "Show", "No Change"): "ItemShowHide",
    ("True", "False"): "ItemTrueFalse",
    ("Enable", "Disable"): "ItemEnableDisable",
}

# Written by hand: these actions' generated methods are left out.
HANDWRITTEN_ACTIONS = {"SetItemTag", "GetItemTag", "SetItemGlowing", "HiddenComponents"}
HANDWRITTEN = """\
    // A hidden text tag, read back with `tag` (or `e.clicked_tag` in a menu
    // click): say what a menu button does on the button itself.
    inline fn set_tag(mut self: DfItem, name: DfString, value: DfString) {
        @dfir set_var "SetItemTag" args(self, self, name, value)
    }
    // The text tag `name` (set with `set_tag`), or `.None` when the item has
    // no such text tag.
    inline fn tag(self: DfItem, name: DfString) -> Option(DfString) {
        // DiamondFire gives 0 for a missing tag.
        let raw: DfString = @dfir set_var "GetItemTag" args(@out(DfString), self, name);
        let tag: Option(DfString) = if @dfir if_var "VarIsType" args(raw) tags("Variable Type" = "String") { .Some(raw) } else { .None };
        tag
    }
    // The enchantment glint, without an enchantment.
    inline fn set_glowing(mut self: DfItem) {
        @dfir set_var "SetItemGlowing" args(self, self) tags("Glowing" = "Enable")
    }
    // Hides the lines Minecraft adds to the tooltip (enchantments,
    // attributes, ...), keeping the name and the lore. ("Hide all" would hide
    // the lore too: it is a component like the others.)
    inline fn hide_details(mut self: DfItem) {
        @dfir set_var "HiddenComponents" args(self, self, "minecraft:lore") tags("Hiding Mode" = "Hide all except")
    }
"""

TYPES = {
    "NUMBER": "DfNum",
    "TEXT": "DfString",
    "COMPONENT": "DfStyled",
    "LOCATION": "DfLocation",
    "VECTOR": "DfVector",
    "SOUND": "DfSound",
    "POTION": "DfPotion",
    "PARTICLE": "DfParticle",
    "ITEM": "DfItem",
    "BLOCK": "DfItem",
}

KEYWORDS = {"fn", "let", "mut", "if", "else", "match", "for", "in", "comp", "return", "self", "type", "struct", "enum", "true", "false"}


def snake(words):
    s = re.sub(r"[^A-Za-z0-9]+", "_", words).strip("_").lower()
    return s


def camel(words):
    parts = re.split(r"[^A-Za-z0-9]+", words)
    s = "".join(p[:1].upper() + p[1:] for p in parts if p)
    return s if s and not s[0].isdigit() else "N" + s


def method_name(action):
    if action["name"].strip() in RENAMES:
        return RENAMES[action["name"].strip()]
    words = action["icon"]["name"].replace(" Item ", " ").replace("Item ", "")
    name = snake(words)
    return name[len("get_"):] if name.startswith("get_") else name


def layout(args):
    """The first argument layout, as the compiler reads them (dump.rs)."""
    groups = [[[]]]
    for a in args:
        ty = a.get("type")
        if ty is None:
            if a.get("text") == "OR":
                groups[-1].append([])
            else:
                groups.append([[]])
        elif ty != "NONE":
            groups[-1][-1].append(a)
    return [a for g in groups for a in g[0]]


def best(actions):
    """The version the compiler picks: not legacy, then the most padded name."""
    def key(a):
        n = a["name"]
        before, after = len(n) - len(n.lstrip(" ")), len(n) - len(n.rstrip(" "))
        return (a.get("legacyReplacement") is None, min(before, after), before + after)
    return max(actions, key=key)


def doc(lines, indent):
    text = " ".join(l.strip() for l in lines if l.strip())
    out, line = [], ""
    for w in text.split():
        if len(line) + len(w) + 1 > 72:
            out.append(line)
            line = w
        else:
            line = f"{line} {w}".strip()
    if line:
        out.append(line)
    return [f"{indent}// {l}" for l in out]


enums = {}  # enum name -> (tag name, options)


def enum_for(tag, action_name):
    options = [o["name"] for o in tag["options"]]
    name = ENUM_NAMES.get((action_name, tag["name"])) or SHARED_ENUMS.get(tuple(options)) or "Item" + camel(tag["name"])
    if name in enums and enums[name][1] != options:
        sys.exit(f"gen_df_items: the enum {name} of {action_name} has other options than another action's; name it in ENUM_NAMES")
    enums[name] = (tag["name"], options)
    return name


def param_name(arg, used, ty):
    words = " ".join(arg.get("description", [])).lower()
    words = re.sub(r"\b(item|the|to|of|a|an|change|set|new|add|get)\b", " ", words)
    name = "_".join(snake(words).split("_")[:3]) or ty.lower()
    if name in KEYWORDS or not name[0].isalpha():
        name = "value"
    base, n = name, 2
    while name in used:
        name, n = f"{base}{n}", n + 1
    used.add(name)
    return name


def generate():
    by_name = {}
    for a in dump["actions"]:
        if a.get("codeblockName") != "SET VARIABLE":
            continue
        args = a["icon"].get("arguments", [])
        typed = [x for x in args if x.get("type")]
        if len(typed) < 2 or typed[0]["type"] != "VARIABLE" or typed[1]["type"] != "ITEM":
            continue
        by_name.setdefault(a["name"].strip(), []).append(a)

    methods, skipped, names = [], [], {}
    for action_name in sorted(by_name):
        a = best(by_name[action_name])
        if action_name in SKIP or action_name in HANDWRITTEN_ACTIONS:
            continue
        if a.get("legacyReplacement") is not None:
            continue   # only legacy versions: DiamondFire has a newer action
        name = method_name(a)
        if name is None:
            continue
        returns = [r["type"] for r in a["icon"].get("returnValues", []) if r.get("type")]
        getter = bool(returns)
        params = layout(a["icon"]["arguments"])[2:]   # after the variable and the item
        sig, call, used = [], [], set()
        single_sig = []   # the signature with a plural argument as one value
        ok = True
        for p in params:
            ty = TYPES.get(p["type"])
            if p["type"] in ("LIST", "DICT"):
                ty = ELEMENTS.get(action_name)
            if ty is None:
                skipped.append(f"{action_name}: argument type {p['type']}")
                ok = False
                break
            one = ty
            if p.get("plural") and p["type"] not in ("LIST", "DICT") and action_name not in SINGLE:
                ty = f"DfList({ty})"
            pn = param_name(p, used, ty)
            sig.append(f"{pn}: {ty}")
            single_sig.append(f"{pn}: {one}")
            call.append(pn)
        if not ok:
            continue
        tag_args = []
        fixed = FIXED_TAGS.get(action_name, {})
        for t in a["tags"]:
            if t["name"] in fixed:
                tag_args.append(f'"{t["name"]}" = "{fixed[t["name"]]}"')
                continue
            if len(t["options"]) < 2:
                continue
            en = enum_for(t, action_name)
            pn = param_name({"description": [t["name"]]}, used, "tag")
            sig.append(f"{pn}: {en}")
            single_sig.append(f"{pn}: {en}")
            tag_args.append(f'"{t["name"]}" = {pn}')
        tags = f" tags({', '.join(tag_args)})" if tag_args else ""
        sign = action_name if a["name"] == action_name else a["name"]
        lines = doc(a["icon"].get("description", []), "    ")
        if getter:
            rt = RESULTS.get(action_name) or (ELEMENTS.get(action_name) if returns[0] in ("LIST", "DICT") else TYPES.get(returns[0]))
            if returns[0] == "COMPONENT":
                rt = "DfStyled"
            if rt is None:
                skipped.append(f"{action_name}: result type {returns[0]}")
                continue
            head = ", ".join(["self: DfItem"] + sig)
            body = f'@dfir set_var "{sign}" args({", ".join([f"@out({rt})", "self"] + call)}){tags}'
            lines += [f"    inline fn {name}({head}) -> {rt} {{", f"        {body}", "    }"]
        else:
            head = ", ".join(["mut self: DfItem"] + sig)
            body = f'@dfir set_var "{sign}" args({", ".join(["self", "self"] + call)}){tags}'
            lines += [f"    inline fn {name}({head}) {{", f"        {body}", "    }"]
        if name in names:
            skipped.append(f"{action_name}: `{name}` is already {names[name]}")
            continue
        names[name] = action_name
        methods.append("\n".join(lines))
        if action_name in ONE_VALUE:
            one_name = ONE_VALUE[action_name]
            head = ", ".join(["mut self: DfItem"] + single_sig)
            methods.append("\n".join([
                f"    // `{name}` with one value.",
                f"    inline fn {one_name}({head}) {{",
                f"        {body}",
                "    }",
            ]))
            names[one_name] = action_name

    out = [
        "// ---- items (Question 106) ---------------------------------------------------",
        "//",
        "// GENERATED by scripts/gen_df_items.py from the action dump; do not edit.",
        "//",
        "// `DfItem`'s methods. Those that change the item take `mut self`: one Set",
        "// Variable block each, on a `let mut` variable (or field, or `mut`",
        "// parameter):",
        "//",
        '//     let mut forge = df.item("anvil");',
        '//     forge.set_name("<gold>Forge");',
        '//     forge.add_lore("<gray>Buy upgrades");',
        "//     forge.set_glowing();",
        "",
    ]
    for en, (tag, options) in sorted(enums.items()):
        variants = " ".join(f'{camel(o)} = "{o}";' for o in options)
        shared = en in SHARED_ENUMS.values()
        out.append("// A tag of item actions." if shared else f"// The \"{tag}\" tag of item actions.")
        out.append(f"comp {en} = enum DfString {{ {variants} }};")
    out.append("")
    out.append('comp ItemMethods = @lang("DfItem", struct {')
    out.append(HANDWRITTEN.rstrip("\n"))
    for m in methods:
        out.append("")
        out.append(m)
    out.append("});")
    for s in skipped:
        print(f"gen_df_items: skipped {s}", file=sys.stderr)
    return "\n".join(out) + "\n"


print(generate(), end="")
