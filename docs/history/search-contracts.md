# Search contract lifecycle

[Archive](README.md) · [Compatibility test](../../tests/test_search_contracts.js)

| Contract | Historical role | Normalization |
| --- | --- | --- |
| [V2](../../policy/search_contract_v2.json) | Original comparison baseline | No declared Unicode fallback table |
| [V3](../../policy/search_contract_v3.json) | Alias and fallback baseline | Reviewed aliases and ICU 76.1 fallback with 17,224 scalar mappings |
| [V4](../../policy/search_contract_v4.json) | Latest of these contracts | Adds 6,565 Unicode 17 mappings and pinned NFD, without bidi skeleton support |

Each transition updates version and limitations. Existing fields for mandatory policy, destination, budgets, network scope and frame handling remain equal. The records describe the same source counts. They cannot establish which historical client still consumes a file. Preserve V2 and V3 for comparison until migration and downstream use are verified.

Use the [search tests](../../tests/test_locked_search.js) for Arabic and English examples, [Unicode tests](../../tests/test_unicode_v18.js) for normalization and [DNR fixtures](../../tests/test_locked_dnr.py) for route matching. These offline checks do not establish installed-browser behavior.
