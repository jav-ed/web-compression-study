import hashlib
import json
import random
from xml.sax.saxutils import escape

VERSION = "1"


def markup(title, paragraphs, language="en"):
    content = "".join(f"<p>{escape(paragraph)}</p>" for paragraph in paragraphs)
    return (
        f'<!doctype html><html lang="{language}"><meta charset="utf-8">'
        f"<title>{title}</title><main><h1>{title}</h1>{content}</main></html>\n"
    ).encode()


def stylesheet(rules):
    return ("\n".join(rules) + "\n").encode()


def diagram(count, seed):
    rng = random.Random(seed)
    drawing = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 800" role="img">',
               "<title>Map of the study fixtures</title>"]
    for index in range(count):
        x, y = rng.randrange(1050), rng.randrange(740)
        target_x, target_y = x + rng.randrange(10, 140), y + rng.randrange(1, 60)
        fill = ("#165346", "#e4b760", "#832d54", "#403c7a")[index % 4]
        drawing.append(f'<path d="M{x} {y}Q{target_x} {y} {target_x} {target_y}" stroke="{fill}" fill="none"/>')
        drawing.append(f'<text x="{target_x}" y="{target_y + 12}">Station {index + 1}</text>')
    return ("\n".join(drawing) + "\n</svg>\n").encode()


def observations(count, distinct=False):
    rng = random.Random(1601)
    stations = ("East Gate", "North Bank", "West Field", "Central Pier")
    data = []
    for index in range(count):
        reading = {"station": stations[index % 4], "id": index + 1,
                   "height_cm": round(rng.uniform(3, 1400), 2), "status": ["valid", "pending"][index % 7 == 0]}
        if distinct:
            reading["fingerprint"] = hashlib.sha256(f"observation {index}".encode()).hexdigest()
        data.append(reading)
    return (json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n").encode()


def generated():
    # A complete module exporting add(i32, i32) -> i32, with one function body.
    add_wasm = bytes.fromhex(
        "0061736d0100000001070160027f7f017f030201000707010361646400000a09010700200020016a0b"
    )
    return {
        "html-notice.html": markup("Notice", ["Back at noon."]),
        "html-hours.html": markup("Öffnungszeiten", ["Montag bis Freitag von 8 bis 18 Uhr.", "Samstags geschlossen."], "de"),
        "html-library.html": markup("Library", ["Borrow up to six books at a time.", "Bring your library card on your first visit.", "A return slot faces the courtyard."]),
        "html-faq.html": markup("Questions", ["Where can I borrow a book? Visit the reference desk on level one.", "Can I renew it? An available renewal appears in your account."] * 9),
        "html-schedule.html": markup("Workshop schedule", [f"Session {index + 1} meets in room {103 + index % 8}. Bring the notes from the previous session." for index in range(38)]),
        "css-reset.css": stylesheet(["*, *::before, *::after { box-sizing: border-box; }", "body { margin: 0; }", "img { max-width: 100%; }"]),
        "css-card.css": stylesheet([".card { padding: 1rem; border: 1px solid #474747; border-radius: .5rem; }", ".card:focus-within { outline: 2px solid currentColor; }", "@media (min-width: 30rem) { .card { padding: 1.5rem; } }"]),
        "css-palette.css": stylesheet([f".swatch-{index} {{ background: hsl({index * 17 % 360} 45% 88%); border-color: hsl({index * 17 % 360} 46% 32%); }}" for index in range(55)]),
        "css-layout.css": stylesheet([f".grid-{index} {{ display: grid; grid-template-columns: repeat({index % 7 + 1}, minmax(0, 1fr)); gap: {index % 5 + 1}rem; }}" for index in range(60)]),
        "svg-dot.svg": b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><circle cx="12" cy="12" r="8"/></svg>\n',
        "svg-map-small.svg": diagram(16, 5),
        "svg-map-medium.svg": diagram(170, 6),
        "svg-map-large.svg": diagram(620, 7),
        "json-small.json": b'{"locale":"en","theme":"light","results":[]}\n',
        "json-records.json": observations(20),
        "json-catalogue.json": observations(160),
        "json-fingerprints.json": observations(630, distinct=True),
        "json-export.json": observations(13900),
        "json-distinct.json": observations(1200, distinct=True),
        "xml-feed.xml": b'<?xml version="1.0"?><feed><entry><title>Library hours</title></entry></feed>\n',
        "xml-inventory.xml": ('<?xml version="1.0"?><inventory>' + "".join(
            f'<entry id="{index}"><shelf>{index % 19}</shelf><status>available</status></entry>'
            for index in range(480)
        ) + "</inventory>\n").encode(),
        "txt-empty.txt": b"",
        "txt-short.txt": b"Bring your library card.\n",
        "txt-notes.txt": ("Library notes\n" + "\n".join(
            f"Room {index + 1} holds {((index * 11) % 17) + 1} copies of the reference guide."
            for index in range(88)
        ) + "\n").encode(),
        "txt-repeated.txt": ("Same line repeated for this control.\n" * 1024).encode(),
        "wasm-add.wasm": add_wasm,
    }
