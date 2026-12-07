# Brand: Voice

*This is the main voice file: how this project speaks in everything a person reads (the README, the questions, the findings report, the docs). It holds the rules every text follows. A topic that only some texts need has its own file in this folder and is linked at the end, so open it only when the task calls for it.*

The readers are developers and site builders who must decide something (which files to precompress, which format and level) and want numbers they can trust. They judge a study by whether they can check it. The texts are written in English, by a Muslim engineer who shares what he measured.

## Rules for every text

- **Answer the reader's question first,** then show the numbers behind the answer. A finding opens with what it means for a site, not with how it was measured.
- **Every claim carries its evidence:** the figure, the script that produced it, and for an outside fact its source and the date it was read. What was not measured is not claimed.
- **Say where a result stops.** The machine, the files and the settings it holds for, and what it does not show (for example, compression time on g12 is not decompression time in a browser on a phone).
- **No hype.** No "blazing", "game-changing", "massive". Plain verbs and the number speak.
- **Plain words.** A technical term is explained the first time it appears (precompression, compression level, Zstandard).
- **No em-dashes.** Colon, comma, parentheses or a period instead.
- **We write as Muslims, in every text.** The `muslim-voice` skill applies to everything written here, the report, the README, the docs and the commit messages included: Alhamdulillah, Mashallah and the other words where they carry meaning, Allah (not God), polite but not submissive, no "to be honest". The Prophet ﷺ always carries ﷺ.
- **Inshallah where there is real future intent:** "will inshallah + verb", never moved to the end of a sentence, never on a measured fact; the `inshallah` skill has the rules.

## Words we choose

| We say | Never | Why |
| --- | --- | --- |
| smaller, larger, by N % | crushes, destroys | the number says how much |
| Brotli level 11 | max compression | each format has its own scale |
| on this machine | always, in general | a figure holds for what was measured |

## Topics with their own file

- (None yet.)
