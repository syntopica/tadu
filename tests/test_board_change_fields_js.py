from change_dialog import run_change_dialog as run


def test_fields_update_the_values_in_place() -> None:
    shown = run("""
    const { changeFieldInput } = await load("change-field-input.js");
    const values = { note: "", priority: "low", due: "2026-01-01" };
    const note = changeFieldInput(SPEC.fields[0], values);
    const priority = changeFieldInput(SPEC.fields[1], values);
    const due = changeFieldInput({ name: "due", label: "Due", input: "date", choices: [], hint: "", required: false, value: "" }, values);
    const required = changeFieldInput({ ...SPEC.fields[1], required: true }, values);
    note.children[1].value = "Vendor.";
    note.children[1].dispatch("input");
    priority.children[1].value = "high";
    priority.children[1].dispatch("change");
    out({
      labels: [note, priority, due].map((label) => label.children[0].textContent),
      hint: texts(note, ".field-hint"),
      types: [note.children[1].type, due.children[1].type, due.children[1].value],
      options: priority.children[1].options.map((o) => [o.value, o.selected]),
      requiredOptions: required.children[1].options.map((o) => o.value),
      values,
    });
    """)
    assert shown == {
        "labels": ["What blocks it *", "Priority", "Due"],
        "hint": ["a paragraph"],
        "types": ["text", "date", "2026-01-01"],
        "options": [["", False], ["high", False], ["low", True]],
        "requiredOptions": ["high", "low"],
        "values": {"note": "Vendor.", "priority": "high", "due": "2026-01-01"},
    }


def test_a_field_two_formats_share_shows_what_will_be_sent() -> None:
    shown = run("""
    const { openChange } = await load("open-change.js");
    const { renderChange } = await load("render-change.js");
    const { changeArguments } = await load("change-arguments.js");
    const field = (name, format, value = "") => (
      { name, label: name, input: "text", choices: [], hint: "", required: false, value, format });
    openChange(store, { title: "New item", operation: "add", args: {}, formats: { shop: 1, site: 2 },
      fields: [field("repository", 0, "shop"), field("category", 1), field("category", 2)] });
    renderChange(store);
    const labels = document.getElementById("change").parts.fields.children;
    const type = (at, value) => {
      labels[at].children[1].value = value;
      labels[at].children[1].dispatch("input");
      renderChange(store);
    };
    type(1, "Billing");
    type(0, "site");
    const shared = [labels.map((label) => label.hidden), labels[2].children[1].value];
    type(2, "");
    out({ shared, sent: changeArguments(store.change.spec, store.change.values) });
    """)
    assert shown == {
        "shared": [[False, True, False], "Billing"],
        "sent": {"repository": "site"},
    }
