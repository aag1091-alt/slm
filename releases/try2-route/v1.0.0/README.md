# Try2 homepage link | source patch 1.0.0

This optional patch targets the [homepage generator](https://github.com/aag1091-alt/slm/blob/39e6920ca8bd7395a168b57d1795bcd830d27530/tools/build.py). It labels the existing VLAN exercise as preset and links to the [offline Try2 guide](https://huggingface.co/aag1091/edge-switch-model/blob/08f902761daa5fef0c208da3d102be6f6dd4f0a8/TRY-2.md). Try2 uses rules to propose fictional edits. No model or device is involved. No changes are applied.

## Verify in a disposable local checkout

Start from this source branch. Preserve the repository's mixed file endings by setting `core.autocrlf=false` at clone time. Check the patch SHA-256 before applying. Run from the repository root with Python 3.12.

    git apply --check releases/try2-route/v1.0.0/homepage.patch
    git apply releases/try2-route/v1.0.0/homepage.patch
    python -X utf8 -B tools/build.py
    python -X utf8 -B tools/check.py

| File | SHA-256 |
| --- | --- |
| homepage.patch | `62b5d9e873a75a82c066924e7ef66ac73a3f1f08c54e20e641349556e984256b` |
| Original index.html | `de8ee16b2d80476648adf981efc628231a1a3ec3cab56094d991ff451ec51972` |
| Regenerated index.html | `bbd6af9317dd317387074cbc71f7231e0d3b0f245be062728ab63010de753f5b` |
| Unchanged vlan.html | `c8daac416503d15ff655a723843f27817f1ad57f7ced090f9c9b5a704f99a9ff` |

## Check locally

Open the regenerated index.html at desktop and narrow widths. Use Tab to focus **Type a fictional switch request offline** and Enter to open the pinned guide. The separate preset simulator link should still point to /vlan.html. This patch targets the specified parent alone. Other homepage patches may overlap.
