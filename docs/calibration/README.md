# LoopPilot calibration pilot

[English policy](POLICY.md) · [简体中文规则](POLICY.zh-CN.md) ·
[Candidate review template](REVIEW-TEMPLATE.md) · [评审模板](REVIEW-TEMPLATE.zh-CN.md) ·
[Pilot evidence](PILOT-REVIEW.md) · [试点证据](PILOT-REVIEW.zh-CN.md)

本目录用于 LoopPilot 自身的维护试点。通过上方链接选择语言，先阅读规则，再记录候选证据。

This directory is the entry point for the LoopPilot maintenance pilot. Start
with the policy, then record candidate evidence in the existing Review. Use the
template where a material candidate needs a longer comparison.

For a direct file view, open the language link above. When displaying the
policy through a host, use the first supported locale in this order: explicit
reader preference, the host's reported UI locale, the system locale, English.
The initial localized policy supports Simplified Chinese, including generic
Chinese, `zh-Hans`, `zh-CN` and `zh-SG`. An unsupported locale proceeds to the
next signal. An unavailable or stale selected translation falls back to the
English policy. Treat unknown host locale as absent.

The English source is authoritative. Each Chinese translation records the English
content hash, with UTF-8 and normalized line endings. Update the translation
and hash together after reviewing the meaning of every changed rule. Preserve
rule identifiers, machine-readable references and Review decisions across
languages. Translate narrative in a displayed Review while retaining its
evidence, verdict and source version. The human-authored Review remains the
authority for its decisions.

The repository-only helper prints the selected document path. A host or reader
can supply only the locale signals actually available to it. For example:

```text
python -m scripts.calibration_pilot --host-language zh-CN
python -m scripts.calibration_pilot --document review-template --language zh-CN
python -m scripts.calibration_pilot --check
python -m unittest tests.test_calibration_pilot -v
```
