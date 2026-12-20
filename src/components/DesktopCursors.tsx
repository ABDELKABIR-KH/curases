"use client";

import Image from "next/image";
import { Download } from "lucide-react";
import { useState } from "react";

const systems = ["Linux", "Windows", "macOS"] as const;
type System = (typeof systems)[number];
const sizes = [24, 32, 48, 64];
const formats = {
  Linux: "GNOME · Animated Xcursor",
  Windows: "Mouse Properties · Static .cur files",
  macOS: "Mousecape required · Static .cape theme",
};

function Setup({ system, size }: { system: System; size: number }) {
  if (system === "Linux") {
    return (
      <>
        <p>Extract the archive and open a terminal in Curases-Handy. On GNOME with Python 3 and python3-gi, run this without sudo.</p>
        <code className="block break-all rounded-lg bg-panel px-3 py-2 text-ink select-all">
          ./manage.py install --size {size}
        </code>
        <p>Already installed? Change the size with <code className="text-ink select-all">gsettings set org.gnome.desktop.interface cursor-size {size}</code>.</p>
        <p>Run <code className="text-ink">./manage.py uninstall</code> to restore your previous settings.</p>
      </>
    );
  }

  if (system === "Windows") {
    return (
      <>
        <p>Extract the ZIP to a folder you’ll keep. Press <strong>Win + R</strong>, enter <code className="text-ink select-all">main.cpl</code> and open <strong>Pointers</strong>. Save your current scheme first.</p>
        <p>Select <strong>Normal Select</strong>, click <strong>Browse</strong> and open <code>Normal Select.cur</code>. Repeat for the other roles you want. Choose <strong>Save As</strong> and <strong>Apply</strong>.</p>
        <p>To undo, select your previous scheme and click Apply. Windows display scaling can affect the final size.</p>
      </>
    );
  }

  return (
    <>
      <p>For Handy, you’ll need a compatible version of <a className="font-semibold text-ink underline underline-offset-2" href="https://github.com/alexzielenski/Mousecape" target="_blank" rel="noreferrer">Mousecape</a>. Extract the ZIP, double-click the .cape file to import it, then apply <strong>Handy {size} pt</strong> in Mousecape.</p>
      <p>To undo, restore the default cursors or reapply your previous cape in Mousecape.</p>
      <p>For size alone, go to <strong>System Settings → Accessibility → Display → Pointer size</strong>. No app required.</p>
    </>
  );
}

export default function DesktopCursors() {
  const [system, setSystem] = useState<System>("Linux");
  const [size, setSize] = useState(32);
  const unit = system === "macOS" ? "pt" : "px";
  const linux = system === "Linux";
  const href = linux
    ? "/Curases-Handy.tar.gz"
    : `/desktop/Curases-Handy-${system}-${size}.zip`;

  return (
    <section id="desktop" aria-labelledby="desktop-title" className="w-full text-xs leading-5">
      <h2 id="desktop-title" className="mb-2 font-bold text-[13px]">Handy for your desktop</h2>
      <fieldset className="grid grid-cols-3 gap-1 rounded-xl bg-panel p-1">
        <legend className="sr-only">Operating system</legend>
        {systems.map((os) => (
          <label key={os} className="cursor-pointer">
            <input type="radio" className="peer sr-only" name="desktop-os" checked={os === system} onChange={() => setSystem(os)} />
            <span className="block rounded-lg py-1.5 text-center font-semibold text-muted peer-checked:bg-white peer-checked:text-ink peer-checked:shadow-sm peer-focus-visible:ring-2">
              {os}
            </span>
          </label>
        ))}
      </fieldset>
      <div className="my-3 flex items-center gap-3">
        <div className="grid size-[72px] shrink-0 place-items-center rounded-xl border border-border bg-white">
          <Image src="/desktop/handy.png" alt="" width={size} height={size} unoptimized />
        </div>
        <fieldset className="min-w-0 flex-1">
          <legend className="mb-1.5 font-semibold">Desktop cursor size ({unit})</legend>
          <div className="grid grid-cols-4 gap-1.5">
            {sizes.map((value) => (
              <label key={value} className="cursor-pointer">
                <input type="radio" className="peer sr-only" name="desktop-size" checked={size === value} onChange={() => setSize(value)} />
                <span className="block rounded-lg border border-border py-1.5 text-center font-mono peer-checked:border-ink peer-checked:bg-ink peer-checked:text-white peer-focus-visible:ring-2">
                  {value}
                </span>
              </label>
            ))}
          </div>
        </fieldset>
      </div>
      <div className="flex flex-wrap items-center justify-between gap-x-3 gap-y-1">
        <a href={href} download className="inline-flex items-center gap-1.5 rounded-lg bg-ink px-3 py-2 font-bold text-white hover:bg-black">
          <Download className="size-4" aria-hidden="true" />
          Download for {system}
        </a>
        <span className="text-muted" aria-live="polite">
          {linux ? "All sizes · .tar.gz" : `${size} ${unit} · .zip`}
        </span>
      </div>
      <p className="mt-2 text-muted">{formats[system]} · Original black and white</p>
      <details className="mt-1">
        <summary className="w-fit cursor-pointer font-semibold">
          {linux ? `Install at ${size} px or change size` : `Set up Handy on ${system}`}
        </summary>
        <div className="mt-2 space-y-2 text-body">
          <Setup system={system} size={size} />
        </div>
      </details>
    </section>
  );
}
