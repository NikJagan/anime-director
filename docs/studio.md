# How work moves through a production

See [the production walkthrough](studio-practice.md) for evidence on layouts, rough cuts, picture replacement and sound.

These are design decisions for a small agent-assisted film team. The sources describe different productions. They do not establish a universal process or an internal studio manual.

## Put someone in charge of the cut

[MAPPA's public structure](https://www.mappa.co.jp/company/) distinguishes production and animation work and lists backgrounds, color, photography and editing among its specialties. [Its recruiting descriptions](https://www.mappa.co.jp/recruit/) make assignments and collection part of production work. [WIT's production interview](https://recruit.witstudio.co.jp/interview/interview-7) connects materials, staffing and schedule problems with the quality and cost of the finished work. Our parent keeps a cut record with an owner, dependency, approved version and next decision. A pass on the drawing alone cannot close the cut.

[WIT's animator interview](https://recruit.witstudio.co.jp/interview/interview-4) describes discussing cuts with the episode director before choosing poses. [Benjamin Faure's production interview](https://fullfrontal.moe/mappa-benjamin-faure/) describes the value of detailed layouts for downstream work. Our layout director gives action and motion the same horizon, camera side, lead foot, lens intention, object positions and start/end poses. Ask for a new angle only when it shows new information. The [AJA announcement](https://aja.gr.jp/info/1716) identifies a further production handbook for study.

## Separate finding, writing and testing

[Reiko Yoshida on research](https://www.hai-furi.com/special/report/) discusses handling specialized material. [Her screenwriting interview](https://gigazine.net/news/20240523-dededede-reiko-yoshida-interview/) is useful for thinking about what a person does in a scene. Give the researcher one decision. Ask for a source, what was observed, a limitation, and one playable consequence. Let the writer replace exposition with a prop or behavior. Have a different editor track what the listener knows. Read the draft aloud and time the caption with the reveal.

Example exercise. A child insists the homework is done. The adult slides a still-wrapped pencil across the table. The child quietly switches the subject. Test the scene without the adult saying a word. If the audience cannot see the wrapper, fix the staging before writing a new explanation.

## Give the beat its after

Hayao Miyazaki, talking to Roger Ebert, calls the time between claps *ma* and says constant tension leaves an audience numb ([excerpt](https://vanderburg.org/blog/2002/09/23/emptiness.html), [original](https://www.rogerebert.com/interviews/hayao-miyazaki-interview)). Naoko Yamada describes stretching a single-page slap in *A Silent Voice* so the audience could follow both people before, during and after it ([interview](https://anime-etc.net/p/6880d3ca/)). Anna Nagase recalls director Tatsuo Sato leaving a short gap where a character would be thinking ([interview in Japanese](https://entax.news/interview/202612271200.html)).

So one role owns time and nothing else, and it reads the script, the boards and the cut. We tested the idea on a finished cut. Most of the rushing came straight after important lines, and much less of it between scenes.

## Cut the explanation, then listen to the line

Screenwriter Kenta Ihara was told to write *Sentenced to Be a Hero* with no internal monologue, which ruled out explaining the world that way ([interview](https://www.animenewsnetwork.com/interview/2026-05-27/show-dont-tell-sentenced-to-be-a-hero-director-hiroyuki-takashima-screenwriter-kenta-ihara/.237128)). Deko Akao warns that swapping a character's words can stop them being that character, and asks the director how fast each person talks before writing ([interview](https://en.mantan-web.jp/e_article/20250816dog00m200012000c.html)). Isamu Ueno recorded his gag show's actors first and drew to their timing ([interview in Japanese](https://www.shopro.co.jp/tv/jimoto-anime/interview.html)).

So a second person reads each draft cold, and the timing follows a real read of the lines. The humanizer finds the habits of AI prose. The script pass says which of its rules change in speech.

## Comedy needs someone who means it

Taichi Ishidate says pushing hard for laughs would have sunk his adaptation of *CITY* ([interview](https://en.mantan-web.jp/e_article/20250726dog00m200050000c.html)). A Precure episode is praised for a pause in the middle of a shot that lets viewers enjoy the absurdity ([Sakuga Blog](https://blog.sakugabooru.com/2021/09/23/i-just-love-tanaka-and-soty/)).

## Keep the team small on any one shot

Anthropic reports that agents split by job title can spend more on coordination than on work, and that a separate checking agent works well across many kinds of task ([article](https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them)). The roles are a list to choose from. Two to four on one decision is usual. Checkers get clear criteria, because their most common failure is passing work too early.

We found no director interview that gives frame counts for pauses or a rule for choosing shot sizes. The numbers in the pacing guide and the tables in the shot guide are our working advice.

## A director for each kind of scene

A fight, a joke, a quiet meal and an argument fail in different ways, so each has a lead with a page of its own. The lead gives a direction at five points and never approves the work. We keep one lead per scene, because Anthropic's account above warns about the cost of handing work around. The rules behind each page are in [scene research](scene-research.md).

## Sound joins at the plan

Japanese sound teams hold a sound meeting and a music meeting before the voices are recorded ([order of work](https://onseiren.com/onseiseisaku/douga)), and [Junichi Sato](http://animestyle.jp/2022/01/17/21317/) draws music on the storyboard itself. So the sound department joins at the plan, and a separate reviewer measures the final mix.

## Rules, and checks that run by themselves

Shared rules stay near 100 words and each role under 170. In one test with 500 instructions at once the best model followed 68% ([study](https://arxiv.org/abs/2507.11538)). Agents also praise their own work ([Anthropic](https://www.anthropic.com/engineering/harness-design-long-running-apps)), so makers never issue a verdict. One exception: the script doctor may rewrite lines, so the editors and the scene's lead read them before you approve the script.

Only three checks run by themselves: spending, broken team files, and the newest note. A rule that a script can check belongs in a script.

## A team that learns

Loops that write notes from feedback can improve agents ([Reflexion](https://arxiv.org/abs/2303.11366), [GEPA](https://arxiv.org/abs/2507.19457)). They can also make them worse. Notes that a model kept rewriting ended below having no notes in some tests ([study](https://arxiv.org/abs/2605.12978)), and one rewrite shrank a rulebook from 18,282 tokens to 122 ([study](https://arxiv.org/abs/2510.04618)). Chance alone changes picture quality ([study](https://arxiv.org/abs/2405.14828)).

So we log everything, change single lessons, test each on fresh shots with the new side hidden, cap the number and let only the director make a rule. We read these papers as summaries, apart from parts of two, and none tested film work. Three wins in a row still happen by luck one time in eight, so rules stay easy to remove.

## Exaggeration needs a return

[Junichi Sato](https://note.com/moviage/n/nfc2d6ecddc0b) discusses how strongly to exaggerate and how the character's earnestness matters. The [Robotics;Notes production interview](https://roboticsnotes.tv/special/interview2.html) offers a useful comparison for restrained acting and a larger comic beat. The [Kimi ni Todoke production material](https://cdnc.heyzine.com/files/uploaded/306baf0788009de355dacf2acbb9260f58dd8f2f.pdf#page=128) offers examples of ordinary, abstract and mixed backgrounds.

Try three distinct drawings at the same head angle. Keep ordinary detail where the audience needs factual evidence. For sudden private emotion, replace most detail with one palette and one landmark. For flat disbelief, reduce eyelid and mouth movement while an outside effect finishes. Restore the environment on the next physical action. Check the joke muted and again with captions. A subtitle can reveal the turn before the face has a chance.

## Direct generated motion by cause and consequence

[Higgsfield's scene breakdown](https://higgsfield.ai/@higgsfield.studio/blogs/anime-studio-full-anime-scene-breakdown) separates character, place and story preparation and links action to a listener's response. [ITOKIRI](https://higgsfield.ai/guides/itokiri-anime) is a useful vendor case study for piloting an uncertain shot, reusing continuity states, isolating a reveal and selecting material in the edit. A published example cannot establish a success rate.

1. Decide which moving object carries the cut. Show its origin, path and result. For a weapon, inspect a clean contact frame with effects disabled. Leave room for the receiver to register it.
2. Test the riskiest change in isolation. Use a completed end state as reference for the next dependent beat. Parallelize independent material only.
3. Make separate notes for cloth, props, damage, expression and sound. A dramatic reveal may appear early if it is present in every reference. Split at a natural reset if the input makes that unavoidable.
4. Log actual frame numbers. Protect usable sections of otherwise flawed takes. Add precisely timed flashes and score in the edit where possible.

## Creator examples to compare

| Source | Question to test on your own footage |
|---|---|
| [Noetic at 4:01](https://youtu.be/-Ux2DlhRLj4?t=241), [6:51](https://youtu.be/-Ux2DlhRLj4?t=411), [11:28](https://youtu.be/-Ux2DlhRLj4?t=688) | Has the set changed after damage? Does the camera reveal a cause? Which fragments from separate takes actually belong together? |
| [Kaye at 7:19](https://youtu.be/q8aNJMBPh_I?t=439) | Do repeated angles, equal shot lengths or hurried speech hide a change of thought? |
| [Sanji at 12:51](https://youtu.be/hM_byU-DtKk?t=771) | Can the line be understood with a small score adjustment while the phrase continues? |
| [Ashen at 17:16](https://youtu.be/URpDPEyw4lw?t=1036) | Which few seconds carry the intended performance? |

Use examples as prompts for observation. Commission original staging. Never import the reference project's characters, scripts, source files or access credentials.
