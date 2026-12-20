"use client";

import { useEffect, useRef } from "react";
import { initCurases, destroyCurases, type CurasesOptions, type CurasesInstance } from "./index";

export type CurasesProps = CurasesOptions;

function syncOptions(instance: CurasesInstance, previous: CurasesOptions, options: CurasesOptions) {
  if (previous.cursor !== options.cursor) instance.setCursor(options.cursor ?? "Handy");
  if (previous.size !== options.size) instance.setSize(options.size ?? 1.5);
  if (previous.speed !== options.speed) instance.setSpeed(options.speed ?? 1);
  if (previous.color !== options.color) instance.setColor(options.color ?? "");
  if (previous.edgeDive !== options.edgeDive) instance.setEdgeDive(options.edgeDive ?? true);
}

/**
 * React hook to initialize and manage Curases custom cursor.
 */
export function useCurases(options: CurasesOptions = {}): React.MutableRefObject<CurasesInstance | null> {
  const instanceRef = useRef<CurasesInstance | null>(null);

  const { hideNativeCursor, cdnUrl } = options;
  const latest = useRef(options);

  // Track committed props even while the remote script is still loading.
  useEffect(() => {
    const previous = latest.current;
    latest.current = options;
    if (instanceRef.current) syncOptions(instanceRef.current, previous, options);
  }, [options]);

  useEffect(() => {
    let cancelled = false;
    const initial = latest.current;
    initCurases(initial).then((instance) => {
      if (cancelled) return;
      instanceRef.current = instance;
      syncOptions(instance, initial, latest.current);
    }).catch((error) => {
      if (!cancelled) console.warn("[Curases] Initialization failed", error);
    });

    return () => {
      cancelled = true;
      destroyCurases();
      instanceRef.current = null;
    };
  }, [hideNativeCursor, cdnUrl]);

  return instanceRef;
}

/**
 * Drop-in React component for Next.js and React applications.
 *
 * @example
 * ```tsx
 * import { Curases } from "curases/react";
 *
 * export default function RootLayout({ children }: { children: React.ReactNode }) {
 *   return (
 *     <html>
 *       <body>
 *         <Curases cursor="Handy" size={1.5} />
 *         {children}
 *       </body>
 *     </html>
 *   );
 * }
 * ```
 */
export function Curases(props: CurasesProps): null {
  useCurases(props);
  return null;
}

export default Curases;
