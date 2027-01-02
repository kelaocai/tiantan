# Contribute one change

[简体中文](CONTRIBUTING.md) · **English**

[Home](README.en.md) / [Shot index](docs/SHOTS.en.md) / [Checks](docs/TESTS.en.md)

Start with one source, one frame or one word. Record the original shot number, ID and local frame so others can locate it after a recut.

**[Photograph a component](docs/STILLS.en.md)** · [Pick a view](https://github.com/kelaocai/tiantan/issues?q=is%3Aopen%20is%3Aissue%20label%3Aphotography) and contribute one native 4K still.

## Contribute a source

Look for an existing question in [Open research](research/README.md). Keep its `QN-` ID and choose **Contribute evidence** in the [reader](https://kelaocai.github.io/tiantan/research/?lang=en). Give the original source, page or drawing number, date, location and the specific claim it supports or challenges. For measurements, include the units and both endpoints. Save the Markdown locally. The reader sends nothing.

For a height correction, [choose the endpoints](https://kelaocai.github.io/tiantan/research/?lang=en&compare=upper.floor#QN-001) before drafting. The draft includes the model calculation. Give the original units, survey datum and drawing number separately.

Copy the draft, choose **Open issue**, and paste it into the linked discussion. Your GitHub account will be visible when you post. While a topic is under review, keep your draft or include the reference in a documentation PR. For restricted images, provide a citation only. Specify a public credit if desired. Evidence and geometry changes are reviewed separately.

## Add a toolkit component

For a [Gujian](docs/TOOLKIT.en.md) change, start with a small Python example or a `building.json` file. Specify metres, parent and child anchors, the intended appearance and which dimensions are design choices. Test one successful placement and one mismatched joint. If the public examples change, rebuild their preview packets and include a screenshot. The documentary uses a separate command and scene. A change to its historical interpretation should identify the relevant shot and source.

## Choose a scope

| Change | What to include |
|---|---|
| Historical correction | Original source, exact page or time, reasoning and affected shots |
| Wording | Relevant `shot.json`, `text.json` and any affected `sources.json` entries |
| Component | Stable ID, evidence, historical period and occlusion checks |
| Camera | Separate variant folder, sample frames and change summary |
| New cut | A new `edits/<id>.json` referring to existing shots |
| Tool fix | Reproduction steps, behaviour change and a regression test |
| Translation | Matching entry in `desk/en.json` or the paired Markdown pages |

Mark unverified numbers as leads. Check author, edition and repost history. Prefer survey records, quoted source passages and dated photographs with a known location. Identify inferences and illustrative actions clearly.

## Project CoBuild: competing component proposals

A claim records intent, not exclusive ownership. Review the existing proposals, then comment with what you plan to test, your evidence and your expected first draft date. You can start with a small evidence note or a model comparison before committing to a full build. Maintainers compare evidence, reproducibility and assembly fit, and may select or combine the best contributions with attribution. Use `Refs #N` in candidate PRs; claiming or merging a first draft does not automatically close the issue. Existing drafts remain open to improvements; preserve the original authorship and commit history.

> **Project CoBuild · 众筑计划**
>
> RightOS Technology plans to promote and distribute the work through YouTube and distribution partners, and to license high-resolution images and footage through stock media platforms. If a release featuring your model or render earns revenue, we plan to share that revenue with you and other contributors for as long as the release continues to earn.
>
> We plan to track contributions through Git commits and a list of contributions used in each release, and to credit contributors in published files using C2PA. **Before you claim a task**, consider the time and computing resources you’ll provide. Eligibility, calculation methods, rates and payment schedules are still undecided. Claiming a task or having a PR merged does not guarantee payment. The [project license](LICENSE) remains unchanged.

## Work independently

```sh
git switch -c feat/dragon-light
python3 tt.py check
python3 tt.py demo
python3 tt.py new dragon dragon-light
python3 tt.py adjust dragon-light 50 68 --stops 0.2 --apply
python3 tt.py plan dragon-light --bare
```

Give variants distinct IDs. Select a variant in the relevant edit list. It keeps the parent’s construction clock and original shot number. Identify affected shots before modifying shared geometry or lighting. Shared corrections to existing text can go directly in the relevant files.

1. Use a branch prefix such as `feat/`, `fix/`, `docs/`, `refactor/` or `chore/`. Keep each pull request focused.
2. Run `python3 tt.py check` and `python3 -m unittest discover -s tests` from the root. Use `proof` for small previews. If Metal is unavailable, specify which 3D checks you skipped.
3. Describe the shot, old and proposed readings, evidence and results. Attach exported storyboard notes for timing issues. Review media, metadata and permissions before sharing.
4. Run `git diff --cached --check` and `git diff --cached --stat`. Stage explicit paths. Keep recordings, fonts, third-party images, private configuration, caches and large exported scenes local.

## Maintain the baseline

Edit Chinese text in the original shot, chapter and source files. Edit English reading text under the same IDs in [desk/en.json](desk/en.json). Keep names, dates and the distinction between observed and inferred details aligned. Use `python3 tools/guide.py` to rebuild both languages of the shot and source indexes. Personal edits and variants do not need new index entries. Test language changes with the [storyboard checklist](docs/TESTS.en.md#check-both-languages).

Changes to shared geometry, material colours or rendering can invalidate sample inputs. Reshoot plates and stills, verify them and then update manifests. Never change hashes alone to simulate a reshoot.

Release examples must come from a clean copy without personal assets. Preserve authorship and licensing. By contributing, you confirm that you can provide the material under the [project license](LICENSE) for code and original content. For third-party material with extra conditions, share links and rights information first and keep the files out of the submission.


## Contributor recognition

The atlas credits adopted public contributions without ranking people by commit count. After accepting a new contribution, maintainers update the public name, GitHub account and PR references in `docs/atlas/contributors.js` and mirror them in `docs/daylight/contributors.js`. Credit links are for attribution and sharing; they do not grant commercial rights or promise payment.

### Contributor recognition

After a reviewed PR is merged into `main`, GitHub Actions updates the atlas contributor roster using the accepted PR history: public GitHub identities, avatars, profile links and merged PR references. Human authors are deduplicated by their stable GitHub user ID; unmerged PRs, bots and PRs to other branches are excluded. Confirmed roles and summaries in `tools/contributor_overrides.json` are preserved. New contributors start with their GitHub login and accepted PR count, without inferred identity, rights or payment claims.

Maintainers can run `Update contributor credits` manually from Actions, and a daily reconciliation also runs. The job changes only the two roster assets and the offline atlas ZIP on the Pages branch. Incomplete results fail closed rather than overwriting previously accepted credits. To refresh the offline source seed, save `gh api --paginate --slurp 'repos/kelaocai/tiantan/pulls?state=closed&base=main&per_page=100'` to `/tmp/tiantan-prs.json`, then run `python3 tools/sync_contributors.py --input /tmp/tiantan-prs.json --source .`.
