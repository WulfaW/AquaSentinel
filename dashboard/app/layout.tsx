import type { Metadata } from "next";

import { LangProvider } from "@/lib/i18n";

import "./globals.css";

export const metadata: Metadata = {
  title: "AquaSentinel",
  description: "Live water toxicity monitoring with Daphnia magna on Arduino UNO Q",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <LangProvider>{children}</LangProvider>
      </body>
    </html>
  );
}
