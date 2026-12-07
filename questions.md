# Questions

Precompression writes an encoded copy of a static file before deployment. This study asks which copies to keep and what a site pays to make and serve them. The findings answer these questions in order, following the deploy decision at the top. [Findings](findings.md)

1. **Which files are worth precompressing?** How many response bytes does each codec save by file type and original size? How many sidecars and bytes does a minimum size skip on the real release? Which outputs grow, and what does Caddy send when a sidecar is missing?
2. **Which format and level should I choose?** How do byte counts change across each codec's levels? Which timed settings buy smaller files for the CPU they cost? Compare lossless outputs with the original and distinguish file-level sizes from timing batches.
3. **What does precompression add to a deploy?** How much wall time, CPU time and peak resident memory does the whole release need? What changes with one, two or four workers, and with an empty, unchanged or partly reusable cache? Use a large single file to show the cost at the end of the size range.
4. **What reaches the reader?** Which browsers support each HTTP encoding? What does Caddy send with identity, dynamic compression or sidecars, and how do client preferences and a missing sidecar change that? How much CPU do the tested libraries on g12 need to decode the same original bytes?
