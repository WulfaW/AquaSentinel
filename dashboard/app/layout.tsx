import type { Metadata, Viewport } from "next";
import { Inter, JetBrains_Mono } from "next/font/google";

import { LangProvider } from "@/lib/i18n";

import "./globals.css";
import "./site.css";
import "./dashboard.css";

const sans = Inter({ subsets: ["latin", "latin-ext"], variable: "--font-sans", display: "swap" });
const mono = JetBrains_Mono({ subsets: ["latin", "latin-ext"], variable: "--font-mono", display: "swap" });

export const metadata: Metadata = {
  title: {
    default: "AquaSentinel | Biological Water Intelligence",
    template: "%s | AquaSentinel",
  },
  description: "AquaSentinel is a research prototype that combines Daphnia magna, computer vision, and embedded safety controls for biological water monitoring.",
  applicationName: "AquaSentinel",
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  userScalable: true,
  themeColor: [
    { media: "(prefers-color-scheme: dark)", color: "#080d14" },
    { media: "(prefers-color-scheme: light)", color: "#f4f7f7" },
  ],
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${sans.variable} ${mono.variable}`}>
      <body>
        <LangProvider>{children}</LangProvider>
      </body>
    </html>
  );
}
