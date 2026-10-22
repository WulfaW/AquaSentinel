"use client";

import { useLang } from "@/lib/i18n";

export function HowItWorks() {
  const { t } = useLang();
  return (
    <section className="how">
      <h2>{t.how.title}</h2>
      <p className="how-intro">{t.how.intro}</p>
      <ol className="how-steps">
        {t.how.steps.map(([title, text], i) => (
          <li key={title}>
            <span className="how-num">{i + 1}</span>
            <strong>{title}</strong>
            <p>{text}</p>
          </li>
        ))}
      </ol>
      <p className="how-note">{t.how.note}</p>
    </section>
  );
}
