> Unedited output. Agent: `mobile-email-ux-specialist`. Model: Sonnet. Prompt: "Audit sample-email.html for phone reading. Do not fetch anything. Under 400 words."

**Source-only audit of sample-email.html.** I didn't render it at 390px or 360px, and I didn't test dark mode. Nothing was fetched.

**First five seconds**
1. **Value in 15 words or fewer:** Fail. The first screen has an image with no alt text, a title, and a generic welcome line. The news (Brightwell, $1.4B) sits below that.
2. **Tap one priority link:** Fail. The "Read more" links are inline at 12px, with no padding.
3. **Jump by section header:** Partial. The headers exist, but see items 2 and 8.

**Audit**
1. **Intro:** Fail. Line 16 is filler ("Welcome to today's edition…"). Cut it, or replace it with a one-line value statement, such as the acquisition headline. Nielsen's 2006 desktop eye-tracking found 67% of users had zero fixations in newsletter introductions, so readers skip intros like this one.
2. **Headers:** Partial. "Brightwell Foods acquisition" opens with the noun that matters. "Quick hits" is generic. Alignment isn't set.
3. **Body text:** Fail. The size is 12px, not 16px, and no line-height is set (aim for about 1.5). Style Campaign's 2018 tests show iOS Mail doesn't reliably scale small text up.
4. **Touch targets:** Fail. `.btn` has 4px/8px padding, so it is far below Apple's 44x44 pt default (about 44 CSS px on iPhone, which is my note and not Apple's). The two "Read more" links on line 24 are inline and adjacent, with no spacing between them.
5. **Primary CTA position:** Fail. Subscribe is last, which is good for the thumb, but it is left-aligned and too small to tap reliably. It is also an image-only button.
6. **Single column:** Fail. `.cols{display:flex}` makes two columns, and there's no media query to stack them at phone width. Flex also has uneven support in email clients.
7. **Link text:** Fail. There are three "Read more" links going to three different destinations. Name each destination, for example "Read the Brightwell acquisition story".
8. **Heading order:** Fail. The order jumps from h1 to h3 and skips h2.
9. **`lang`:** Fail. `<html>` has no `lang` attribute.
10. **Images:** Fail. Neither image has alt text, and the subscribe CTA is image-only. Use a text button with real text.
11. **Layout tables:** Not applicable. The layout uses divs, not tables. Other email clients may handle that unevenly, so email-rendering-engineer should review it.
12. **Contrast:** Black on white and white on #0a66c2 both look like they pass 4.5:1. I didn't measure the ratios, and dark mode isn't defined. The file has no `color-scheme` or `prefers-color-scheme` rules, so a client may invert the colors in ways you didn't choose.

**Other issues**
- There's no doctype, `<meta charset>`, or viewport meta tag.
- `.card:is(.featured)` is unused. `:is()` has uneven support in email clients.
- The font stack is Inter with a generic fallback. Inter will usually fall back in email clients.

**Handoffs**
- Send the HTML and CSS fixes to email-rendering-engineer. That covers stacking, the text button, the `lang` attribute, and heading levels.
- The content is thin: one story and a "Quick hits" block with no text. Layout can't fix that. Send it to newsletter-sourcing-advisor or editorial-voice-specialist.
