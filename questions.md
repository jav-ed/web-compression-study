# Questions

*Draft. The questions the study answers, from the side of someone who deploys a static site and precompresses it. They will inshallah be settled together with the measurement matrix; the findings report then follows their order.*

1. **Which files are worth compressing at all?** By file type (HTML, CSS, JavaScript, SVG, JSON, XML, text, WebAssembly) and by size: from which size on does a compressed file save enough to be worth keeping?
2. **Which format, at which level?** Brotli, gzip and Zstandard across their levels: bytes saved against compression time, for small and large files of each type.
3. **What does it cost the build?** Time, CPU and peak memory per setting, on a small server, for a whole real site and for single large files; what threads change.
4. **What does the reader get?** Which encodings browsers accept, and what the server sends when a browser accepts several.
