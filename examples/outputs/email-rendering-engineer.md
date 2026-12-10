> Unedited output. Agent: `email-rendering-engineer`. Model: Sonnet. Prompt: "Audit sample-email.html against your checklist. Do not fetch anything. Under 450 words."

**Audit of sample-email.html**

I read the file only. I fetched nothing and ran no client previews. Support claims below come from my Gmail and Litmus source notes, not from this session's fetches. Anything outside those notes is marked unverified.

**Fails**

1. **No doctype and no `lang`.** The file opens with a comment, then a bare `<html>`. It has no `<!DOCTYPE>`, so clients may render in quirks mode. Gmail's `u + .body` trick also depends on the doctype.
2. **Missing meta tags.** There is no charset, viewport, `color-scheme`, `supported-color-schemes` or `format-detection`. There is also no `<title>`.
3. **No Outlook for Windows support.**
   - There are no MSO conditional styles and no ghost table.
   - Outlook ignores `max-width` (per my notes), so `.wrap { max-width:680px }` won't constrain the layout there.
   - The 680px width is also off the 600px baseline.
4. **Layout is not table-based.**
   - The layout uses `div`s with no `role="presentation"` tables.
   - `display:flex` for the two columns is unverified on caniemail, so check it. I'd expect it to break in Outlook for Windows.
5. **Gmail parse error.** `.card:is(.featured)` is a parse failure per Google's docs, so Gmail discards the whole `<style>` block. That block holds every rule in the file.
6. **Nothing is inline.** All styling sits in the `<style>` block. If Gmail discards it, or it's stripped (GANGA), you get unstyled text, no button styling and no column layout.
7. **No dark mode.**
   - There is no `prefers-color-scheme` block and no `[data-ogsc]` or `[data-ogsb]` rules.
   - `#ffffff` on `#000000` is the pure white and pure black pairing Litmus says some clients invert. Use values like `#FDFDFD` and `#010101`.
   - Outlook for Windows fully inverts, and my notes list no coding workaround.
8. **Images.**
   - Both `<img>` tags lack `alt`.
   - The only call to action is an image-only button (`subscribe.png`). With images blocked, it's an empty link.
   - Neither image has `width`, `height` or `display:block`.
9. **Button has no Outlook fallback.** The `.btn` padding sits on an `<a>` with no VML or padded-table fallback. In Outlook for Windows, padding on inline links is unreliable (unverified). `4px 8px` is also a tiny tap target.
10. **Heading order skips a level.** `h1` goes straight to `h3`, with no `h2`.
11. **Link text is vague.** There are three links reading "Read more". The last two sit side by side in "Quick hits" with no context. Name the destinations, for example "Read the Brightwell Foods story".
12. **Small type.** 12px body text is small for mobile. That's a design call, so hand it to mobile-email-ux-specialist.
13. **Web font with a weak fallback.** `'Inter'` has no web font loaded, and the fallback is only `sans-serif`. Add Arial or Helvetica.

**Passes or can't be judged**

- **Gmail CSS size:** the CSS is far under 8,192 characters, and the HTML is far under 102KB.
- **Subject encoding (RFC 2047):** there is no subject line in this file, so I can't check it.
- **Links:** I didn't check them. All use example.com placeholders.
- **Deliverability:** out of scope.

**Fix order**

1. Remove `:is()`.
2. Add the doctype, `lang` and meta tags.
3. Rebuild the layout as `role="presentation"` tables with a 600px ghost table.
4. Inline the essential styles.
5. Add alt text and a bulletproof button.
6. Add dark mode rules.

I can write the corrected file if you want.
