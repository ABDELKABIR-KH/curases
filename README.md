<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
    <img src="assets/logo-light.svg" alt="Curases" width="124" height="32">
  </picture>
</p>

<p>
  <a href="https://www.npmjs.com/package/curases">
    <img src="https://img.shields.io/npm/v/curases?style=flat-square&color=2563eb" alt="npm version">
  </a>
  <a href="https://www.npmjs.com/package/curases">
    <img src="https://img.shields.io/npm/dt/curases?style=flat-square&color=2563eb" alt="npm downloads">
  </a>
</p>

<p>
  <a href="https://curases.com"><strong>Curases</strong></a> is a zero-dependency, ultra-lightweight custom cursor engine designed for modern web applications and AI coding agents.
</p>

## Install

### npm

```bash
npm install curases
```

```tsx
import { Curases } from "curases/react";

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <Curases cursor="Handy" size={1.5} speed={1} />
        {children}
      </body>
    </html>
  );
}
```

### CDN

```html
<script src="https://curases.com/engine.js" data-cursor="Handy" defer></script>
```

Full documentation and cursor catalog: [curases.com](https://curases.com)

---

<details>
<summary>Local development</summary>

```bash
npm install
npm run dev
npm run build
```

</details>

## License

MIT © [Curases](https://curases.com)

## Handy for Ubuntu and GNOME

[Download the Linux theme](public/Curases-Handy.tar.gz) and extract it.
From the extracted Curases-Handy folder, run `./manage.py install` as your
desktop user. Run `./manage.py uninstall` to restore your previous settings.
See the [desktop instructions](scripts/linux/README.md) for sizing options.

To rebuild from the Handy SVGs, install the project dependencies with
`npm ci`. The build uses Node.js with Sharp, Python 3 and `xcursorgen`
(from Ubuntu's `x11-apps`). The installer and smoke test use `python3-gi`.

```sh
scripts/linux/build.py
python3 -B scripts/linux/check.py
```

Optional build flags include `--static`, `--scribble` and `--color '#1b4962'`.
Each build replaces the archive in public. Pass `--static` to the test for
a static build. Run the default build before publishing the standard theme.

## Handy for Windows and macOS

Choose a desktop size in the [desktop picker](https://www.curases.com/#desktop).
The [download directory](public/desktop) contains a Windows ZIP and a macOS
ZIP for each of 24, 32, 48 and 64. These packages use static black and white
artwork and include setup and removal instructions.

- Windows uses pixels. Extract the ZIP into a permanent folder and assign
  the .cur files in [Mouse Properties](https://support.microsoft.com/en-us/windows/hardware/input-devices/change-mouse-settings)
  under Pointers. Windows may scale the artwork.
- macOS uses points. Import the .cape theme with [Mousecape](https://github.com/alexzielenski/Mousecape).
  Each role includes standard and Retina artwork. For size alone, use
  [Apple's pointer settings](https://support.apple.com/guide/mac-help/make-the-pointer-easier-to-see-mchlp2920/mac).

After `npm ci`, rebuild and validate the ZIPs with Python 3.10+ and Node.js.

```sh
python3 -B scripts/desktop/build.py
python3 -B scripts/desktop/check.py
```

Rebuild both the Linux and ZIP distributions when changing the shared
artwork in `scripts/desktop/artwork.py`. Package checks validate file
structure, dimensions and hotspots. Verify native behavior separately
on each target OS.
