# Guardian 27.0 — security candidate

Start with [START_HERE.md](START_HERE.md), [developer guide](docs/README.md) and [acceptance evidence](reports/V27_ACCEPTANCE.md). See [setup](LOCAL_ONLY_SETUP.md) and [hybrid configuration](HYBRID_SETUP.md). Verify the installed cryptography version is 51.0.1 and use a separately reviewed complete platform lock; the bundled candidate inventory is incomplete.

Run `python tools/check_locked_policy.py`, `python -m unittest discover -s tests`, each `tests/test_*.js` with Node, and both isolated model smoke modes. Real installed browser and remaining security gates are separate. See [Rev O results](REPORT_REV_O.md) for the recorded measurements.

## License · الترخيص

Guardian's first-party code is free software under the [GNU Affero General Public License, version 3 only](LICENSE) (**AGPL-3.0-only**). Anyone may use it, including commercially. If you distribute a covered modification, keep it under the same license and meet its source requirements. If your modified version supports remote network interaction, prominently offer everyone interacting with it remotely access to its Corresponding Source at no charge under section 13.

كود Guardian الأصلي مرخّص بموجب **AGPL-3.0-only**، الإصدار الثالث فقط. يحق للجميع استخدامه، بما في ذلك الاستخدام التجاري. عند توزيع نسخة معدّلة مشمولة بالرخصة، حافظ على الرخصة نفسها والتزم بشروط إتاحة المصدر. إذا كانت نسختك المعدّلة تدعم التفاعل عن بُعد عبر الشبكة، اعرض بوضوح على كل من يتفاعل معها عن بُعد الحصول على الكود المصدري المقابل مجانًا وفق المادة 13.

Third-party libraries, models, datasets, lists and assets retain their own terms, including when bundled or converted. تبقى المكوّنات الخارجية خاضعة لشروط مصادرها الأصلية. Review the [NOTICE](NOTICE), [third-party terms](THIRD_PARTY_LICENSES), [attributions and open questions](sbom/THIRD_PARTY_NOTICES.md) and [CycloneDX inventory](sbom/sbom.cdx.json) before redistributing. See [contribution terms](CONTRIBUTING.md#contribution-license).
