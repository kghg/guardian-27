# Mandatory Search provenance · 29 December 2026

**Internal review only. Redistribution remains on hold.** The maintainer reports compiling the PDF from external materials, without claiming authorship. Its presence, derivative hashes and permission to test internally establish no public redistribution grant. No blanket AGPL grant is made for the compilation, tables, exceptions, aliases, extracted records, generated data or native rules. Preserve all applicable third-party terms.

The 133-page policy/source.pdf is provenance evidence. policy/source_pages.txt is the historical text extraction. The runtime index policy/source_records.json contains term, page and section only. Chromium uses the generated extension/locked_search_data.js, fuzzy exceptions, locked matcher and four derived search rule files. Python verifies and loads the index at startup. The integrated build redirects matched main-frame rules locally and keeps the original conditions, IDs, priorities and subframe blocks. See policy/ICU-LICENSE.txt, policy/unicode17/LICENSE.txt and policy/UNICODE_PROVENANCE.md for the Unicode normalization data and notices. Do not attribute the word selection to Unicode or ICU.

## Internal lineage

Each row below has unresolved original publisher, revision, grant and attribution. Page numbers refer to the preserved record index. Section labels describe extraction, not exceptions to mandatory matching.

| Section | Records | Pages |
|---|---:|---|
| list | 1863 | 9–111 |
| NEVER_BLOCK | 51 | 121 |
| CONTEXT_ONLY | 22 | 121 |
| STRONG_SUB | 52 | 121 |
| FUZZY_ROOTS | 7 | 122 |
| MODIFIERS | 25 | 122 |
| CONTEXT_PHRASES | 10 | 122 |
| CONTEXT_WORDS_EXTRA | 3 | 122 |
| STRICT_EXTRA | 24 | 122 |
| ADDITIONS_EXACT | 200 | 123–124 |
| EXTRA_CONTEXT_WORDS | 1 | 125 |
| EXTRA_CONTEXT_PHRASES | 20 | 125 |
| CIRCUMVENTION_WORDS | 8 | 125 |
| CIRCUMVENTION_PHRASES | 10 | 125 |
| SHORTENERS | 17 | 125 |
| guide_example | 35 | 2–8 |

## Candidate references in the guide

Page 1 suggests starting points. It does not map them to records. The following snapshots were compared for evidence only. No external comparison files were imported into this archive. Counts use distinct exact spelling against the 919 term strings, with outer whitespace removed from candidate entries. Decode UTF-8 with optional BOM, take lines or JSON strings (the word field for awdev1). Verify the raw blobs against each pinned Git tree first. The union overlaps 118 terms. The other 801 had no literal match in these six files. Even an exact match does not prove derivation.

| Candidate and pinned revision | File and matching terms | License evidence and obligations if used |
|---|---|---|
| [LDNOOBW](https://github.com/LDNOOBW/List-of-Dirty-Naughty-Obscene-and-Otherwise-Bad-Words/tree/5faf2ba42d7b1c0977169ec3611df25a3c08eb13) | ar 12/38, en 84/403 | CC BY 4.0. Sharing and adaptation require attribution to the identified authors, retained notices, source and license links and indication of changes. |
| [awdev1](https://github.com/awdev1/better-profane-words/tree/c8b8e26335dc3ca2cff6ccf99e3bdbab98998031) | words.json 99/2725 | package.json declares GPL-3.0-only. Preserve notices and GPL text, identify modifications and dates, provide corresponding source and honor applicable copyleft. README credits profane-words. |
| [zautumnz](https://github.com/zautumnz/profane-words/tree/5640f4b87c2bc1f47996637c4670facaefefc1b6) | words.json 99/2724 | WTFPL v2 in LICENSE.md. Broad reuse with no named attribution condition for the data. Retain upstream notice and verify any underlying inputs. |
| [BurntRouter](https://github.com/BurntRouter/filtered-word-lists/tree/800a1d43e9ac40f6709b8d33b44035cb66eb5965) | wordfilter_onlyifstandalone 5/62, worldfilter_blanketbanned 25/229 | No license grant identified. Neither permission to redistribute nor permission to modify established. |
| [Mohammed Attia](https://github.com/mohammedattia/arabic-offensive-words/tree/9bd3aae1bf2209356d1f8416d0f3771bcb9ef8c5) | README only at this revision | Research reference. No downloadable vocabulary or redistribution grant established at this commit. Underlying corpora require separate review. |

The guide also mentions domain resources. These are not identified word sources. The checked snapshots of [Bon-Appetit](https://github.com/Bon-Appetit/porn-domains/tree/d37adce53f30a1d5c7d558c83bf57ba25d58928f) (CC BY-SA 4.0), [Block List Project](https://github.com/blocklistproject/Lists/tree/ee3bdbaddf49c756cf3340bb2e6a9dee5282d1c6) (Unlicense) and [emiliodallatorre](https://github.com/emiliodallatorre/adult-hosts-list/tree/2fd76ebf35d342846f4bcebd4c3aaefde8cce3a3) (grant unresolved) are not the inputs of the eight supplementary layers. Generic mentions of Pi-hole and AdGuard identify no particular dataset. See upstream/review/NOTICES.txt in the integrated ZIP for the separate layer credits.

Before any public distribution obtain a record-to-source mapping and applicable grants or permission for unresolved portions. Keep all mandatory words active during internal review. Do not infer that the unverified inputs are relicensed.
