# Open research · Temple of Heaven

[简体中文](README.zh-CN.md) · [Gujian](../README.md) · [Source catalogue](../docs/SOURCES.en.md) · [Visual atlas](../docs/atlas/README.en.md)

**Can a measured section settle a 52 cm question?** One drawing with a survey date and a common zero could tell us how high the hall floor sits above the terrace. You can help by finding a page, identifying a photograph or checking a calculation. You do not need to run Blender.

[![Terrace and floor levels in the film model, with an enlarged detail of three steps](../docs/images/research-en.jpg)](https://kelaocai.github.io/tiantan/research/?lang=en#QN-001)

## Choose a question

| Reader and issue | Question | A useful contribution |
| --- | --- | --- |
| [QN-001](https://kelaocai.github.io/tiantan/research/?lang=en#QN-001) · [#8](https://github.com/kelaocai/tiantan/issues/8) | Where do the extra 52 cm come from? | A measured section through the terrace, entrance steps and column bases. |
| [QN-002](https://kelaocai.github.io/tiantan/research/?lang=en#QN-002) · [#9](https://github.com/kelaocai/tiantan/issues/9) | Is the Circular Mound 5.17 or 5.71 m high? | Check the 2006 gazetteer, pp. 30–31, or a survey with defined endpoints. |
| [QN-003](https://kelaocai.github.io/tiantan/research/?lang=en#QN-003) · [#10](https://github.com/kelaocai/tiantan/issues/10) | How far do the three roofs reach? | Eave sections with the column axes, rafter elevations and tile ends. |
| [QN-004](https://kelaocai.github.io/tiantan/research/?lang=en#QN-004) · [#11](https://github.com/kelaocai/tiantan/issues/11) | Which bracket dimensions can we verify? | A label, eave tier and scale for Palace Museum model 资古建 00000745. |
| [QN-005](https://kelaocai.github.io/tiantan/research/?lang=en#QN-005) · [#12](https://github.com/kelaocai/tiantan/issues/12) | How does rain pass through a stone dragon? | A repair section or views of both ends of the same spout. |
| [QN-006](https://kelaocai.github.io/tiantan/research/?lang=en#QN-006) · [#13](https://github.com/kelaocai/tiantan/issues/13) | Which ceiling appears in this photograph dated to around 1945? | A caption from the negative series or a second view with identifiable framing. |

## Find a passage

Open **Sources** on any question. Choose a passage, follow the printed page and image number to the original, then use **Cite in a draft**. The draft includes the locator, links and the question that still needs an answer. **Share this passage** leaves out your notes. Both work offline. Opening an external source needs a connection.

- [Three steps](https://kelaocai.github.io/tiantan/research/?lang=en&entry=steps#QN-001) appear in two scans of one inspection table. Compare [the altar stairs](https://kelaocai.github.io/tiantan/research/?lang=en&entry=tiers#QN-001) to see which steps belong to the hall.
- [Page 057 of *The Temple of Heaven*, shared by Yixiaotang](../docs/atlas/QING-REBUILD.en.md#hall-057), has two puzzles. Which surfaces do the [two level marks](https://kelaocai.github.io/tiantan/research/?lang=en&entry=levels-057#QN-001) refer to? What does the [horizontal dimension](https://kelaocai.github.io/tiantan/research/?lang=en&entry=width-057#QN-003) span?
- [Did the diameter change?](https://kelaocai.github.io/tiantan/research/?lang=en&entry=diameter#QN-003) Open both photographs and find a feature visible in each. Their viewpoints differ.
- [Read the lower eave entry](https://kelaocai.github.io/tiantan/research/?lang=en&entry=lower#QN-004) in columns 4 and 5. The numbered strip counts from the right. The [museum object number](https://kelaocai.github.io/tiantan/research/?lang=en&entry=labels#QN-004) identifies a timber model.

## Recalculate an interval

[![The three terraces in the model beside three published heights. The actual survey endpoints remain open.](../docs/images/comparison-en.jpg)](https://kelaocai.github.io/tiantan/research/?lang=en&compare=ground.upper#QN-001)

Choose **Compare levels** and select A and B. The two lines show their positions in the model. The reader subtracts A from B. Swap them to reverse the direction. Sharing a question or drafting a contribution includes the selected interval and calculation.

- [Upper terrace to column base](https://kelaocai.github.io/tiantan/research/?lang=en&compare=upper.floor#QN-001) gives 5.72 − 5.20 = 0.52 m. Switch to [column base to top tread](https://kelaocai.github.io/tiantan/research/?lang=en&compare=floor.tread#QN-001) for 0.002 m. That small gap comes from two modelling choices. It tells us nothing about survey accuracy.
- [The Circular Mound total](https://kelaocai.github.io/tiantan/research/?lang=en&compare=ground.upper#QN-002) pairs the park entry with a quotation from the gazetteer. The reader preserves reported precision and marks estimates and quotations. Only model coordinates enter the calculation.
- [Compare three eave radii](https://kelaocai.github.io/tiantan/research/?lang=en&compare=lower#QN-003) on a common plan. Solid circles show the film and dashed circles show the lighting study. Switch tiers to see how the fit differs. Measuring an overhang also requires the position of the support.

In the [published readings](readings.json), `span` groups sources about the same part of the building. Check the original for the actual endpoints. Preserve metres as strings with the published decimal places. Give the source, scope and type of each reading and explain its limits in the question. The [comparison check](../tools/viewer/check-comparison.js) covers endpoints, citations, sharing and contribution drafts.

## Cite a detail in a photograph

The [middle-tier phoenix study (Chinese)](phoenix-spout.md) compares a profile photograph with six video frames. It distinguishes the open beak from the smaller hole inside. The upper dragon’s channel remains unresolved.

Can you see the passage behind [the spout’s mouth on F127](https://kelaocai.github.io/tiantan/research/?lang=en&region=F127.eb5deaac60fe.1136.720.696.522#QN-005)? The opening is visible. A section or a view from the other side could help trace the channel. Try the [painted brackets on E171](https://kelaocai.github.io/tiantan/research/?lang=en&region=E171.4019afd09723.276.684.1024.768#QN-004) or the [rim of the caisson on I007](https://kelaocai.github.io/tiantan/research/?lang=en&region=I007.ea5dea982e1e.10.148.1064.798#QN-006). I007 is a modern reference photograph. The historic photograph JS04-069 remains at the archive.

1. Under **Photographs**, choose **Inspect**. Tap the overview to move the box, use the slider to zoom, or nudge it with the arrow keys. Hold Shift to move ten pixels at a time.
2. **Copy link** lets another reader open the same area. **Cite this detail** adds its location, source, author and licence to a local draft. Your notes stay out of the link.
3. The four numbers give the left and top offsets, width and height in pixels on the atlas WebP. They cannot establish dimensions on the building. A detail and the full photograph count as one observation.

The [example regions](details.json) use the first 12 characters of the preview’s SHA-256 checksum to identify its version. If a preview changes, inspect and update its example before rebuilding. A mismatched link opens the question with a warning. The [browser checks](../tools/viewer/check-details.js) compare the selected pixels with the overview, test both languages and check the citation and privacy controls.

## Open the reader

[Open the interactive reader](https://kelaocai.github.io/tiantan/research/?lang=en) or download the repository and open **`docs/atlas/research/index.html`** in a browser. GitHub's file view shows source code. No server or account is needed to read the local pages. The catalogue, diagrams and permitted previews travel together. Following an external source requires a connection.

- Select a level or radius, or switch to photographs. The diagrams show model parameters. Cutaway details are schematic. A radius taken from the building axis differs from an overhang measured from a column.
- Search by part, shot, archive or plate ID. A filter includes a question when it matches one of its individual claims. A separate note identifies the matching label.
- Follow **Locate in 3D** for a question with a matching component. The full checkout includes the studio. The smaller atlas ZIP omits the studio. A link in the studio's selection panel returns to the corresponding question.
- **Share question** copies the public research request. It excludes your notes, attribution and local path.

## Contribute a source

1. Select **Contribute evidence**. Identify an edition, page, drawing, archive number or stable original URL. Say when and where it applies. For dimensions, name the unit, scale, zero and endpoints. For photographs, note the viewpoint and any lens correction you know about.
2. State which claim changes and what the material cannot establish. A crop and its parent image count as one observation. Cite restricted items without uploading them. Omit private contact details.
3. Preview the Markdown and copy or save it. Entries stay in memory for this tab, separated by question. Reloading the page discards them. **The reader never posts or creates an issue.** A blank credit omits your name from the research history. A public GitHub contribution still shows your account.
4. Click **Open issue** and paste the draft into the matching GitHub discussion. Check it before posting. You can also include a reference in a [documentation PR](../CONTRIBUTING.en.md).

## Read the labels

| Label | What has been established |
| --- | --- |
| Verified | The specific quotation, observation or calculation was checked. A verified catalogue entry may still misidentify a building. |
| Supported | An image or document supports this reconstruction, with detail left to interpretation. |
| Conflicting accounts | The records differ, or the measurement boundaries may differ. |
| Inferred | A modelling choice follows from related evidence and awaits direct confirmation. |
| Open question | The available material does not settle the claim. |

A reviewer checks the original, date, scope, independence and reuse terms before updating an individual claim. Record the decision and date in `history`, with public credit only by request. Preserve superseded readings. A change to geometry, materials or cameras needs separate review with before-and-after frames.

[The reconstruction records](../docs/atlas/QING-REBUILD.en.md) locate the step count in a repair table, the three bracket entries in figure 18 and the 1899 inspection order. The reported 1894 drawing still needs an item record and inscription.

## Maintain the records

In [locators.json](locators.json), keep each passage ID stable. Its references must match one claim exactly or identify one claim by a unique subset. The reader inherits the claim’s status and the original links. Give the location, the reading, any limitation and a specific request for further evidence. Only credited previews may form a photo pair. The [source guide check](../tools/viewer/check-locators.js) exercises both languages, citations, invalid links, privacy and the atlas route.

Edit [questions](questions/) using the [schema](schema.json). Pairs are `[Chinese, English]` as in the atlas. Keep IDs stable. Existing references reuse [sources.json](../sources.json) and [catalog.json](../docs/atlas/catalog.json). Add only missing sources to [references.json](references.json). When a question uses plates, put two licensed previews first. Additional records may be links only.

Keep `issue` null until the corresponding discussion is approved and exists. Then set its numeric ID. The build generates bilingual drafts, the reader data and the studio index without network requests. Do not edit these outputs by hand.

```sh
python3 tools/atlas.py
python3 tools/atlas.py --check
python3 -m unittest discover -s tests -p 'test_research.py' -v
```

To check a static copy, choose a new empty folder. The second command adds the studio alongside the atlas. The ZIP contains the atlas and reader only.

```sh
python3 tools/atlas.py --check --site renders/atlas-preview
python3 tools/showcase/stage_site.py renders/atlas-preview/explore --revision "$(git rev-parse HEAD)"
python3 -m http.server 8732 --bind 127.0.0.1 --directory renders/atlas-preview
```

Open `http://127.0.0.1:8732/research/?lang=en#QN-001`. Run [the browser check](../tools/viewer/check-research.js) from that page or the extracted ZIP. It covers both languages, diagram controls, photo credits, filters, drafts and navigation. [Film and toolkit regression checks](../docs/TESTS.en.md) remain separate.
