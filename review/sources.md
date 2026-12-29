# Source decisions

The [current mandatory word ledger](WORD-RIGHTS.md) governs the integrated build. The exclusions below describe only the historical supplement-only control. Its standalone inventory is distinct from the integrated source ZIP, which contains the compilation and its derivatives and cannot be redistributed.

## Historical supplement comparison · 28 December 2026

Only the allowlisted lab files in [the archive inventory](sbom.cdx.json) enter the private experiment. No optional install-time downloads. All remaining [development SBOM](../sbom/sbom.cdx.json) entries stay outside it. The review makes no grant for material already accessible through Git.

## Unresolved local input

The maintainer reported that the PDF was compiled from open sources without establishing authorship or redistribution rights. The record index provides page and section, without a reliable publisher, applicable version or license per entry. The 2,348 records contain 919 distinct terms. Counts by section follow. **All sections are excluded.**

| Section | Records |
| --- | ---: |
| list | 1863 |
| ADDITIONS_EXACT | 200 |
| STRONG_SUB | 52 |
| NEVER_BLOCK | 51 |
| guide_example | 35 |
| MODIFIERS | 25 |
| STRICT_EXTRA | 24 |
| CONTEXT_ONLY | 22 |
| EXTRA_CONTEXT_PHRASES | 20 |
| SHORTENERS | 17 |
| CIRCUMVENTION_PHRASES | 10 |
| CONTEXT_PHRASES | 10 |
| CIRCUMVENTION_WORDS | 8 |
| FUZZY_ROOTS | 7 |
| CONTEXT_WORDS_EXTRA | 3 |
| EXTRA_CONTEXT_WORDS | 1 |

No PDF, extraction, legacy term arrays, aliases, fuzzy exceptions, script, precompiled routes or redirect file is copied. The four old native rule sets total 11,288 route variants. No first-party license is asserted for those inputs. Older policy evidence and reports may themselves contain derivatives. The builder never walks Git or packages reports. Runtime policy on main is unchanged.

## Domain sources

Each row below maps to a distinct source and rule file. Preserve raw data and comments, [change notices and credits](NOTICES.txt), licenses and the editable generator. File hashes, direct URLs and pinned revisions are in the archive inventory. The build filters invalid records, shared services, public suffixes, conflicts with benign sites and five unvalidated expansions. Selected omissions are tied to row numbers within pinned upstream bytes. No local allowlist, ranking, domain seed, private rules or generated rule file is shipped.

| Input | Terms and decision for this experiment | Retained names |
| --- | --- | ---: |
| ShadowWhisperer Adult | Unlicense. Pinned raw bytes and upstream license matched. Use original list, exclude PDF extraction and quarantine six suffixes plus two benign entries. | 216851 |
| HaGeZi NSFW | GPL v3. Preserve full raw source, disclaimer, headers and license with each modification. | 105344 |
| HaGeZi bypass | Same published terms, separate source and output. | 15771 |
| BigDargon hostsVN | MIT with complete copyright and permission notice. | 1989 |
| Sinfonietta adult | MIT with original notice. | 61150 |
| Sinfonietta snuff | Same MIT notice, separate layer. | 23 |
| brijrajparmar27 host-sources | CC BY 4.0 with author, link, changes and license. | 231 |
| Tiuxo hosts | CC BY 4.0 with author, link, changes and license. | 369 |

The last five contributor snapshots use individual hosts files in StevenBlack/hosts at eb148e0. Keep Steven Black's compilation notice as well. The manifests declare the layer licenses. [Historical evidence](../docs/domain-source-review.md) records the disputed contributor. Neither Clefspeare13 nor the merged snapshot enters the build. Do not extrapolate permission to independent upstream inputs behind HaGeZi. The package has no Tranco ranking.

## Other exclusions

- All 12 model records, the three tracked 320n copies, NudeNet wheel and 640m, viddexa conversion, Whisper and Silero conversions, Core ML encoders, YAMNet, LiteRT and whisper.cpp remain out. See [model-specific credits and unresolved grants](../sbom/THIRD_PARTY_NOTICES.md). A passing hash cannot settle the NudeNet MIT/AGPL conflict, nested source obligations or conversion rights.
- No ICU or Unicode tables, SVG, policy artwork, external test corpus, private settings, legacy extension or source TAR. JavaScript uses built-in Unicode normalization. Before any later inclusion preserve ICU and Unicode notices and separately clear artwork and custom data.
- All 17 development wheels and transitive native objects are excluded. See the [per-component disposition](inventory.tsv). Preserve each package's bundled notices, including vendored code, if reconsidered. Native and optional platform dependencies lack full release clearance. The Python generator uses the standard library. No AGPL relicense of external inputs.
