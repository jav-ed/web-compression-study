# Props and runtime validation

## Choose the boundary

Validate an actual value when it first enters through a boundary that has not already established its shape. After validation, carry the resulting type through internal code. Do not parse the same trusted object again in every child component.

Astro type checking and runtime schemas have different jobs:

- `astro check` verifies component contracts and code relationships before shipping.
- Zod content schemas validate authored collection data during the build ([Content schema patterns](../Content/schema_Patterns.md)); infer types from those schemas and carry them through internal components.
- Runtime schemas validate values whose real shape is still uncertain.

## Internal Astro props

Use `interface Props` for props passed through the internal component tree:

```astro
---
import type { Technical_Quality_Section } from "@code/Content_Schemas/schema_Technical_Quality";

interface Props {
  section: Technical_Quality_Section;
  section_Index: number;
}

const { section, section_Index } = Astro.props;
---
```

For content-backed values, export a type inferred from the authoritative Zod schema. A field addition then changes one schema; a breaking rename correctly identifies every affected consumer.

Use explicit guards for contextual invariants that remain possible after schema validation:

```ts
if (!primary_Item) {
  throw new Error("Feature_Grid requires at least one primary item");
}
```

## Runtime schemas

Use ArkType when another runtime check adds real information. Common use cases include external API data, parsed JSON, request or form input, cookies, environment-dependent configuration, plugin data, MDX-authored component props outside a content schema, or manually constructed values that bypass the normal validated path. These examples are not exhaustive; decide from the value's provenance and whether a trusted boundary has already validated it.

When ArkType is appropriate, describe the shape the consumer actually relies on. Do not validate a rich value merely as `"object"` or `"object[]"` and then access undeclared fields.

```ts
import { type as ark_Type } from "arktype";

const input_Schema = ark_Type({
  email: "string.email",
  "message?": "string",
});

const input_Result = input_Schema(untrusted_Input);
if (input_Result instanceof ark_Type.errors) {
  throw new Error(`Contact input: ${input_Result.summary}`);
}
```

Reuse an existing Standard Schema-compatible validator when it is the authoritative contract. Do not maintain parallel Zod, ArkType, and handwritten definitions for the same complete object.

## Review checklist

1. Identify where the value originates.
2. Reuse the first authoritative runtime schema when one exists.
3. Use inferred types and `interface Props` after that boundary.
4. Add another runtime validator only when it checks a genuinely uncertain path.
5. Throw descriptive errors for failed runtime validation and impossible internal states.
6. Run `astro check` after changing props or schema-derived types.
