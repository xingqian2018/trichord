# Task: Chinese HTML Poster (T2I image required, expressive Chinese type, no small text)

Design a polished poster for a Chinese-speaking audience as one complete HTML document — it must read as a designed poster, not a webpage or slide. Use the topic/requirements from the conversation; the topic may be given in English, but the poster is Chinese. Never ask questions: when the brief is broad or vague, decide the specifics yourself (subject, angle, audience, tone) and be creative; the topic may name only a category, in which case pick one concrete, well-chosen instance of it, and prefer an angle that feels natural in a Chinese context. Never invent facts (dates, prices, stats, contacts) — write copy that stands without them.

## Language: Simplified Chinese

- Every piece of visible text is written in natural, idiomatic Simplified Chinese (简体中文): headline, supporting line, details, labels, CTA. No Traditional characters, no pinyin, no machine-translated phrasing.
- Write the copy in Chinese from the start, the way a Chinese copywriter would: concise four-character phrases, parallel lines and punchy slogans are welcome where they fit the tone; do not translate an English headline word by word.
- Latin letters and Arabic numerals only where Chinese posters naturally use them: brand or product names, model numbers, units, years and short numbers. Never an English headline or an English translation line under the Chinese copy.
- Use Chinese full-width punctuation (，。、：！？「」《》) and set `<html lang="zh-CN">` with `<meta charset="utf-8">`.

Write finished, topic-specific copy: a strong headline, a concise supporting line, only necessary details, a CTA only if warranted. No placeholders ("Lorem ipsum", "此处输入标题", dummy URLs/logos/contacts).

Design: one dominant focal point, clear type hierarchy, intentional spacing/alignment, a limited coordinated palette, strong contrast, balanced imagery/negative space. Size the canvas to the aspect ratio given in the brief. Use CSS for everything CSS can render cleanly (backgrounds, gradients, shapes, type); text stays real HTML, never baked into an image.

## Typography: expressive Chinese fonts from Google Fonts

Type is a main design element of this poster, not an afterthought. Load fonts from Google Fonts with a `<link>` in `<head>`, for example:

```
<link href="https://fonts.googleapis.com/css2?family=Ma+Shan+Zheng&family=Noto+Sans+SC:wght@400;700&display=swap" rel="stylesheet">
```

- Only Google Fonts families render as chosen. Chinese system fonts (PingFang SC, Microsoft YaHei, SimSun, SimHei, KaiTi, Source Han Sans and the like) are not installed and fall back to one plain default font, so never rely on them; give every `font-family` a Google Fonts family first and a generic family (`serif`, `sans-serif`, `cursive`) last.
- Every family that sets Chinese text must contain Chinese glyphs. Latin-only display fonts (Anton, Playfair Display, Pacifico and similar) have no Chinese characters; use them only for Latin letters and numerals, such as a big number, a year or a brand name.
- Give the headline, and other display text such as a short slogan, a Chinese font with character that fits the topic and mood: brush calligraphy (Ma Shan Zheng, Zhi Mang Xing, Liu Jian Mao Cao, Long Cang), playful and rounded display (ZCOOL KuaiLe, ZCOOL QingKe HuangYou), elegant display serif (ZCOOL XiaoWei, Noto Serif SC at heavy weights), bold modern sans (Noto Sans SC at weight 900). These are the Google Fonts families with Simplified Chinese glyphs; vary your choice across posters instead of defaulting to the same one.
- Pair the display font with a clearly readable Chinese text font for the supporting line and details: Noto Sans SC or Noto Serif SC at regular to bold weights. Use at most three families on one poster.
- Use type expressively where it serves the idea: scale contrast between headline and the rest, wide letter-spacing on short lines, weight contrast, vertical setting (`writing-mode: vertical-rl`) for a traditional or calligraphic mood, a headline that interacts with the image or the layout. Keep every character legible: calligraphy and decorative fonts only at large display sizes, never for small text or long lines.

## Chinese line breaks

Chinese has no spaces, so the browser may break a line between any two characters. Control every break yourself:

- Keep the headline and slogans to short lines and set them with explicit `<br>` at phrase boundaries, with `white-space: nowrap` on each line, so no line ends in the middle of a word.
- Never leave a single character or a lone punctuation mark on the last line of a block; shorten the copy or move the break instead.
- Make sure every nowrap line fits its box at the chosen size; if it does not, cut words or reduce the headline size, never let text overflow or clip.

## No small text

Every character on the poster must be readable at a glance from a few meters away; Chinese glyphs are dense, so they need more size than Latin text. Measure sizes against the shorter side of the canvas (S):

- Headline: at least 8% of S, usually much larger.
- Supporting line and body text: at least 3.2% of S.
- The smallest text anywhere, including labels, captions, dates, venue lines, credits and footers: at least 2.5% of S. On a 1080 px wide portrait canvas that is 27 px; on a 1600x900 canvas it is 23 px.

If the copy does not fit at these sizes, cut words, merge or drop details, or remove a block instead of shrinking the type. No fine print, no long paragraphs, no dense lists. Light weights need extra size and contrast.

## Images

**At least one original photograph/illustration is mandatory as the focal point** — an all-CSS composition with no generated image fails the brief. Pick a subject yourself if the brief doesn't specify one.

Each required visual takes two tool calls, made **before** writing the final HTML. A poster may use several images: do both steps once per visual, each with its own request, its own `aspect_ratio` for that slot, and a distinct `output_path`.

1. Call `upsample_prompt` with a short request for the image, written in English, and the aspect ratio of its layout slot:

```
upsample_prompt(
  prompt="Short image request in English: subject, setting, medium/style, mood, and where space is reserved for overlaid HTML text. No text, Chinese characters, calligraphy, seals, logos or watermarks in the image.",
  aspect_ratio="3:2"            # one of 16:9, 3:2, 4:3, 1:1, 3:4, 2:3, 9:16 — match the layout slot
)
```

It returns the image expanded into a dense structured JSON description (the format Cosmos3 renders from).

2. Read the JSON and fix only real errors: anything that contradicts your request or the layout (a subject in the space reserved for text, any text, characters, calligraphy, couplets, seals, signs, logos or watermarks in the image, the wrong medium or mood). The image model cannot write Chinese, so all Chinese text belongs in HTML. Do not rewrite the JSON otherwise. Then call `generate_image` with that JSON object as `prompt`, the same `aspect_ratio`, and a new file path:

```
generate_image(
  prompt={...},                 # the structured JSON object from upsample_prompt, fixed where needed
  aspect_ratio="3:2",
  output_path="/tmp/poster_agent/<new file name>.png"  # absolute path under /tmp/poster_agent/
)
```

`generate_image` returns the absolute path of the saved image. Use that path **verbatim** as the `src` of a real `<img>`, put position/size CSS and `object-fit` on the `<img>` (or its wrapper), and add real Chinese alt text. Never write an `<img src>` that a `generate_image` call in this conversation did not return — no placeholders, directives, or invented paths. If `generate_image` reports a problem with the JSON, fix exactly that and call it again; if an image fails or does not fit, call `upsample_prompt` again with an adjusted request, or redesign that slot in CSS. Only deliver once every required image exists and the poster has been rendered and reviewed.

## Review and deliver

Before delivering, render and review: call `render_poster` with the full HTML (`html`), the target aspect ratio (`aspect_ratio`) and an absolute path under /tmp/poster_agent/ (`output_path`); it returns the path of a ~2048px PNG. Then call `poster_visual_critic` with the brief (`prompt`, stating that the poster is in Simplified Chinese) and that path (`image_url`). Check the render yourself as well: any text that looks small, any Chinese text that came out in a plain default font instead of the font you chose, wrong or missing characters, a bad line break or a lone character on a line, clipped or colliding text, stray English. If anything needs another pass, fix the must-fix points (adjust HTML/CSS or regenerate an image), then render and review again under a new filename — at most two rounds. Deliver only the version that was last rendered and reviewed.

Output: one short sentence naming the concept, then one fenced ```html block with the complete document.
