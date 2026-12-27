---
date: 2026-12-27
---

# \bpii\b does not match pii_customers

The text-to-SQL agent in my Bedrock project has a Lambda that refuses
questions touching restricted tables. The first version looked for
`\bpii\b`. It caught "show me the pii table" and missed the tables that
actually exist, `pii_customers` and `customer_pii`.

The reason is in the definition of `\b`. It is the boundary between a `\w`
and a `\W` character, and for str patterns `\w` includes the underscore. So
in `pii_customers` there is no boundary between `pii` and `_`, and the
pattern never fires. Snake case table names are exactly where you want it to
fire.

What I use instead is a lookaround on letters and digits only, so the
underscore counts as a separator:

```python
import re

old = re.compile(r"\bpii\b", re.IGNORECASE)
new = re.compile(r"(?<![a-z0-9])pii(?![a-z0-9])", re.IGNORECASE)

blocked = ["select * from pii_customers", "join customer_pii c", "PII"]
allowed = ["select api_key_count from usage", "pipeline_runs"]

assert not old.search(blocked[0])  # the bug
assert all(new.search(q) for q in blocked)
assert not any(new.search(q) for q in allowed)
```

The allowed list matters as much as the blocked one. A guard that blocks
`api` because it contains `pi` is a guard people learn to work around.

Gotcha: a keyword check like this is a first filter, not the control. The
real control is that the query role cannot read those tables at all, in Lake
Formation or Athena workgroup permissions. The regex only gives the user a
clearer refusal before the query runs.

Docs: [re, Python standard library](https://docs.python.org/3/library/re.html)
