# Guardian third-party notices

The [Guardian license](../LICENSE) covers first-party code. This inventory describes separate third-party terms and unresolved inputs. A hash identifies bytes. It does not establish permission to redistribute them. See [NOTICE](../NOTICE) and the [license index](../THIRD_PARTY_LICENSES).

## NudeNet license conflict

**Treat NudeNet 3.4.2 and the 320n and 640m weights as AGPL-3.0 for distribution review.** [PyPI](https://pypi.org/project/nudenet/3.4.2/) and the wheel METADATA say MIT. Both `nudenet-3.4.2.dist-info/LICENSE` and `LICENSE.md` contain the GNU Affero General Public License v3. The [upstream weight tag](https://github.com/notAI-tech/NudeNet/blob/v3.4-weights/LICENSE) also carries AGPL v3. Both ONNX metadata records identify AGPL-3.0 and point to [Ultralytics](https://www.ultralytics.com/license). Do not rely on the MIT label alone or infer Guardian’s version-only choice for these works.

The [release](https://github.com/notAI-tech/NudeNet/releases/tag/v3.4-weights) ONNX files matched the recorded SHA-256 values. The 320n bytes also occur inside the wheel and under `models/visual/`, `models/visual-dual/` and `models/visual-s2/`. The 640m asset is restored separately. The earlier [provenance note](../models/DUAL_MODEL_PROVENANCE.md) records the limitations of the original check. Keep the upstream texts and seek clarification on rights, applicable source obligations and combined distribution before shipping. The same review applies to files already publicly accessible.

## Domain and policy data

[Input URLs and hashes](../policy/domain_public/provenance.json) identify the exact public sources. On 11 December 2026 the Rev O build combined the adult inputs, removed entries covered by existing rules, applied exclusions, minimized suffixes and grouped navigation rules. The bypass layer is separate. See [builder](../tools/build_public_domain_lists.py), [allowlist](../policy/domain_public/allow.txt) and [exceptions](../policy/domain_public/exceptions.txt). These outputs are modified and do not imply upstream endorsement.

* **Steven Black and contributors** — [porn-only snapshot](https://github.com/StevenBlack/hosts/tree/eb148e08206b672f572f5c3f5c1ea014e2987707/extensions/porn), [MIT compilation notice](../third_party/licenses/StevenBlack.txt). Preserve the layer-specific credits below for the merged adult data and browser rules.
* **HaGeZi** — [DNS blocklists](https://github.com/hagezi/dns-blocklists/tree/f926561c795a9f3daa5ea5e4db202a1ea2840c68), NSFW and DoH/VPN/proxy bypass inputs. Preserve [GPL-3.0](../third_party/licenses/GPL-3.0.txt), upstream notices and applicable source obligations for the lists and modified forms. See the [publisher’s redistribution terms](https://github.com/hagezi/dns-blocklists/blob/f926561c795a9f3daa5ea5e4db202a1ea2840c68/README.md#disclaimer). Review the merged output independently before distribution.
* **ShadowWhisperer** — [Adult list](https://github.com/ShadowWhisperer/BlockLists/blob/ac07df3f4eb33b1a7f897a93ef645712b2fca160/Lists/Adult), [Unlicense](../policy/domain_candidate/LICENSE.user-supplied.txt). The normalized set matched the 216,853 candidate names plus six quarantined names. The license matched the upstream text. This comparison supplements the [original PDF extraction record](../policy/domain_candidate/provenance.json). It does not authenticate a PDF or establish classification accuracy.
* **Tranco** — [8PNVV](https://tranco-list.eu/list/8PNVV) was used for false-positive review. The ranking is not included. Review its source terms before sharing raw data.
* **Unicode, Inc. and ICU contributors** — preserve [Unicode 17 terms](../policy/unicode17/LICENSE.txt) and [ICU notices](../policy/ICU-LICENSE.txt) with the [derived normalization and confusable tables](../policy/UNICODE_PROVENANCE.md).
* **Local policy** — confirm permission for the separate search-policy PDF, extracted records, custom lists, exclusions, test inputs and artwork. See [search provenance](../docs/SEARCH_REDIRECT.md). No blanket data or media license is asserted.

### StevenBlack input credits

The following licenses are recorded in the pinned snapshot’s source manifests. The CC BY inputs were adapted through the processing described above. Retain the credits, changes, source links and [CC BY 4.0 terms](../third_party/licenses/CC-BY-4.0.txt) with those adaptations.

| Author and input | Recorded terms | Source manifest |
|---|---|---|
| [BigDargon — hostsVN](https://github.com/bigdargon/hostsVN/) | [MIT](../third_party/licenses/BigDargon.txt) | [bigdargon](https://github.com/StevenBlack/hosts/blob/eb148e08206b672f572f5c3f5c1ea014e2987707/extensions/porn/bigdargon/update.json) |
| [Niclas (Clefspeare13), Spirillen and contributors — pornhosts](https://github.com/Clefspeare13/pornhosts) | [MIT notice recovered](../third_party/licenses/Clefspeare13.txt), review open | [clefspeare13](https://github.com/StevenBlack/hosts/blob/eb148e08206b672f572f5c3f5c1ea014e2987707/extensions/porn/clefspeare13/update.json) |
| [Sinfonietta — adult hosts](https://github.com/Sinfonietta/hostfiles) | [MIT](../third_party/licenses/Sinfonietta.txt) | [sinfonietta](https://github.com/StevenBlack/hosts/blob/eb148e08206b672f572f5c3f5c1ea014e2987707/extensions/porn/sinfonietta/update.json) |
| [Sinfonietta — snuff hosts](https://github.com/Sinfonietta/hostfiles) | [MIT](../third_party/licenses/Sinfonietta.txt) | [sinfonietta-snuff](https://github.com/StevenBlack/hosts/blob/eb148e08206b672f572f5c3f5c1ea014e2987707/extensions/porn/sinfonietta-snuff/update.json) |
| [brijrajparmar27 — host-sources](https://github.com/brijrajparmar27/host-sources) | CC BY 4.0 | [brijrajparmar27](https://github.com/StevenBlack/hosts/blob/eb148e08206b672f572f5c3f5c1ea014e2987707/extensions/porn/brijrajparmar27/update.json) |
| [Tiuxo — hosts](https://github.com/tiuxo/hosts) | CC BY 4.0 | [tiuxo](https://github.com/StevenBlack/hosts/blob/eb148e08206b672f572f5c3f5c1ea014e2987707/extensions/porn/tiuxo/update.json) |

### Clefspeare13 distribution blocker

On 24 December 2026 the [original repository API](https://api.github.com/repos/Clefspeare13/pornhosts) and its [license endpoint](https://api.github.com/repos/Clefspeare13/pornhosts/license) returned HTTP 403. GitHub reported a Terms of Service block (`tos`) dated 11 October 2021. Both raw LICENSE paths on master and main returned 404. The pinned StevenBlack manifest identifies MIT, but the original complete copyright and permission notice was unavailable. The access restriction alone does not establish infringement. No substitute notice was used.

On 27 December 2026 the [historical MIT text](../third_party/licenses/Clefspeare13.txt) was recovered from matching Git objects. See the [dated evidence and limits](../docs/domain-source-review.md). Preserve the notice including the 2019 Niclas Schwab attribution. The later CC BY-SA fork revision is outside the reviewed input.

**Block public releases containing this input or its derivatives**, including the merged adult list and generated browser rules. Review existing public copies as well. Confirm redistribution rights for the exact combination and preserve the recovered notice, or rebuild without this source using an owner-approved alternative. Before accepting a replacement, compare the domain and rule differences, test legitimate-site exceptions and filtering regressions in both the engine and browser, and obtain explicit owner approval. The compilation notice alone cannot close this blocker.

## Other models and native runtimes

| Source and transformations | Terms and outstanding review |
|---|---|
| [viddexa nano](https://huggingface.co/viddexa/nsfw-detection-2-nano/tree/12e57200346246b37382f746e4d94d10b014f6a1) converted to [ONNX](../models/STAGE2_PROVENANCE.md) by Guardian | [Apache-2.0](../third_party/licenses/Apache-2.0.txt). Mark the conversion and preserve applicable notices. Review base-model rights separately. |
| [OpenAI Whisper](https://github.com/openai/whisper#license) and [converted weights](https://huggingface.co/ggerganov/whisper.cpp/tree/5359861c739e955e79d9a303bcbc70fb988958b1) including tiny, base, both q5_1 variants and two Core ML encoder archives | [OpenAI MIT](../third_party/licenses/OpenAI-Whisper.txt) and [ggml MIT](../models/audio-candidate/WHISPER-LICENSE.txt). Check nested archive terms. |
| [ggml authors, whisper.cpp 1.9.6](https://github.com/ggml-org/whisper.cpp/tree/v1.9.6) | MIT at the root. Retain licenses for bindings, examples and tests inside the ZIP. |
| [Silero Team ONNX](https://github.com/snakers4/silero-vad/tree/57053ec6ef95ab4704d380e3ff5b98c2f093586c) and [GGML conversion](https://huggingface.co/ggml-org/whisper-vad/tree/9ffd54a1e1ee413ddf265af9913beaf518d1639b) | [Silero MIT](../third_party/licenses/Silero.txt) and MIT conversion metadata. |
| [MediaPipe YAMNet via LiteRT Community](https://huggingface.co/litert-community/MediaPipe-AudioClassifier-YAMNet/tree/fcd63e19bd0a7a0d3d8c9c070af1898f7dd29675) and [LiteRT 2.4.1](https://pypi.org/project/ai-edge-litert/2.4.1/) | Apache-2.0 in the model card and the wheel license file respectively. Check embedded libraries and labels. No grant for training recordings is claimed. |

[Audio manifest](../models/audio-candidate/asset-manifest.json) and [LiteRT provenance](../models/audio-candidate/LITERT_PROVENANCE.json) record candidate artifacts. Inventory does not authorize activation.

## Python runtime wheels

Package-level terms from the reference wheels. Preserve embedded notices and applicable third-party terms, including those in NumPy, OpenCV, ONNX Runtime and SymPy. See the [candidate lock](../manifests/bundled-wheels.candidate.lock), [Pillow build exception](../manifests/pillow-local-build.json) and [asset restoration paths](../LARGE_FILES.md).

| component | version | license | file |
|---|---|---|---|
| cffi | 2.1.1 | MIT-0 | `wheelhouse/cffi-2.1.1-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.whl` |
| coloredlogs | 15.0.1 | MIT | `wheelhouse/coloredlogs-15.0.1-py2.py3-none-any.whl` |
| cryptography | 51.0.1 | Apache-2.0 OR BSD-3-Clause | `wheelhouse/cryptography-51.0.1-cp311-abi3-manylinux_2_28_x86_64.whl` |
| flatbuffers | 25.12.19 | Apache 2.0 | `wheelhouse/flatbuffers-25.12.19-py2.py3-none-any.whl` |
| humanfriendly | 10.1 | MIT | `wheelhouse/humanfriendly-10.1-py2.py3-none-any.whl` |
| mpmath | 1.3.0 | BSD-3-Clause | `wheelhouse/mpmath-1.3.0-py3-none-any.whl` |
| nudenet | 3.4.2 | AGPL-3.0 (conflict below) | `wheelhouse/nudenet-3.4.2-py3-none-any.whl` |
| numpy | 2.5.5 | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 | `wheelhouse/numpy-2.5.5-cp313-cp313-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl` |
| onnxruntime | 1.32.0 | MIT License | `wheelhouse/onnxruntime-1.32.0-cp313-cp313-manylinux_2_28_x86_64.whl` |
| opencv_python_headless | 5.1.0.95 | Apache 2.0 | `wheelhouse/opencv_python_headless-5.1.0.95-cp37-abi3-manylinux_2_28_x86_64.whl` |
| packaging | 26.4 | Apache-2.0 OR BSD-2-Clause | `wheelhouse/packaging-26.4-py3-none-any.whl` |
| pillow | 13.0.0 | MIT-CMU | `wheelhouse/pillow-13.0.0-cp313-cp313-linux_x86_64.whl` |
| protobuf | 7.37.0 | BSD-3-Clause | `wheelhouse/protobuf-7.37.0-cp310-abi3-manylinux2014_x86_64.whl` |
| pycparser | 3.12 | BSD-3-Clause | `wheelhouse/pycparser-3.12-py3-none-any.whl` |
| pytesseract | 0.3.13 | Apache License 2.0 | `wheelhouse/pytesseract-0.3.13-py3-none-any.whl` |
| sympy | 1.14.0 | BSD-3-Clause | `wheelhouse/sympy-1.14.0-py3-none-any.whl` |

## Inventory boundary

The [CycloneDX 1.5 inventory](sbom.cdx.json) distinguishes Git files, restored release assets and external build or review inputs. Its document revision is independent of Guardian’s product version. SHA-256 values for files can be checked after restoring the five assets. The inventory omits the complete native/transitive graph, optional unresolved [model dependencies](../requirements-models.txt), browser, OS packages, codecs, OCR language data and build tools. Generate an installation-specific inventory and collect applicable licenses and source materials before packaging.

From the repository root after asset restoration, run this local check. External reference entries without a local file are outside this check.

```python
import hashlib, json, pathlib
bom = json.loads(pathlib.Path("sbom/sbom.cdx.json").read_text(encoding="utf-8"))
for item in bom["components"]:
    fields = {p["name"]: p["value"] for p in item.get("properties", [])}
    if "file" in fields:
        path = pathlib.Path(fields["file"])
        expected = next(h["content"] for h in item["hashes"] if h["alg"] == "SHA-256")
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise SystemExit(f"Digest mismatch for {path}")
```
