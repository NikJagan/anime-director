# Generate a Kling take directly from the studio

The procedure the studio follows. To make a clip yourself, start with [Make a clip with Kling](kling.md).

Codex or Claude Code can prepare a local preview, open a confirmation window, upload approved pictures, submit one job, monitor it and save the original MP4. Use the same host for the full session. You do not need to paste a prompt into a video website.

## Set up once

Use your own [Kie account](https://kie.ai/api-key) and a dedicated key. Set a provider spending limit if available. Set **KIE_API_KEY** in the private environment of the process running the host. Do not enter it into chat, a project file, a command argument or a screenshot. Restart the host after changing its environment. The toolkit uses Python 3.11+ and its standard library.

For a one-session setup, open a terminal in the toolkit root. On PowerShell run `$env:KIE_API_KEY = [Net.NetworkCredential]::new('', (Read-Host 'Kie key' -AsSecureString)).Password`. In a Mac or Linux terminal run `printf 'Kie key: '; read -rs KIE_API_KEY; export KIE_API_KEY` as one line. Enter the secret only at the hidden terminal prompt. Start `codex` or `claude` from that same shell. Close it after use. For a desktop host, use its secure environment settings or launch it from that shell. An already running instance may still have the old environment.

Run `python tools/film.py setup` to check presence locally. Ask the host to run `python tools/kie.py balance` to check the account. This contacts Kie and sends no footage. Never print the environment to diagnose a missing key.

## The creator's prompt

> Use direct Kie generation for this shot. Find our closest approved example. Check the performance, camera, reference order and pacing with the studio. Tell me how long the reaction actually remains on screen. Show me the exact prompt, stills, one-run price and predicted balance before I decide. After my confirmation, submit once, follow the same task to completion, save it in my film and check the real take.

## Studio procedure

1. Follow [the animation guide](../skills/anime-studio/references/animation.md) through the input reviews. Use `python tools/motion.py init FOLDER` to create the files. Replace FOLDER with the quoted take directory inside the selected film. Only reuse a folder that has never been handed off. Set service to `kie`, unit to `credits`, resolution to `1080p`, and quote to the verified **total** for this request. Set duration_seconds to a whole number. Choose the route below and fill the rest of motion.json.
2. Run `python tools/kie.py preview FOLDER` offline. Inspect the local paths in place of upload URLs and check the actual images in order. Review the exact settings, output size, sound mode, meaningful action, recovery and both adjoining shots. Inspect the studio's real timing report. Check the provider's current constraints, price and permissions before each run. The tool does not calculate a tariff. The quoted limit is a local consent check. It cannot force Kie to charge that amount.
3. Run `python tools/motion.py status FOLDER`. Record the independent input reviews for this ID. The full ID covers the prompt, settings, ordered images, beats.csv and local whole-film script review. Only prompt text, approved images and provider-specific settings leave the computer. Keep review notes and study materials local. Show the [reference board and timed script](../skills/anime-studio/references/director-loop.md#shot-approval-in-chat) in chat with the exact prompt and quote before asking to proceed. A textual prompt must itself be safe to send.
4. After the director asks to proceed, the host runs `python tools/kie.py submit FOLDER --version ID --ask`. This opens a local desktop confirmation after checking the current balance. The director checks the version and clicks Yes for this specific upload and expense. Declining leaves the take unsent. Agents must never click for the director. If the desktop blocks windows, use the terminal option below.
5. Run `python tools/kie.py poll FOLDER --wait`. It checks the saved job every ten seconds for up to ten minutes. Repeat poll on the same folder if still processing. It never starts another generation. Confirm status and reported cost from handoff.json. Unknown charges stay unknown.
6. Run `python tools/motion.py status FOLDER --take result.mp4`. Review the real output, detected cuts and both neighbours at speed. Record the pacing editor's READY first, then both output reviews, with the returned output ID. Keep the downloaded original. Edit copies separately.

## Supported direct routes

| Exact model | Input order and settings |
| --- | --- |
| [kling-3.0/video](https://docs.kie.ai/market/kling/kling-3-0) | One start or start and end. Pro, single shot, 3–15 seconds. audio `on` or `off`. aspect_ratio `16:9`, `9:16` or `1:1`. Match frame shape. |
| [kling-4.5-preview/image-to-video](https://docs.kie.ai/market/kling/v4-5-preview-image-to-video) | Start or start and end. 3–45 seconds, audio `on`, aspect_ratio `source`. Use matching frame shapes. |
| [kling-4.5-preview/reference-to-video](https://docs.kie.ai/market/kling/v4-5-preview-reference-to-video) | 1–9 ordered stills, each named in the prompt as `@image_1` through the actual count. 3–45 seconds, audio `on`. Choose 16:9, 9:16, 1:1, 21:9, 4:3 or 3:4. The video may open on the reference pictures. Check the first two seconds frame by frame and trim. |

Use permitted PNG or JPEG images. On 30 December 2026 both 4.5 routes took up to 30 MB, at least 300 pixels on each side and a shape between 2:5 and 5:2. The tool checks those before it asks for money. Check the linked page for changes and for prompt length. Both 4.5 routes here request a final take. Kie also offers a cheaper 480p draft that can become the final for a second charge. This tool doesn't use it. On paper a draft saves money from the second take of a shot (11.8 credits a second against 44.2, 30 December 2026). No automatic fallback. Consult [upload](https://docs.kie.ai/file-upload-api/upload-file-stream), [credit](https://docs.kie.ai/common-api/quickstart) and [job status](https://docs.kie.ai/market/common/get-task-detail) if troubleshooting.

## Terminal approval and recovery

On a machine without a working Tk desktop, the director can run `python tools/spend.py approve PROMPT SETTINGS REF1 BEATS SCRIPT --service kie --top-cost CAP --unit credits --words "MY EXACT DECISION"` in a separate terminal. Replace the file placeholders with **all** paths from motion status in order, quoting each. Replace REF1 with however many images are listed. Include beats.csv and the script review last. The host then runs submit with the same version and without `--ask`. Use one approval path only.

The local authorization is consumed before the first upload. A manual handoff and direct submission share the same lock and receipt. Never run both. Upload or submission failure can leave a spent local authorization without a charge. If the receipt says “submission uncertain”, inspect Kie history and reconcile the job before doing anything else. With a recorded task ID, resume by polling. Without a recorded ID, use the dashboard to retrieve an existing result. Never delete a receipt to force a retry. A fresh paid attempt requires a new folder and explicit authorization. Do not expose download links, tokens or API responses in logs.
