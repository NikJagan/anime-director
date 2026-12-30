# Make a clip with Kling

Kling is an AI model that turns pictures and a written prompt into a short video with sound. You pay for every second it makes, about $2 for ten seconds (30 December 2026).

You need finished pictures and a prompt. [Make them first](prompts.md) if you don't have them.

There are two ways to send them:

| | Paste it yourself | Let the studio send it |
|---|---|---|
| **You need** | An account on any site that has Kling | A film in the studio with a checked script, and an account at [Kie](https://kie.ai), a site that sells access to Kling |
| **You do** | Copy the prompt, add the pictures, download the clip | Say yes in a small window |
| **Good for** | Your first clip, or a plan you already pay for | Many clips. Prompt, pictures, price and result are kept together |

Do you have a board and a prompt but no film yet? Then paste it yourself. The studio only sends clips that belong to a film. It wants the script checked first, and a real anime or manga moment for the shot, or your word that it can do without one.

## Paste it yourself

1. Say what you need, for example: `/anime-prompt 10 seconds, she waits for the kettle, use kitchen 1.png and kitchen 2.png`.
2. Open the site you use. Choose the same model, length and shape as the prompt.
3. Add the pictures.
   - A numbered board goes in alone, as the start picture. Some sites call it the first frame. Leave the end picture empty, and don't add the single pictures.
   - If the prompt names `@image_1`, `@image_2` and so on, add the single pictures as references, in that order.
4. Paste the prompt without changing it.
5. Read the price on the site before you press the button.
6. Download the clip into your film folder and ask: "Compare take 1.mp4 with the plan. Did the reactions get their time?"

## Let the studio send it

This is what happens from the prompt to the finished clip:

```mermaid
flowchart TD
  a[Pictures and prompt] --> b[Two reviewers compare them]
  b --> p[You see the pictures, the length and the price]
  p --> c{Send it?}
  c -->|change something| a
  c -->|no| d[Nothing is sent]
  c -->|yes| e[One clip is ordered]
  e --> f[The studio measures what came back]
  f --> g{Do you like it?}
  g -->|yes, or with a trim| h[Into the film]
  g -->|no| a
```

### 1. Get a key

Make an account at [Kie](https://kie.ai), buy some credits and create a [key](https://kie.ai/api-key). A key works like a password that spends your money. If the page offers a spending limit, set one.

### 2. Give the key to your app

Never paste a key into a chat or a file. Open a terminal, type the line for your computer and press Enter. It then asks for the key. Paste it and press Enter again. You won't see the key itself. Windows shows stars, a Mac shows nothing.

Windows, in PowerShell:

```powershell
$env:KIE_API_KEY = [Net.NetworkCredential]::new('', (Read-Host 'Kie key' -AsSecureString)).Password
```

Mac or Linux:

```sh
printf 'Kie key: '; read -rs KIE_API_KEY; export KIE_API_KEY
```

Stay in that window, go to the **anime-studio** folder and check:

```sh
python tools/film.py setup
python tools/kie.py balance
```

After the first command look for "Kie key in environment". If it stands under "Here already", the key is there. If it stands under "Later", type the key line again. The second command shows your credits and sends no pictures. On a Mac or Linux type `python3`.

Now start your app from the same window, with your film: `claude --add-dir "../My film"` or `codex --add-dir "../My film"`. When you close the window the key is gone, so do this step again next time.

An app you start with a click can't see the key. If the window doesn't know `claude` or `codex`, you only have the desktop app. Install the terminal version first ([Claude Code](https://code.claude.com/docs/en/setup), [Codex](tools.md#make-a-picture)), or paste the prompt yourself.

### 3. Ask for the clip

> Make this shot through Kie: the last train, board 1. Show me the prompt, the pictures in order, the length and the price before anything is sent.

The studio fills in a folder for this one clip and has two reviewers compare the prompt with the pictures. Then it shows you all of it.

### 4. Say yes, once

A window opens. It names the model, the length, the shape, the credits, your balance and every picture that will leave your computer. If the shape says "source", the clip gets the shape of your picture. **No** is already selected.

One yes buys one clip. If a picture or a word changes, or you want another try, it asks again. The price in the window is the one the studio looked up. It can't stop Kie from charging something else, so compare it with [Kie's page](https://kie.ai) now and then.

### 5. Look at what came back

The clip is saved as `result.mp4` in the folder of that take. The studio lists the cuts and tells you how long each reaction lasted beside what you asked for.

Watch it once without sound and once with. Then say one of these:

- "Keep it."
- "Keep it, but start after the board." The first frames can show your pictures.
- "Her look is too short. Can we fix that in the edit?" Try this before you pay again.
- "New take." You get a new price and a new question.

## What it costs

Kie's prices on 30 December 2026, in full HD. Other sites have their own.

| Model | Length of one clip | Credits for a second | Ten seconds |
|---|---|---|---|
| Kling 4.5 | 3 to 45 seconds | 44.2 | about $2.20 |
| Kling 3.0 Pro | 3 to 15 seconds | 20.2 | about $1 |

You will throw some clips away. Plan for two to four times the seconds you show, so about $25 to $55 for one finished minute with Kling 4.5.

## When something goes wrong

| What you see | What to do |
|---|---|
| "Set KIE_API_KEY privately" | The app can't see the key. Do step 2 again and start the app from that same window |
| "Kie request failed" when you ask for your credits | The key is wrong, only part of it was pasted, or the internet is off. Nothing was ordered. Copy the key again and repeat step 2 |
| No window opens | Look behind your other windows. With Python from Homebrew on a Mac run `brew install python-tk`. Or [say yes in the terminal](kie.md#terminal-approval-and-recovery) |
| "Still waiting" | Kling is still working. Say "keep watching the same clip". That doesn't order a new one |
| "Do not resubmit", or the internet drops out | Look at your history on Kie first. The clip may be there, and paid |
| A picture is refused | Use PNG or JPEG up to 30 MB, at least 300 pixels on each side, and no very long or narrow shapes |
| The clip isn't what you wanted | [What to change](prompts.md#when-the-clip-comes-back-wrong) |

The commands behind all this, and which settings each model takes, are on [the page the studio follows](kie.md).
