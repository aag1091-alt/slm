# NetConfig research site

The root and four section pages are built from tools/build.py. Run from the root with Python 3.10+.

    python tools/refresh_stats.py
    python tools/build.py
    python tools/check.py

## Automatic publication

[Refresh NetConfig](https://github.com/aag1091-alt/slm/actions/workflows/refresh.yml) polls public sources at 00:17, 06:17, 12:17 and 18:17 UTC. GitHub may delay scheduled runs. Use Run workflow on main for immediate refresh, or send a netconfig-published repository_dispatch to this site repo from an authorized publishing pipeline. A release on this site repo also triggers it. No Hub credentials or inference are needed.

### Publish a model

The [NetConfig uploader](https://github.com/aag1091-alt/netconfig-tinker-demo#automatic-netconfig-releases) adds release tags automatically on stable root uploads and converts adapter-folder scores.json to comparison.csv. Use a checkpoint subfolder for experiments. For manual publication outside that uploader, add these tags to the model card YAML alongside the existing tags. Replace the example version and ISO date at each stable release.

    tags:
      - netconfig-stable
      - netconfig-version-v72
      - netconfig-release-2026-12-23

One current version per model repo. The newest three by release date appear, with Inkling first if selected. Card edits do not change the order. The initial three use repository creation dates until tagged. netconfig-retired, netconfig-prerelease and netconfig-experimental override stable. Keep experimental checkpoints separate from the published default. Download counts are rolling repository totals, including any variants in that repository.

### Publish a comparison

The [benchmark publisher](https://github.com/aag1091-alt/netconfig-stateful-bench/actions/workflows/comparisons.yml) mirrors uploader CSVs every six hours, 30 minutes before the site poll. A push of results/<run-name>/scores.json or evaluation.zip containing scores.json also generates the table automatically. For custom evaluations, commit results/<run-name>/comparison.csv on main in [netconfig-stateful-bench](https://github.com/aag1091-alt/netconfig-stateful-bench/tree/main). Use letters, digits, dots, underscores and hyphens for run names, starting with a letter or digit. Include checkpoint, track, correct and total columns, one row per checkpoint and track. Use identical cases and totals for each track within a file. The latest three tables by file commit date are linked to their exact revisions. Other formats and prose are not imported. Keep the dated reference explorer separate from new scores. Review its interpretation and assertions together before changing the frozen comparisons.

Temporary network failures retry. A failed collection or check leaves the prior published snapshot intact. Inspect the Actions log and rerun after correcting a source. The build and checks work offline. Run python -B tools/test_refresh.py for rotation and score tests.

Preserve the Search Console file, CNAME, optional GA4, private daily counters and incoming log anchors. The old log remains in Git history at bdd2ae9. The research-log counter groups visits to all five research pages. The interactive incident dashboard keeps its own counter. The offline study has no tracking.

## Reviewed YANG and NetConfEval aggregates

assets/yang-results.csv is a reviewed public aggregate series, independent of tools/activity.json. Record passed cases on Bench214 and v1 separately, mean percentages for the 1,665 translation and 1,680 conflict requests, and correct flags out of 1,680. Empty means unavailable, pending means unfinished, and zero is measured. The archived Inkling figures use the aggregate fields of yang-learn/tinker-bench at netconfig-slm revision 8a07db2acc4a2ab1013abe1ce9ba27e135b96a4e. Add only verified public aggregates. Never copy prediction files or private logs into the site. Keep the stable selection separate from research rows.

The scheduled refresh reads this series on every build. The original Stateful Bench table falls back to tools/inkling.csv when newer publications rotate it out. Run python tools/check.py after rebuilding to verify retention.

## Beat NetConfig 4B

The browser creates a GitHub issue draft with a version marker, track, public model label and answers in the supplied JSON key order. Keep the question order fixed. Each scheduled run regrades open submissions using tools/leaderboard.py before building the two boards. Close or lock a submission to exclude it. Names are self-reported. Only the public handle, issue number, label and derived scores enter the board snapshot. Original reference totals are checked by tools/test_leaderboard.py.

## Daily incident and local MCP
The build regenerates daily/index.html, mcp/index.html and mcp/netconfig.py from tools/build_practice.py, tools/server.py.in, mcp/models.json and the public challenge JSON. Keep the 12 quick IDs in their current order. The UTC epoch day modulo 36 selects site (mod 12) and option order (0, 7, 42 in blocks of 12). The server uses stdio and the public answer key. Never add private inputs. Update the pinned catalog manually when local formats change. Test with Python 3.10+ and mcp==1.30.0 via python tools/test_practice_mcp.py. No model required.
