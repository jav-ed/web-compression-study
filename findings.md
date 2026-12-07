# Precompressing a static site

For this release of javedab.com, **Brotli 10, gzip 7 and Zstandard 15 on two workers** reduced median precompression time from **22.34 to 7.68 seconds**. Compared with the default profile, the encoded bodies grew by **1.48%, 3.53% and 1.43%** respectively. The comparison uses five accepted runs per profile on g12, with the Compressor cache disabled. [Release cost](Charts/release.csv), [raw timings](Data/runs.csv), [machine and method](machine.md)

## 1. Which files are worth precompressing?

On p120, a **512-byte minimum original size** skips **44 of 341 eligible files** and avoids **132 sidecars** when writing all three encodings. For one request to every eligible file, serving identity for the skipped files adds at most 4,307 net body bytes for each tested encoding. The three sidecar sets together save 24,797 bytes of file content on disk. The comparison uses the candidate profile and holds everything above the cutoff fixed. The same 0.1% positive payload-loss allowance rejects a 1 KiB cutoff for each codec on this release. [Threshold chart](Charts/threshold.png), [threshold data](Charts/threshold.csv), [per-file release bytes](Data/release_files.csv), [cutoff policy](Code/Bench/Trials/policy.py)

| Encoding | Sidecars skipped | Sidecar bytes removed | Net body bytes added |
| --- | ---: | ---: | ---: |
| Brotli 10 | 44 | 7,617 | 4,307 |
| gzip 7 | 44 | 8,785 | 3,139 |
| Zstd 15 | 44 | 8,395 | 3,529 |

If the pipeline checks the actual saving per sidecar, a **32-byte saving floor** skips **13, 17 and 14** outputs respectively. The net payload changes are **+77, −103 and −9 bytes**. At a **128-byte saving floor**, those counts become **27, 35 and 34**, with net increases of **1,328, 1,621 and 1,844 bytes**. These models count one identity response for each skipped sidecar. Actual file-system allocation and request mix can change the storage and delivery benefit. [Saving-floor data](Charts/saving_floor.csv), [calculation](Code/Bench/Trials/policy.py)

The 64-file panel shows the spread by file type. At the candidate settings, **2 of 12** non-empty fixtures smaller than 256 bytes grew under Brotli, **7 of 12** under gzip and **4 of 12** under Zstd. The table gives the median percentage saved on non-empty files. The empty TXT control is in the byte CSV and excluded from percentage denominators. [Sized fixtures](Inputs/manifest.csv), [per-file bytes](Data/bytes.csv), [size bands](Charts/size_bands.csv), [chart code](Code/Bench/charts.py)

| Type | Files | Brotli 10 | gzip 7 | Zstd 15 |
| --- | ---: | ---: | ---: | ---: |
| HTML | 15 | 83.2% | 79.0% | 81.6% |
| CSS | 11 | 81.5% | 79.7% | 79.9% |
| JavaScript | 10 | 57.0% | 50.8% | 50.6% |
| SVG | 11 | 79.1% | 74.6% | 75.0% |
| JSON | 6 | 77.6% | 74.7% | 75.7% |
| XML | 4 | 66.5% | 58.4% | 61.7% |
| TXT | 5 | 76.1% | 69.4% | 72.0% |
| Wasm | 2 | 25.9% | 1.4% | 15.7% |

The prefix ladder illustrates why a size rule needs real files behind it. At Brotli 10, a 512 B prefix of ECharts came out at 232 B and a 512 B prefix of the JSON export at 159 B. At 256 KiB the outputs were 78,371 B and 23,438 B. These are byte cuts from two parent files. The cuts can break document syntax, and the common bytes across rungs make them unsuitable as independent observations. [Prefix measurements](Charts/ladder.csv), [prefix generator](Code/Bench/inputs.py)

## 2. Which format and level should I choose?

Brotli produced the fewest encoded body bytes of the three formats on p120 at both profiles. At the candidate settings it would deliver **5,289,659 bytes** if used once for each eligible file, against **5,818,095** for Zstd and **6,451,041** for gzip. The input total is 29,140,889 bytes. Actual requests receive the encoding selected by the server, so these are separate comparisons using one request per eligible file. [Per-release bytes](Data/release_files.csv), [release timing code](Code/Bench/Trials/measure.py)

| Encoding | Default level and bytes | Candidate level and bytes | Growth |
| --- | ---: | ---: | ---: |
| Brotli | 11 · 5,212,741 | 10 · 5,289,659 | 1.48% |
| gzip | 12 · 6,231,245 | 7 · 6,451,041 | 3.53% |
| Zstandard | 19 · 5,736,281 | 15 · 5,818,095 | 1.43% |

The byte sweep covered **46 levels × 83 inputs**, counting the prefix panel. For the timing, eight fixed groups covered 36 full HTML, CSS, JS and SVG files. The candidate uses the lowest measured summed batch CPU among levels that stay within 5% of the default's encoded bytes on the 34-file site panel, per codec. Gzip 7 was added to the timing after the byte sweep. The selection was written before timing the full release. Each row below sums the medians of five accepted runs per batch. These timings include one-file-at-a-time encoder work, process startup, file discovery, hashing and writes. The all-codecs-off controls took 1.27–1.65 ms per batch in median wall time. [Candidate selection](Data/candidate.csv), [timing groups](Data/cohorts.csv), [per-group cost](Charts/cohort_cost.csv), [level curves](Charts/level_bytes.png), [bytes and CPU frontier](Charts/frontier.png), [runner](Code/Bench/Trials/measure.py)

| Codec | Level | 34 site files, encoded bytes | 8 groups, summed median CPU |
| --- | ---: | ---: | ---: |
| Brotli | 9 | 397,840 | 0.330 s |
| Brotli | 10 | 359,019 | 1.771 s |
| Brotli | 11 | 352,684 | 4.247 s |
| gzip | 7 | 454,588 | 0.059 s |
| gzip | 9 | 451,128 | 0.091 s |
| gzip | 12 | 434,634 | 0.588 s |
| Zstd | 15 | 408,910 | 0.370 s |
| Zstd | 19 | 391,223 | 1.073 s |
| Zstd | 22 | 390,971 | 1.162 s |

Codec level numbers belong to each encoder. Gzip here uses libdeflate and its level 12. The two columns above use different fixed input groups. The frontier chart uses the same groups for both axes so each point can be compared on its own bytes and CPU. [Chart data](Charts/frontier.csv), [codec settings](machine.md#host-and-tools)

## 3. What does precompression add to a deploy?

Four workers got the default profile down to **11.99 seconds** from **44.46 seconds** on one worker. Median CPU time rose from **44.27 to 45.35 seconds** and the Compressor's median peak RSS rose from **49.4 to 87.3 MiB**. The candidate at two workers was faster than the default at four and used **15.12 CPU seconds**, with a peak process RSS of **71.2 MiB**. These measurements cover the Compressor on the same p120 tree of 532 files, including 341 eligible originals. The separate worker-wide memory measure includes the worker and its charged file cache. Each row is a median of five accepted runs. [Release cost chart](Charts/release.png), [medians and range](Charts/release.csv), [raw trial data](Data/runs.csv), [release runner](Code/Bench/Trials/measure.py)

| Profile | Workers | Wall seconds | CPU seconds | Peak process RSS (MiB) | Sampled worker peak (MiB, rounded) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Default | 1 | 44.46 | 44.27 | 49.4 | 541 |
| Default | 2 | 22.34 | 44.01 | 59.3 | 550 |
| Default | 4 | 11.99 | 45.35 | 87.3 | 581 |
| Candidate | 2 | 7.68 | 15.12 | 71.2 | 561 |
| Candidate, filtered at 512 B | 2 | 7.95 | 15.56 | 71.4 | 644 |

The 512 B filter reduced the working set to 297 eligible files. The filtered trial ranged from 7.24 to 8.11 seconds, and the full candidate ran from 7.28 to 8.22 seconds. The measured benefit of the cutoff was fewer sidecars. The filtered timing reflects a smaller staging tree, because the pinned Compressor accepts a directory and has no size predicate. [Filtered timings](Charts/release.csv), [cutoff code](Code/Bench/Trials/policy.py)

For the single-file tail, Brotli 11 took **1.995 seconds wall and 1.981 CPU seconds** to make a 293,441-byte sidecar for the 1,117,939-byte ECharts distribution. Zstd 22 made a 306,553-byte sidecar in **0.409 seconds wall and 0.407 CPU seconds**. Each figure is the median of five one-worker CLI runs. The Compressor splits work across files, so extra workers help the release when multiple files can be encoded at once. [One-file timing runs](Data/runs.csv), [sidecar bytes](Data/bytes.csv), [Compressor settings](Project_Manag/Docs/Descr/compressor.md)

### Cache reuse depends on which files changed

On an identical p120 rebuild the cache restored every sidecar in **0.066 seconds** median. Following the p118→p120 update, it restored **150 of 341 files per codec** and took **19.70 seconds**, down from **23.13 seconds** with an empty enabled cache. Those hits represented **4,458,991 original bytes**, about 15% of the eligible total. Each state uses three accepted p120 trials at the defaults and two workers, with its cache prepared before the timed interval. The change case represents one site update. [Cache chart](Charts/cache.png), [cache counts and costs](Charts/cache.csv), [timing code](Code/Bench/Trials/measure.py), [pinned releases](Inputs/releases.csv)

| Starting cache for p120 | Hits per codec | Misses per codec | Wall seconds | CPU seconds |
| --- | ---: | ---: | ---: | ---: |
| Empty | 0 | 341 | 23.13 | 45.74 |
| Primed by p120 | 341 | 0 | 0.066 | 0.068 |
| Primed by p118 | 150 | 191 | 19.70 | 38.02 |

The reused files were the cheap ones. Comparing the two release trees by SHA-256, all 112 JavaScript files, all 33 SVG files, both text files and 3 of 13 CSS files were unchanged (4,458,991 bytes). 176 of the 179 HTML pages changed and 3 were new, the 2 XML files changed, and 10 CSS files were new under new hashed names. The update added a subtopic to the site menu, which appears on every page. The deploy of p120 itself logged the same reuse, 150 restored and 191 compressed files per codec, in 19.9 seconds of codec phases. [Release comparison](Data/release_diff.csv)

## 4. What reaches the reader?

On Caddy 2.11.7 with `precompressed br zstd gzip`, equal client weights picked **Brotli** in both tested header orders. The weighted requests picked the preferred available sidecar. For the 17,195-byte English 404 file, selecting Brotli transferred **3,782 body bytes**. The test uses the default Compressor levels. These were staged loopback requests with the site's precompression order and dynamic `encode zstd gzip` settings. [90 raw responses](Data/http.csv), [Caddy check](Code/Bench/reader.py), [Caddy file server](https://caddyserver.com/docs/caddyfile/directives/file_server)

| English 404 request | Identity-only server | Dynamic encoding | Sidecars with dynamic fallback |
| --- | ---: | ---: | ---: |
| Equal `br`, `zstd`, `gzip` | 17,195 B | Zstd · 4,718 B | Brotli · 3,782 B |
| Prefer Zstd | 17,195 B | Zstd · 4,718 B | Zstd · 4,342 B |
| Only gzip | 17,195 B | gzip · 4,542 B | gzip · 4,360 B |

With the `.gz` sidecar removed and gzip as the only requested coding, Caddy sent that larger file at **4,542 B** with dynamic encoding and **17,195 B** with the sidecar handler alone. When the request also accepted Brotli, the same handler found the Brotli sidecar. For the 428 B `robots.txt`, the gzip sidecar cost **222 B** and dynamic gzip left the body at **428 B**. Caddy's documented dynamic minimum is 512 B. The raw rows include the request header, `Content-Encoding`, `Vary`, body byte count and hash. All 90 responses decoded to the original. Sources read 2026-12-07. [HTTP results](Data/http.csv), [Caddy dynamic encoding](https://caddyserver.com/docs/caddyfile/directives/encode)

Gzip is the longest-established option in the browser families listed in the pinned MDN data. The snapshot records Brotli for Chrome 50, Firefox 44 and Safari 11, and Zstd for Chrome 123, Firefox 126 and Safari 26.3, with browser and platform qualifications in the source. These are HTTP content-encoding entries read on 2026-12-07. The reader cases above show what this server selects from an explicit client header. [Pinned MDN source](https://github.com/mdn/browser-compat-data/blob/d08cd268ded96f5603a324f0fe451e564ab2af9d/http/headers/Content-Encoding.json), [extracted browser versions and notes](Data/browser_support.csv), [extraction code](Code/Bench/reader.py)

### Relative decoder cost on g12

Zstd required the least median CPU time on all three files in these Python-library runs. The table shows CPU milliseconds per decode at the default encode levels. The comparison used three originals, two levels per codec and five accepted in-process batches per cell. Buffers were already in memory. Gzip used zlib, also used in Chromium and Firefox's HTTP gzip paths. The encoder for the gzip sidecars was libdeflate. These CPU times apply to the named g12 libraries and Python APIs. Browser latency needs measurements on the client. Browser sources read 2026-12-07. [Decode data and versions](Data/decode.csv), [decoder code](Code/Bench/decoder.py), [Chromium gzip code](https://github.com/chromium/chromium/blob/main/net/filter/gzip_source_stream.cc), [Firefox HTTP gzip code](https://searchfox.org/firefox-main/source/netwerk/streamconv/converters/nsHTTPCompressConv.cpp)

| Original | Bytes | Brotli 11 | gzip 12 | Zstd 19 |
| --- | ---: | ---: | ---: | ---: |
| English 404 page | 17,195 | 0.0315 ms | 0.0211 ms | 0.0119 ms |
| Posts CSS | 174,864 | 0.1668 ms | 0.2938 ms | 0.0664 ms |
| ECharts distribution JS | 1,117,939 | 3.140 ms | 4.226 ms | 0.911 ms |
