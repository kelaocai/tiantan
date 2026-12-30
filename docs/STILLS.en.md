# Project CoBuild · Component photography

[简体中文](STILLS.md) · [Open photo tasks](https://github.com/kelaocai/tiantan/issues?q=is%3Aopen%20is%3Aissue%20label%3Aphotography) · [Contributing](../CONTRIBUTING.en.md)

One accepted still counts as one contribution. No modeling PR or animation is required. Ask your agent to read [START.md](../START.md), choose a photography issue and show you previews before rendering.

1. **Choose a view.** Check existing submissions first. Use the issue’s model revision and proof script. Credit the model author and identify any conjectural details. A claim is nonexclusive. Photograph independent studies as such.
2. **Preview locally.** Show a 960 px draft for the requested view or two to three numbered alternatives. Estimate render time. Work on a copy. Wait for the participant to choose a view. Paid resources require separate approval.
3. **Render natively.** Lock the approved camera, light and framing. Use Cycles at 100% scale. Deliver one clean sRGB RGB/RGBA PNG, preferably 16-bit, long edge ≥3840 px and short edge ≥2160 px. Suggested sizes are 4096 × 3072, its portrait equivalent or 3840 × 3840. No upscaling, screenshots, collages, labels, watermarks or wireframes.
4. **Review.** Run `python3 tools/check_still.py renders/P-G04-B-v1.png` with Pillow. Inspect at 100% for noise, blur, aliasing, gaps, intersections and missing textures. Include a full-scale detail crop. File checks alone cannot establish native resolution or visual quality.
5. **Deliver with permission.** Prepare files and a draft reply locally. Obtain explicit permission before uploading or posting. Host authorized originals and reproduction data on a [release in your fork](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository) or another stable download. Verify anonymous access. Keep credentials, local paths, unlicensed assets, large scenes and masters out of Git. Submit reusable code separately with `Refs #number`.

Reply on the photo issue with the task, angle, version, photographer credit, model author, original PR and commit, preview and detail crop (under 10 MB each), download link, file name, dimensions, bytes, SHA-256, Blender version, camera position and target, lens or orthographic scale, lighting, samples, color settings, reproduction steps, limitations and confirmation of native rendering and permission to share.

Maintainers verify rights, attribution, download integrity and image quality. Record pending, reshoot or accepted status per view. Archive accepted files and records independently, count each distinct image once and retain separate photographer and model credits. Publish approved collections through project Releases. Pages carries previews and links only. Close a photo task only when the requested views are covered. Keep the modeling issue separate.

[Project license](../LICENSE) and [content terms](../LICENSE-CONTENT.en.md) apply. Commercial use requires prior written permission. Acceptance does not guarantee use or payment.
