---
title: "DCO attribution correction for GAAM PRs 196–212"
nav_exclude: true
artifact_type: "Contribution provenance correction"
normative_status: "Informative record"
---
# DCO attribution correction for GAAM PRs 196–212

The 17 consecutive squash merges below contain `Signed-off-by: Codex` in their merged commit messages. This was an automation attribution error: the contributor had authorised use of his established DCO Signed-off-By in the work sessions, but the automation configured a Codex identity and supplied that trailer to the merges. Passing DCO checks on the PR heads did not correct the merged trailers. This record is a correction to the public provenance trail, not an assertion that the immutable messages below have changed or that an issue comment substitutes for a DCO trailer.

| Merged PR | Original main commit |
|---|---|
| [#196](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/pull/196) | `6e220fff0b7f847bd304ffc8a8c1362e6504a715` |
| [#197](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/pull/197) | `f8deb05bf6698a711a19cfb6c4a74663a74f1e56` |
| [#198](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/pull/198) | `45de92c7f780755dbf139d0d7e00b0ed47b9324e` |
| [#199](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/pull/199) | `2d6bb786564bf8c136376f2629e9b9a2ff0b0361` |
| [#200](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/pull/200) | `32df66c6a5004387e0ab6c658148ed33208d6b9e` |
| [#201](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/pull/201) | `d38fb0163a7654b568e00c4f7f3062a34b9bc046` |
| [#202](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/pull/202) | `e15bf137e1254a231aff437eeaf93070366b2611` |
| [#203](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/pull/203) | `a2e0683d4601ce7649cbd007ddd60ac5c24e9ae1` |
| [#204](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/pull/204) | `23c80c987f05154e648abe6c55a615a07385a7b6` |
| [#205](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/pull/205) | `1962d130d7733b4fd146039caa2fb713c628aae5` |
| [#206](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/pull/206) | `47e3133e17a8aa2d954dc0597df2fcb156ddf642` |
| [#207](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/pull/207) | `eb8cb2cdf53c77bde10c5980c0ee2b0bd04b3cd7` |
| [#208](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/pull/208) | `eb1fa687a78051fd126d97ca297b94fa6e04b9d9` |
| [#209](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/pull/209) | `a720b5ed291feada4c54a1ff12002bc6d6aa4f51` |
| [#210](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/pull/210) | `9ec9949aab9326b36ff96b88b5fec82b31f4e2a7` |
| [#211](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/pull/211) | `e4b1d1e8945bed1b0e0ea58aac9c8f8a0b76426a` |
| [#212](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/pull/212) | `491d26fad1f9ce805f2619371ec4d6b8ebfc5e90` |

The previously established contributor sign-off is used on this correction commit and for subsequent contributions. The listed commits remain at their original SHAs so existing tags, PR discussions, issue citations, CI runs and historical evidence remain interpretable. Their content, validation results, and normative/release status are not altered by this record. A literal replacement of the trailers in those commits would require rewriting this complete ancestry and all descendant SHAs; the active `protect-main` ruleset prohibits non-fast-forward updates and grants no bypass to the current connection. Such a rewrite would also strand existing GitHub merge and evidence references. This append-only record is therefore the bounded correction; it does not claim to make the historical commits individually DCO-signed by the contributor.
