# Alt text

What the `alt` attribute says, and how to write the description of an image that stands for a page. The attribute is never left out; only its content changes with the kind of image.

## Which kind of image

- **Purely decorative** (a texture, a divider, an image that repeats text next to it): `alt=""`. An empty value is correct and screen readers skip the image.
- **Informative** (a screenshot, a chart, a photo that carries meaning): one sentence that says what it shows, in the words a reader without the image needs. Do not start with "image of".
- **A missing `alt` attribute** is an accessibility bug. An empty one is a decision.

## A representative editorial image

A blog cover or any image that was made to represent a page: derive the description from the page's central meaning. The image is the boundary of what may be said: the wording may explain the concept the picture communicates, but it must not advertise a service, outcome or keyword that the image and the page do not support.

Write for **qualified reader intent**, not search volume. Natural buyer language is fine when it names the reader's problem, decision or business consequence accurately. Keyword lists and promotional claims are not alt text.

1. Name the article's central subject or the buyer's problem.
2. Name the consequence or decision the illustration communicates.
3. Keep only the visually meaningful details; leave out scenery that does not help a non-visual reader understand why the image is there.
4. Write one sentence, either `Illustration representing [subject and consequence].` or `Illustration of [meaningful visual], representing [subject and consequence].`
5. Read it without the image. It must still explain why the image belongs on this page and must not read like hidden sales copy.

Example:

- Weak inventory: `A monitor in a warm landscape showing the words Care After Launch.`
- Wrong, traffic-first copy: `Professional premium website maintenance services for businesses.`
- Preferred: `Illustration representing ongoing website care after launch to protect accuracy, reliability, and customer trust.`

## Alt text and structured data

For a representative image that also appears in JSON-LD (an `ImageObject`), use the same authored sentence for the visible image's `alt` and for the `caption`, and fail the build when the two differ. On a multilingual site each translated page needs a description written in its own language; never reuse the English sentence only because the file is shared.

## Related

The social card of a page has its own alt text, `og:image:alt`, written by the card step (`web-comp-tools`).
