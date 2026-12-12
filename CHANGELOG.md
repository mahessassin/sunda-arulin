# Changelog

## 0.3

First public preview.

* Three weights: Regular (from Sunda Pasangan Medium), Bold, and Black (Bold thickened by 15 units)
* Rounded corners on every straight-line corner of every glyph
* Each letter is rotated slightly (up to 5–6°); vowel signs below the letter are lowered to match
* Contextual bounce (OpenType GPOS): each letter moves up or down depending on its neighbours, so
  repeated letters never look identical; pasangan, panéléng and vowel signs move with their base letter
* Extra spacing where a letter carries pamingkal (ᮡ), and around ᮗ, ᮟ, ᮽ and the digits
* Collision test against Sunda Pasangan over 96,445 texts: Bold 6 collisions, Regular 46, Black 28,
  all in rare clusters (mostly two subjoined signs next to each other, such as ᮢ beside a pasangan)
