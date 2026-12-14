# Fonts

LaWallet uses two families by Vercel, both under the [SIL Open Font License 1.1](https://openfontlicense.org): **Geist** and **Geist Mono**. Source: https://github.com/vercel/geist-font

The font files are not copied into this repository. Load them from one of these:

**Google Fonts** (any page)

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@300..900&family=Geist+Mono:wght@400;500&display=swap" rel="stylesheet">
```

**Next.js**

```js
import { Geist, Geist_Mono } from 'next/font/google'
const sans = Geist({ subsets: ['latin'], variable: '--font-geist' })
const mono = Geist_Mono({ subsets: ['latin'], variable: '--font-geist-mono' })
```

**Self-hosted** (no request to a third party)

```bash
npm install @fontsource-variable/geist @fontsource-variable/geist-mono
```

```js
import '@fontsource-variable/geist'
import '@fontsource-variable/geist-mono'
```

Fontsource names the families `Geist Variable` and `Geist Mono Variable`; put those first in your font stack, or override `--lw-font-sans` and `--lw-font-mono`.

**Design tools**: install the families from Google Fonts or the repository above.

Weights in use: 300, 400, 500, 600, 800, 900 for Geist; 400 and 500 for Geist Mono. The scale and the rules are in [guidelines/typography.md](../guidelines/typography.md).

The logo does not depend on the font: its wordmark is outlined artwork.
