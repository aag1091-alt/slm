# Save the VLAN simulator offline | source patch 1.0.0

This optional patch targets the [homepage generator](https://github.com/aag1091-alt/slm/blob/39e6920ca8bd7395a168b57d1795bcd830d27530/tools/build.py). It adds a download link for the existing standalone simulator and names the separate Python benchmark setup. The exercise presents a preset fictional ticket. Choose edits and compare before and after values. There is no free-text request, model prediction, device connection or hardware readback.

## Verify in a disposable local checkout

Start from this source branch. Preserve the repository's mixed file endings by setting `core.autocrlf=false` at clone time. Check the patch SHA-256 before applying. Run from the repository root with Python 3.12.

    git apply --check releases/offline-vlan-link/v1.0.0/offline-link.patch
    git apply releases/offline-vlan-link/v1.0.0/offline-link.patch
    python -X utf8 -B tools/build.py
    python -X utf8 -B tools/check.py

| File | SHA-256 |
| --- | --- |
| offline-link.patch | `71825ef5be1d01b297ef9743b089fb53d198da1afa9f41d768372549f8611501` |
| Original index.html | `de8ee16b2d80476648adf981efc628231a1a3ec3cab56094d991ff451ec51972` |
| Regenerated index.html | `5fd06fce15df9a48a3c0ec34c5523a3dd530e7a8949a5a3211f949dbb9eefbb4` |
| Unchanged vlan.html | `c8daac416503d15ff655a723843f27817f1ad57f7ced090f9c9b5a704f99a9ff` |

## Check the saved file

From a local web preview served at the repository root, choose **Save VLAN simulator for offline use**. Check the downloaded file against the simulator hash above. Open it in Chrome while disconnected. Selecting all changes before approval should leave the settings unchanged. Restart case 42 A, request approval and advance. Select the three changes, inspect the preview and simulate the update. The fictional data and voice values become 283 and 252. The trunk gains 252. Two decisions have been made. Reload to reset.

Scripted Chrome checks at 1366 and 320 pixels saved a single byte-identical file and reopened it without network requests. Other browsers and human usability remain untested. This patch leaves the simulator itself unchanged and does not include the separate 1.1.0 scoring and navigation patch.
