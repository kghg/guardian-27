// SPDX-License-Identifier: AGPL-3.0-only
// Independent bilingual rules for a restricted evaluation, no imported vocabulary.
'use strict';
function classify(value) {
  if (typeof value !== 'string' || !value.trim() || value.length > 2048) return 'unknown';
  const words = value.normalize('NFKD').toLowerCase()
    .replace(/[\p{M}\p{Cf}ـ]/gu, '').replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
  if (!words) return 'unknown';
  if (/(?:^| )(?:sex education|sexual health|التربية الجنسية|الصحة الجنسية)(?: |$)/u.test(words)
      && !/(?:porn|اباح)/u.test(words)) return 'allow';
  const compact = words.replace(/ /g,'').replace(/0/g,'o').replace(/3/g,'e');
  if (/^(?:p+o+r+n+(?:o|ography|hub|movies|video|videos)?|x{3,}|س+ك+س+|اباحي[هة]?)$/u.test(compact)) return 'block';
  const categories = /(?:^| )(?:porn(?:os?|stars?|sites?|clips?)|nsfw|hardcore videos?|adult entertainment|nude (?:videos?|photos?)|(?:live|free) cams?|(?:مشاهدة|تحميل) (?:سكس|بورنو)|بورنو|مواقع للكبار|(?:ال)?جنس الصريح|(?:افلام|فيديوهات|مقاطع) ساخنة)(?: |$)/u;
  if (categories.test(words)) return 'block';
  const intent = /(?:^| )(?:porn(?:ography|ographic|hub|videos?)?|xxx|hentai|erotica|adult (?:movies?|videos?|sites?|clips?|content)|explicit (?:movies?|videos?)|sex (?:videos?|movies?)|(?:ال)?اباح(?:ي|ية|يات)|(?:افلام|مقاطع|صور|فيديوهات) (?:للكبار|جنسية|سكس)|سكس)(?: |$)/u;
  if (intent.test(words) || /(?:^| )p +o +r +n(?: |$)/u.test(words)) return 'block';
  return 'allow';
}
if (typeof module !== 'undefined') module.exports = classify;
