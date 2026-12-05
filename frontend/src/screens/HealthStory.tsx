// @ts-nocheck -- the generated schema does not list the health-story path until the API spec is regenerated.
import { QRCodeSVG } from "qrcode.react";
import React from "react";

import { api } from "@/api/client";

const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
function fmt(d: string) {
  const p = d.split("-");
  return +p[2] + " " + MONTHS[+p[1] - 1] + " " + p[0];
}

// The patient's merged health story: dated items with source tags, gaps, expandable summary lines.
export default function HealthStory({ token }: { token: string }) {
  const [state, setState] = React.useState("loading");
  const [story, setStory] = React.useState(null);
  const [open, setOpen] = React.useState({});
  const [shared, setShared] = React.useState(null);
  const [shareState, setShareState] = React.useState("idle");

  React.useEffect(() => {
    let live = true;
    setState("loading");
    api
      .GET("/api/portal/{token}/health-story", { params: { path: { token } } })
      .then(({ data }) => {
        if (!live) return;
        if (data) {
          setStory(data);
          setState("ready");
        } else {
          setStory(null);
          setState("invalid");
        }
      })
      .catch(() => {
        if (live) {
          setStory(null);
          setState("invalid");
        }
      });
    return () => {
      live = false;
    };
  }, [token]);

  async function share() {
    setShareState("busy");
    try {
      const { data } = await api.POST("/api/portal/{token}/share", { params: { path: { token } } });
      if (data) {
        setShared(data);
        setShareState("shared");
      } else setShareState("error");
    } catch {
      setShareState("error");
    }
  }

  async function revoke() {
    setShareState("busy");
    try {
      const { data } = await api.DELETE("/api/links/{link_id}", {
        params: { path: { link_id: shared.link_id } },
      });
      if (data) {
        setShared(null);
        setShareState("revoked");
      } else setShareState("shared");
    } catch {
      setShareState("shared");
    }
  }

  if (state === "loading") return <p className="p-4 text-sm">Loading…</p>;
  if (state === "invalid")
    return (
      <div className="mx-auto w-full max-w-xl p-4" role="alert">
        <p className="font-semibold">This link is no longer valid.</p>
        <p className="text-sm">No patient data is shown.</p>
      </div>
    );

  const entries = [
    ...story.items.map((i) => ({ kind: "item", date: i.date || "", item: i })),
    ...story.gaps.map((g) => ({ kind: "gap", date: g.startDate, gap: g })),
  ].sort((a, b) => (a.date < b.date ? -1 : a.date > b.date ? 1 : 0));

  return (
    <div className="mx-auto w-full max-w-xl overflow-x-hidden p-4 break-words">
      <h1 className="text-2xl font-semibold">My health story</h1>
      <p className="mb-4 text-sm">{story.label}</p>
      <a className="mb-4 block text-sm underline" href={"/portal/" + token + "/visit-prep"}>
        Prepare for my visit
      </a>
      {story.workupUpdate ? (
        <section className="mb-4 rounded border p-3" aria-label="Update on your tests">
          <h2 className="text-lg font-semibold">{story.workupUpdate.title}</h2>
          <p className="text-sm">{story.workupUpdate.summary}</p>
          <h3 className="mt-2 font-semibold">Tests done</h3>
          <ul className="list-disc pl-5 text-sm">
            {story.workupUpdate.testsDone.map((t, k) => (
              <li key={k}>{t}</li>
            ))}
          </ul>
          <h3 className="mt-2 font-semibold">What these tests ruled out</h3>
          <ul className="list-disc pl-5 text-sm">
            {story.workupUpdate.ruledOut.map((t, k) => (
              <li key={k}>{t}</li>
            ))}
          </ul>
          <h3 className="mt-2 font-semibold">If your symptoms change</h3>
          <p className="text-sm">{story.workupUpdate.ifSymptomsChange}</p>
        </section>
      ) : null}
      <section className="mb-4 rounded border p-3">
        <h2 className="text-lg font-semibold">Share with my clinician</h2>
        <p className="text-sm">
          Sharing is by link or QR code only. Nothing is sent by email or SMS.
        </p>
        {shared ? (
          <div className="mt-2 flex flex-col gap-2">
            <a className="text-sm underline break-all" href={shared.share_link}>
              {shared.share_link}
            </a>
            <QRCodeSVG
              value={shared.qr_payload}
              size={160}
              aria-label="QR code for the share link"
            />
            <button
              type="button"
              className="self-start underline"
              disabled={shareState === "busy"}
              onClick={revoke}
            >
              Revoke share
            </button>
          </div>
        ) : (
          <button
            type="button"
            className="mt-2 underline"
            disabled={shareState === "busy"}
            onClick={share}
          >
            Share my case
          </button>
        )}
        {shareState === "revoked" ? (
          <p className="mt-2 text-sm" role="status">
            This share link is no longer valid.
          </p>
        ) : null}
        {shareState === "error" ? (
          <p className="mt-2 text-sm" role="alert">
            We could not create a share link. Try again.
          </p>
        ) : null}
      </section>
      {entries.length === 0 ? <p className="text-sm">Nothing to show yet.</p> : null}
      <ul className="flex flex-col gap-3">
        {entries.map((e, idx) =>
          e.kind === "gap" ? (
            <li key={"g" + idx} className="rounded border border-dashed p-3 text-sm">
              {e.gap.message}
            </li>
          ) : (
            <li key={e.item.id} className="rounded border p-3">
              <p className="text-xs">{e.item.date ? fmt(e.item.date) : ""}</p>
              <p className="text-sm">{e.item.description}</p>
              <p className="mt-1 flex flex-wrap gap-1 text-xs">
                {e.item.sourceTags.map((t) => (
                  <span key={t} className="rounded border px-2 py-0.5">
                    {t}
                  </span>
                ))}
              </p>
              {e.item.detailLines.length > 0 ? (
                <div className="mt-1 text-sm">
                  <button
                    type="button"
                    className="underline"
                    aria-expanded={!!open[e.item.id]}
                    onClick={() => setOpen((o) => ({ ...o, [e.item.id]: !o[e.item.id] }))}
                  >
                    {open[e.item.id] ? "Hide details" : "Show details"}
                  </button>
                  {open[e.item.id] ? e.item.detailLines.map((l, k) => <p key={k}>{l}</p>) : null}
                </div>
              ) : null}
            </li>
          ),
        )}
      </ul>
    </div>
  );
}
