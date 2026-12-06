import { useState } from "react";

import type { components } from "@/api/schema";

type Matrix = components["schemas"]["ConfusionMatrix"];
type Cell = components["schemas"]["ConfusionCell"];

const CELLS: {
  key: "truePositive" | "falsePositive" | "falseNegative" | "trueNegative";
  label: string;
}[] = [
  { key: "truePositive", label: "True positive" },
  { key: "falsePositive", label: "False positive" },
  { key: "falseNegative", label: "False negative" },
  { key: "trueNegative", label: "True negative" },
];

export default function ConfusionMatrix({ matrix }: { matrix: Matrix }) {
  const [open, setOpen] = useState<string | null>(null);
  const shown = CELLS.find((c) => c.key === open);
  const cell: Cell | undefined = shown ? matrix[shown.key] : undefined;
  return (
    <section aria-labelledby="cm-h" className="flex flex-col gap-2">
      <h4 id="cm-h" style={{ fontWeight: 600 }}>
        Confusion matrix at threshold {matrix.threshold}
      </h4>
      <div className="grid grid-cols-2 gap-2">
        {CELLS.map((c) => (
          <button
            key={c.key}
            type="button"
            className="dc-btn sec"
            aria-pressed={open === c.key}
            onClick={() => setOpen(open === c.key ? null : c.key)}
          >
            {c.label}: {matrix[c.key].count}
          </button>
        ))}
      </div>
      <p className="dc-muted" style={{ fontSize: 13 }}>
        {matrix.totalScored} patients scored
      </p>
      {shown && cell ? (
        <div role="region" aria-label={`Patients: ${shown.label}`}>
          {cell.patientIds.length === 0 ? (
            <p className="dc-muted">No patients in this cell.</p>
          ) : (
            <ul>
              {cell.patientIds.map((id) => (
                <li key={id}>{id}</li>
              ))}
            </ul>
          )}
        </div>
      ) : null}
    </section>
  );
}
