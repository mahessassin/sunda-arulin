# Sunda Arulin

![Sunda Arulin dalam tiga ketebalan · Sunda Arulin in three weights](images/specimen.png)

![Sunda Pasangan Bold dan Sunda Arulin Bold · Sunda Pasangan Bold and Sunda Arulin Bold](images/banding.png)

**[Bahasa Indonesia](#bahasa-indonesia) · [English](#english)**

---

## Bahasa Indonesia

**Sunda Arulin** adalah font aksara Sunda (Unicode) bergaya anak muda: sudut hurufnya bulat dan
hurufnya bergoyang, sedikit miring dan naik-turun. *Arulin* artinya "bermain beramai-ramai". Font
ini dikembangkan dari [Sunda Pasangan](https://github.com/mahessassin/sunda-pasangan), jadi
**pasangan** tampil sebagai huruf utuh di kanan-bawah huruf sebelumnya, sesuai *Panduan Baca Tulis
Aksara Sunda*. Font ini gratis di bawah [SIL Open Font License 1.1](OFL.txt).

### Unduh

Unduh berkas zip terbaru di halaman **[Releases](../../releases/latest)**. Isinya:

| Berkas | Untuk |
|---|---|
| `SundaArulin-Regular.ttf`, `-Bold`, `-Black` | Dipasang di komputer: Word, Pages, desain, dll. |
| `OFL.txt` | Lisensi |

Untuk situs web, pakai berkas di [`fonts/webfonts/`](fonts/webfonts/).

### Cara memasang

- **Mac**: klik dua kali berkas `.ttf`, lalu pilih *Install Font*.
- **Windows**: klik kanan berkas `.ttf`, lalu pilih *Install* (atau *Install for all users*).
- **Linux**: salin berkas `.ttf` ke `~/.local/share/fonts/`, lalu jalankan `fc-cache -f`.

Setelah itu pilih font **Sunda Arulin** di aplikasi. Mulai ulang aplikasinya bila font belum muncul.

### Goyangan huruf

Setiap huruf diputar sedikit dengan sudut yang berbeda-beda. Naik-turunnya ditentukan oleh huruf di
sebelahnya, sehingga huruf yang sama berturut-turut (ᮘᮘᮘ) tidak tampak kembar. Pasangan, panéléng,
dan rarangkén selalu ikut bergerak bersama huruf induknya.

Naik-turun ini memakai fitur OpenType, yang didukung peramban web, Word, Pages, Keynote, dan
aplikasi desain modern. Di aplikasi tanpa dukungan OpenType, huruf tetap bulat dan miring, hanya
tidak naik-turun.

### Mengetik

Pasangan ditulis dengan tanda **pasangan** U+1BAB (᮫) di antara dua konsonan: ᮊ + ᮫ + ᮞ → ᮊ᮫ᮞ.
Dengan keyboard Keyman
[Complete Standard Sundanese](https://keyman.com/keyboards/sundanese_complete), tekan <kbd>\\</kbd>:
<kbd>r k \\ s</kbd> → ᮛᮊ᮫ᮞ (*raksa*).

### Memakai di situs web

```css
@font-face {
  font-family: 'Sunda Arulin';
  src: url('/fonts/SundaArulin-Regular.woff2') format('woff2');
  font-weight: 400;
  font-display: swap;
  unicode-range: U+1B80-1BBF, U+1CC0-1CC7;
}
@font-face {
  font-family: 'Sunda Arulin';
  src: url('/fonts/SundaArulin-Bold.woff2') format('woff2');
  font-weight: 700;
  font-display: swap;
  unicode-range: U+1B80-1BBF, U+1CC0-1CC7;
}
@font-face {
  font-family: 'Sunda Arulin';
  src: url('/fonts/SundaArulin-Black.woff2') format('woff2');
  font-weight: 900;
  font-display: swap;
  unicode-range: U+1B80-1BBF, U+1CC0-1CC7;
}
h1, h2 { font-family: 'Sunda Arulin', sans-serif; }
```

Karena `unicode-range` hanya mencakup aksara Sunda, huruf Latin tetap memakai font berikutnya.

### Membangun dari sumber

Font ini dibuat otomatis dari Sunda Pasangan dengan Python dan fontTools. Lihat [`sources/`](sources/).

### Lisensi

Font ini berlisensi [SIL Open Font License 1.1](OFL.txt): boleh dipakai, dibagikan, disematkan di situs
dan aplikasi, serta dimodifikasi, termasuk untuk keperluan komersial. Font ini tidak boleh dijual sebagai
berkas tersendiri, dan font turunannya harus tetap berlisensi OFL.

Copyright 2022 The Noto Project Authors. Modifikasi: Copyright 2026 Mahesa Muhammad Elba.

---

## English

**Sunda Arulin** is a playful Unicode font for the Sundanese script (aksara Sunda): rounded corners
and bouncing letters that are slightly tilted and move up and down. *Arulin* is Sundanese for
"playing together". It is based on [Sunda Pasangan](https://github.com/mahessassin/sunda-pasangan),
so **pasangan** (subjoined consonants) appear as a full letter at the lower right of the previous
letter, as taught in *Panduan Baca Tulis Aksara Sunda*. It is free under the
[SIL Open Font License 1.1](OFL.txt).

### Download

Get the latest zip from **[Releases](../../releases/latest)**. It contains:

| File | For |
|---|---|
| `SundaArulin-Regular.ttf`, `-Bold`, `-Black` | Installing on your computer: Word, Pages, design apps, etc. |
| `OFL.txt` | License |

For websites, use the files in [`fonts/webfonts/`](fonts/webfonts/).

### Installing

- **Mac**: double-click the `.ttf` file and choose *Install Font*.
- **Windows**: right-click the `.ttf` file and choose *Install* (or *Install for all users*).
- **Linux**: copy the `.ttf` files to `~/.local/share/fonts/` and run `fc-cache -f`.

Then choose **Sunda Arulin** in your app. Restart the app if the font does not appear.

### The bounce

Each letter is rotated slightly, by a different angle. How high or low a letter sits depends on its
neighbours, so repeated letters (ᮘᮘᮘ) never look identical. Pasangan, panéléng and vowel signs always
move together with their base letter.

The up-and-down movement uses OpenType features, which web browsers, Word, Pages, Keynote and modern
design apps support. In apps without OpenType support the letters are still rounded and tilted, but
do not move up and down.

### Typing

A pasangan is encoded with the **SUNDANESE SIGN PASANGAN** U+1BAB (᮫) between two consonants:
ᮊ + ᮫ + ᮞ → ᮊ᮫ᮞ. With the Keyman keyboard
[Complete Standard Sundanese](https://keyman.com/keyboards/sundanese_complete), press <kbd>\\</kbd>:
<kbd>r k \\ s</kbd> → ᮛᮊ᮫ᮞ (*raksa*).

### Using on a website

```css
@font-face {
  font-family: 'Sunda Arulin';
  src: url('/fonts/SundaArulin-Regular.woff2') format('woff2');
  font-weight: 400;
  font-display: swap;
  unicode-range: U+1B80-1BBF, U+1CC0-1CC7;
}
@font-face {
  font-family: 'Sunda Arulin';
  src: url('/fonts/SundaArulin-Bold.woff2') format('woff2');
  font-weight: 700;
  font-display: swap;
  unicode-range: U+1B80-1BBF, U+1CC0-1CC7;
}
@font-face {
  font-family: 'Sunda Arulin';
  src: url('/fonts/SundaArulin-Black.woff2') format('woff2');
  font-weight: 900;
  font-display: swap;
  unicode-range: U+1B80-1BBF, U+1CC0-1CC7;
}
h1, h2 { font-family: 'Sunda Arulin', sans-serif; }
```

The `unicode-range` limits the font to Sundanese characters, so Latin text falls back to your next font.

### Building from source

The fonts are generated from Sunda Pasangan with Python and fontTools. See [`sources/`](sources/).

### License

This font is licensed under the [SIL Open Font License 1.1](OFL.txt): you may use, share, embed it in
websites and apps, and modify it, including for commercial purposes. It may not be sold as a font file on
its own, and modified versions must remain under the OFL.

Copyright 2022 The Noto Project Authors. Modifications: Copyright 2026 Mahesa Muhammad Elba.
