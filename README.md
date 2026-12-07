# Web Compression Study

Measured answers to one question a website builder has before deploying a static site: which files to precompress, with which format and at which level. The study compares Brotli, gzip and Zstandard across their levels, on the kinds of text files a site ships (HTML, CSS, JavaScript, SVG, JSON, XML and others), small and large, and records the bytes saved, the time and the CPU and memory each setting costs.

The files are compressed with the [Compressor](Project_Manag/Docs/Descr/linker_Descr.md), a Rust tool that writes `.br`, `.gz` and `.zst` files next to a build's files, the way javedab.com is deployed.

Every figure names the machine it was measured on, and a script in this repository reproduces it. The findings feed posts on [javedab.com](https://javedab.com).

## Licence

The [Islamic Software License - Copyleft (ISL-C)](LICENSE), version 1.2.
