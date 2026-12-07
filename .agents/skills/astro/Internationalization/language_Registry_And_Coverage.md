# Internationalization: Language Registry and Coverage

The language registry describes more than how many languages a site publishes. It must distinguish complete site support from intentionally partial publication so route factories, navigation, SEO, and fallback behavior consume the correct set.

## Three Sets

```ts
export const langs_Config = {
  main_Lang: "en",
  supported_Langs: [
    { url: "de", bcp: "de-DE" },
    { url: "en", bcp: "en-US" },
  ],
  partially_Supported_Langs: [
    { url: "ar", bcp: "ar" },
  ],
} as const;

export const supported_Url_Langs = langs_Config.supported_Langs.map((entry) => entry.url);
export const published_Url_Langs = [
  ...langs_Config.supported_Langs,
  ...langs_Config.partially_Supported_Langs,
].map((entry) => entry.url);
export const is_Single_Lang = published_Url_Langs.length === 1;
```

- **Fully supported**: site chrome, structural routes, and required content contracts are complete. Normal internal destinations are expected to exist in the requested language.
- **Partially supported**: only the language root and explicitly present content siblings are published. A missing destination follows an explicit fallback policy and requires user confirmation.
- **Published**: the union used for public language recognition, BCP maps, language selection, document direction, and any feature that must understand every emitted language.

Do not infer these sets by scanning folders. The registry is the source of truth; the content tree and emitted routes are validated against it.

## Consumer Matrix

| Consumer | Set to use | Reason |
|---|---|---|
| Full structural route factory | Fully supported | Partial languages must not accidentally receive untranslated inner pages |
| Landing or explicitly partial route factory | Published | These surfaces deliberately accept partial languages |
| Language recognition and document direction | Published | Every emitted document needs valid language metadata |
| Translation fallback destination | Fully supported | A fallback must land in a language with complete structural support |
| Per-content sibling lookup | Published | A partial language can still own a real translation of an individual entry |
| Hreflang and language switcher for a page | Actual sibling map | Never advertise a language merely because it exists in the registry |
| `is_Single_Lang` | Published | The public site shape depends on how many language roots are emitted |

## Required Invariants

Hard-fail when any of these conditions occurs:

- A published language has no BCP-47 code or text direction.
- A partial language has no explicit fallback policy when a missing link can be rendered.
- A fallback resolves to another partial language.
- A route factory emits an unregistered inner route for a partial language.
- A page advertises a language in `all_avail_langs` without a corresponding URL in `full_Url_By_Lang`.
- A content-backed page lacks the sibling metadata needed by language links and hreflang.
- A fallback target does not belong to its declared language.

Do not silently treat a partial language as fully supported. Do not silently remove it from published metadata. Contradictory configuration is a build error.

## Adding a Language

Adding a language is a cross-surface change, not a mechanical folder addition. Review:

1. Registry membership and BCP metadata.
2. Text direction and language endonyms.
3. Full versus partial route publication.
4. Content sibling coverage and translated slugs.
5. UI translation tables and fallback-dialog copy.
6. Internal-link availability and fallback policy.
7. Canonical, hreflang, OG locale, and sitemap output.
8. Typography and script rendering.
9. Logical layout, directional icons, motion, and mixed-direction islands.
10. Generated-output and browser validation.

See [Internationalization validation](validation.md) for the verification layers.

