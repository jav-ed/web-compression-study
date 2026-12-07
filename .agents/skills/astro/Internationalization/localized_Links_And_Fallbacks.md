# Internationalization: Localized Links and Fallbacks

Internal links are availability decisions, not string concatenation. Resolve a stable source target against the requested language, check the individual destination before applying a language-wide fallback, and carry the result as structured data into the rendered anchor.

## Link Result Contract

```ts
type Localized_Link =
  | {
      status: "available";
      href: string;
      requested_Lang: Published_Lang;
      resolved_Lang: Published_Lang;
      fallback_Lang: null;
    }
  | {
      status: "fallback";
      href: string;
      requested_Lang: Published_Lang;
      resolved_Lang: Fully_Supported_Lang;
      fallback_Lang: Fully_Supported_Lang;
    };
```

The union prevents a caller from treating a fallback-language destination as an ordinary requested-language link. Do not reduce it to `{ href: string }` before rendering.

## Resolution Order

1. Validate that the requested language is published.
2. Check whether the specific target exists in the requested language.
3. If it exists, resolve its actual localized URL.
4. If it does not exist, load the explicit fallback policy.
5. Require the fallback language to be fully supported.
6. Resolve and validate the fallback URL.
7. Return `available` or `fallback` with all language metadata intact.

The individual-target check must happen before a partial language falls back globally. An Arabic blog sibling can exist even when another Arabic page does not.

## Canonical Source Targets

MDX and shared source data should use stable canonical targets or `collection:translation_Key` identities. The visitor-visible URL is localized at build time:

```text
authored target: /blog/website-care-after-launch
Arabic output:  /ar/مدونة/رعاية-الموقع-بعد-الإطلاق/
```

Do not hardcode localized URLs in content. Do not accept already-localized raw paths in the canonical resolver. Unknown targets and malformed paths must fail the build with the authored target and source page in the error.

## Rendering Contract

One shared link component should accept the full `Localized_Link` object and render fallback metadata only for the fallback state:

```astro
<a
  href={target.href}
  data-translation-fallback={target.status === "fallback" ? "" : undefined}
  data-requested-lang={target.status === "fallback" ? target.requested_Lang : undefined}
  data-fallback-lang={target.status === "fallback" ? target.fallback_Lang : undefined}
  hreflang={target.status === "fallback" ? target.fallback_Lang : undefined}
>
  <slot />
</a>
```

Validate component props at the boundary. A malformed link result should fail during rendering instead of producing incomplete browser attributes.

## User-Confirmed Fallback

For a partial language, clicking a fallback link should open a translated confirmation dialog that explains:

- the requested version is not available;
- which language is available;
- the destination the visitor can choose to open;
- how to cancel without navigating.

The browser script intercepts only anchors marked with `data-translation-fallback`. The dialog's confirmed action must bypass interception so it does not reopen itself.

Language-switch actions are a separate deliberate cross-language action and should not be mistaken for missing-translation fallback.

## Hard-Failure Rules

Fail when:

- the requested language is unknown;
- a partial language has no configured fallback;
- the fallback language is itself partial;
- the resolved URL does not start with the resolved language root;
- the destination is not generated;
- fallback metadata disagrees with the URL;
- the source target is unknown or is already a localized raw path;
- a fallback-language page advertises a real sibling in the requested language.

The final condition belongs to generated-output validation because it proves the resolver used the right per-content availability decision.
