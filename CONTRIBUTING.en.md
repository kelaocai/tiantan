# Contribute one change

[简体中文](CONTRIBUTING.md) · **English**

[Home](README.en.md) / [Shot index](docs/SHOTS.en.md) / [Checks](docs/TESTS.en.md)

Start with one source, one frame or one word. Record the original shot number, ID and local frame so others can locate it after a recut.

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

Release examples must come from a clean copy without personal assets. Preserve authorship and licensing. By contributing, you confirm that you can provide the material under [MIT](LICENSE) for code and [CC BY 4.0](LICENSE-CONTENT.en.md) for original art and text. For third-party material with extra conditions, share links and rights information first and keep the files out of the submission.
