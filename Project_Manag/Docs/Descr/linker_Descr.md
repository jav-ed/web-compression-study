# linker_Descr

What the study is for and the tool it measures with. The study answers the questions a website builder has before deploying a static site: which files to precompress, with which format and at which level, and what that costs in time, CPU and memory. A detail that changes no decision stays out.

## Docs

- The questions, grouped from the side of a site builder; a draft until the matrix is settled. [Compression questions](../../../questions.md)
- [Compressor](compressor.md): the owner's Rust tool that writes `.br`, `.gz` and `.zst` files next to a build's text files: what it does by default (Brotli 11, gzip 12, Zstandard 19, the file types it picks), the flags the study varies, which build the study uses and where its source is.
