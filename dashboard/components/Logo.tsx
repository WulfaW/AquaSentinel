import { useId } from "react";

/** AquaSentinel mark: a water drop with a Daphnia inside. Also used as app/icon.svg. */
export function Logo({ size = 36 }: { size?: number }) {
  const gradientId = `aquasentinel-drop-${useId().replace(/:/g, "")}`;
  return (
    <svg width={size} height={size} viewBox="0 0 32 32" role="img" aria-label="AquaSentinel logo">
      <defs>
        <linearGradient id={gradientId} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#3fb6c4" />
          <stop offset="1" stopColor="#0b6f8f" />
        </linearGradient>
      </defs>
      <path d="M16 2.5C16 2.5 6 13.6 6 20.2a10 10 0 0 0 20 0C26 13.6 16 2.5 16 2.5Z" fill={`url(#${gradientId})`} />
      <g fill="none" stroke="#eaf8fb" strokeWidth="1.3" strokeLinecap="round">
        <ellipse cx="16.6" cy="21.2" rx="3.6" ry="5" transform="rotate(-18 16.6 21.2)" fill="#eaf8fb" stroke="none" />
        <path d="M14.4 16.9C12.6 15.6 11 15.6 9.6 16.4" />
        <path d="M14.6 16.4C13.6 14.6 12.2 13.8 10.8 13.8" />
        <path d="M18.4 25.8l1.6 2" />
      </g>
      <circle cx="15" cy="17.9" r="1" fill="#0b6f8f" />
    </svg>
  );
}
