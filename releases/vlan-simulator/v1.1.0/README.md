# VLAN simulator 1.1.0 | static source patch

This optional patch for the static browser page targets [the exact parent](https://github.com/aag1091-alt/slm/commit/39e6920ca8bd7395a168b57d1795bcd830d27530). It changes only `vlan.html`. It combines the progress and keyboard corrections. Apply it once to the original file. Earlier partial patches are unnecessary.

The score now distinguishes correct attempts from progress through three decisions. After two correct attempts the report shows 2/2 correct and 2/3 decisions, incomplete. An incorrect final decision changes that to 2/3 correct and 3/3 complete. The copied report uses the same summary. Keyboard focus moves to the outcome after a decision and to the ticket label when the next request appears. The scoring engine and URLs are unchanged.

## Local verification

Use a clean disposable checkout of this source branch at the repository root. Preserve original line endings with `core.autocrlf=false`. Verify the patch SHA-256 before applying. Use a local copy only.

```sh
git apply --check releases/vlan-simulator/v1.1.0/vlan.patch
git apply releases/vlan-simulator/v1.1.0/vlan.patch
git diff --name-only
git apply --reverse --check releases/vlan-simulator/v1.1.0/vlan.patch
git apply --reverse releases/vlan-simulator/v1.1.0/vlan.patch
```

| File | SHA-256 |
| --- | --- |
| vlan.patch | `f313dc7add3b93d325976ac4d001523642dc66508748fc4abcc6f44540db71c2` |
| vlan.html after application | `a31992e32d52e30824b510b1639a48668546f40d3c21e4257f84c83d1ff1925c` |

## Scripted regression route

Use case 42, wording A in an isolated local test. Check the initial score, block a change, restart, request approval, advance, update, close the third ticket incorrectly and reset. Compare the copied final line to the visible summary after the block, pending request, correct update and completion. Confirm reset hides copying and clears attempts. Repeat with desktop keyboard, 320-pixel keyboard and 320-pixel touch input.

The combined static browser page passed eight state checks and four intercepted report comparisons per route. The keyboard routes checked focus after each transition. Clipboard writes were intercepted. These are scripted browser checks only. Human trials, speech output, real clipboard behavior and deployed behavior remain unverified.
