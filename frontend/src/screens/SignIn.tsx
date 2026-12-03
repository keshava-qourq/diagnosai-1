// @ts-nocheck -- generated from the approved design under its JS runtime contract; not hand-written TypeScript.
/* eslint-disable @typescript-eslint/no-unused-vars */
import React from "react";

import * as UI from "@/lib/ui";
import { Icons } from "@/lib/icons";
import { brand } from "@/lib/brand";
import { useNavigate } from "@/lib/navigate";
import { api } from "@/api/client";
import { clearSessionToken, setSessionToken } from "@/lib/api";

const { Select, Avatar } = UI;

const { Check } = Icons;

const PLACEHOLDER_PASSWORD = "<set-at-first-login>";
const IDLE_MINUTES = 30;

const ACCOUNTS = [
  {
    email: "anita.patel@diagnosai.demo",
    name: "Dr. Anita Patel",
    title: "Primary care physician",
    role: "clinician",
    mustSet: true,
    active: true,
  },
  {
    email: "wei.chen@diagnosai.demo",
    name: "Dr. Wei Chen",
    title: "Rheumatologist",
    role: "viewer-no",
    mustSet: false,
    active: true,
  },
  {
    email: "sam.okafor@diagnosai.demo",
    name: "Sam Okafor",
    title: "Advisor walkthrough",
    role: "viewer",
    mustSet: false,
    active: true,
  },
  {
    email: "lena.brandt@diagnosai.demo",
    name: "Dr. Lena Brandt",
    title: "Former fellow",
    role: "clinician",
    mustSet: false,
    active: false,
  },
].map((a) => (a.role === "viewer-no" ? { ...a, role: "clinician" } : a));

const ROLES = {
  clinician: {
    label: "Clinician",
    landing: "Worklist",
    route: "worklist",
    can: [
      "Worklist of scored patients",
      "One-page case summaries",
      "Decision and workup outcome capture",
      "Referral packet export",
    ],
  },
  viewer: {
    label: "Demo viewer",
    landing: "Odyssey replay",
    route: "odyssey-replay",
    can: ["Odyssey replay"],
    cannot: ["Worklist", "Case summaries", "Decision capture", "Evaluation view"],
  },
};

const CSS = `
.sg-page{min-height:100vh;background:var(--brand-bg);color:var(--brand-fg);font-family:inter,"inter Fallback",Arial,Helvetica,sans-serif;font-size:15px;line-height:1.5}
.sg-wrap{max-width:1440px;margin:0 auto;padding-left:24px;padding-right:24px}
.sg-grid{display:grid;grid-template-columns:1fr;gap:16px}
@media (min-width:1024px){.sg-grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:24px}.sg-span2{grid-column:span 2}}
.sg-card{border:1px solid color-mix(in srgb,var(--brand-fg) 18%,transparent);border-radius:40px;background:var(--brand-bg)}
.sg-muted{color:var(--brand-fg-muted)}
.sg-h1{font-size:28px;line-height:1.2;font-weight:700;letter-spacing:-0.01em;margin:0}
.sg-h2{font-size:24px;line-height:1.25;font-weight:700;margin:0}
.sg-h3{font-size:15px;line-height:1.4;font-weight:600;margin:0}
.sg-small{font-size:13px;line-height:1.5}
.sg-label{display:block;font-size:13px;font-weight:600;margin-bottom:8px;padding-left:20px}
.sg-field{width:100%;height:48px;border:1px solid color-mix(in srgb,var(--brand-fg) 30%,transparent);border-radius:40px;padding:0 20px;font-size:15px;font-family:inherit;background:var(--brand-bg);color:var(--brand-fg);transition:border-color 180ms}
.sg-field:hover{border-color:var(--brand-fg)}
.sg-field[aria-invalid="true"]{border-color:var(--brand-fg);border-width:1px;border-style:dashed}
.sg-btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:48px;padding:0 24px;border-radius:40px;font-size:15px;font-weight:600;font-family:inherit;cursor:pointer;border:1px solid var(--brand-fg);transition:background-color 180ms,color 180ms,opacity 180ms}
.sg-btn-primary{background:var(--sg-primary);color:var(--brand-bg)}
.sg-btn-primary:hover:not(:disabled){opacity:.85}
.sg-btn-primary:active:not(:disabled){opacity:.7}
.sg-btn-ghost{background:transparent;color:var(--brand-fg);border-color:color-mix(in srgb,var(--brand-fg) 30%,transparent)}
.sg-btn-ghost:hover:not(:disabled){border-color:var(--brand-fg)}
.sg-btn:disabled{opacity:.5;cursor:not-allowed}
.sg-link{background:none;border:0;padding:8px 12px;border-radius:40px;font:inherit;font-size:13px;font-weight:600;text-decoration:underline;cursor:pointer;color:var(--brand-fg);transition:background-color 180ms}
.sg-link:hover{background:color-mix(in srgb,var(--brand-fg) 8%,transparent)}
.sg-pill{display:inline-flex;align-items:center;gap:8px;border:1px solid color-mix(in srgb,var(--brand-fg) 30%,transparent);border-radius:999px;padding:4px 12px;font-size:13px;font-weight:600;white-space:nowrap}
.sg-pill-solid{background:var(--sg-accent);color:var(--brand-bg);border-color:var(--sg-accent)}
.sg-acct{display:flex;align-items:center;gap:12px;width:100%;text-align:left;background:transparent;border:1px solid color-mix(in srgb,var(--brand-fg) 18%,transparent);border-radius:40px;padding:12px 20px 12px 12px;cursor:pointer;font:inherit;color:inherit;transition:border-color 180ms,background-color 180ms}
.sg-acct:hover{border-color:var(--brand-fg)}
.sg-acct[aria-pressed="true"]{border-color:var(--brand-fg);background:color-mix(in srgb,var(--brand-fg) 6%,transparent)}
.sg-page :focus-visible{outline:2px solid var(--brand-fg);outline-offset:2px}
.sg-gap{background-image:repeating-linear-gradient(135deg,color-mix(in srgb,var(--brand-fg) 35%,transparent) 0 1px,transparent 1px 6px);border:1px dashed color-mix(in srgb,var(--brand-fg) 40%,transparent);border-radius:40px}
.sg-enter{animation:sg-in 300ms ease-out both}
@keyframes sg-in{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
@keyframes sg-spin{to{transform:rotate(360deg)}}
.sg-spin{width:16px;height:16px;border-radius:50%;border:2px solid currentColor;border-right-color:transparent;animation:sg-spin 500ms linear infinite}
@media (prefers-reduced-motion:reduce){.sg-enter,.sg-spin{animation:none}.sg-page *{transition:none !important}}
`;

export default function Screen() {
  const navigate = useNavigate();
  const [step, setStep] = React.useState("signin");
  const [email, setEmail] = React.useState("");
  const [password, setPassword] = React.useState("");
  const [showPw, setShowPw] = React.useState(false);
  const [error, setError] = React.useState("");
  const [busy, setBusy] = React.useState(false);
  const [user, setUser] = React.useState(null);
  const [newPw, setNewPw] = React.useState("");
  const [confirmPw, setConfirmPw] = React.useState("");
  const [pwError, setPwError] = React.useState("");
  const headingRef = React.useRef(null);
  const timer = React.useRef(null);
  const currentPw = React.useRef("");

  React.useEffect(() => () => clearTimeout(timer.current), []);
  React.useEffect(() => {
    if (step !== "signin" && headingRef.current) headingRef.current.focus();
  }, [step]);

  const cssVars = { "--sg-primary": brand.primaryColor, "--sg-accent": brand.accentColor };

  function submit(e) {
    e.preventDefault();
    if (busy) return;
    if (!email.trim() || !password) {
      setError("Enter both your email address and your password.");
      return;
    }
    setError("");
    setBusy(true);
    const entered = password;
    api
      .POST("/api/auth/login", { body: { email: email.trim(), password: entered } })
      .then(({ data }) => {
        setBusy(false);
        setPassword("");
        if (!data) {
          setError(
            "That email and password do not match an active account. Check both and try again, or ask your demo operator.",
          );
          return;
        }
        setSessionToken(data.token);
        const roleKey = String(data.role).toLowerCase().includes("viewer") ? "viewer" : "clinician";
        setUser({ name: email.trim(), role: roleKey });
        if (data.passwordChangeRequired) {
          currentPw.current = entered;
          setStep("setpw");
        } else {
          setStep("done");
        }
      })
      .catch(() => {
        setBusy(false);
        setPassword("");
        setError(
          "That email and password do not match an active account. Check both and try again, or ask your demo operator.",
        );
      });
  }

  const rules = [
    { ok: newPw.length >= 12, text: "At least 12 characters" },
    {
      ok: newPw.length > 0 && newPw !== PLACEHOLDER_PASSWORD,
      text: "Not the first-login placeholder",
    },
    { ok: newPw.length > 0 && newPw === confirmPw, text: "Both entries match" },
  ];

  function savePassword(e) {
    e.preventDefault();
    if (!rules.every((r) => r.ok)) {
      setPwError(
        "Your new password is not ready yet. Each requirement below needs a tick before you can continue.",
      );
      return;
    }
    setPwError("");
    api
      .POST("/api/auth/password", {
        body: { currentPassword: currentPw.current, newPassword: newPw },
      })
      .then(({ data }) => {
        if (!data) {
          setPwError("Your new password could not be saved. Choose a different one and try again.");
          return;
        }
        currentPw.current = "";
        setNewPw("");
        setConfirmPw("");
        setStep("done");
      })
      .catch(() => {
        setPwError("Your new password could not be saved. Choose a different one and try again.");
      });
  }

  function signOut() {
    clearSessionToken();
    currentPw.current = "";
    setUser(null);
    setEmail("");
    setPassword("");
    setError("");
    setStep("signin");
  }

  function pickAccount(a) {
    setEmail(a.email);
    setPassword("");
    setError("");
    setStep("signin");
  }

  const role = user ? ROLES[user.role] : null;

  return (
    <div className="sg-page" style={cssVars}>
      <style>{CSS}</style>

      {/* Top bar */}
      <header
        style={{ borderBottom: "1px solid color-mix(in srgb,var(--brand-fg) 18%,transparent)" }}
      >
        <div
          className="sg-wrap"
          style={{
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            gap: 16,
            paddingTop: 16,
            paddingBottom: 16,
            flexWrap: "wrap",
          }}
        >
          <span style={{ fontSize: 24, fontWeight: 700, letterSpacing: "-0.02em" }}>DiagnosAI</span>
          <span className="sg-pill">
            <Icons.AlertCircle width={16} height={16} aria-hidden="true" />
            Synthetic demonstration data
          </span>
        </div>
      </header>

      <main className="sg-wrap" style={{ paddingTop: 40, paddingBottom: 40 }}>
        {/* Intro + form row */}
        <div className="sg-grid">
          <section className="sg-card sg-span2" style={{ padding: 40 }} aria-labelledby="sg-title">
            <div style={{ display: "grid", gap: 40 }} className="sg-inner">
              <div>
                <p
                  className="sg-small sg-muted"
                  style={{ margin: 0, marginBottom: 8, fontWeight: 600 }}
                >
                  Axial spondyloarthritis proof of concept
                </p>
                <h1 className="sg-h1" id="sg-title">
                  Sign in to DiagnosAI
                </h1>
                <p className="sg-muted" style={{ margin: 0, marginTop: 12, maxWidth: 560 }}>
                  Sign in with the account your team set up for you.
                </p>
              </div>

              <div style={{ maxWidth: 480 }}>
                {step === "signin" && (
                  <form
                    onSubmit={submit}
                    noValidate
                    className="sg-enter"
                    aria-describedby={error ? "sg-error" : undefined}
                  >
                    <h2
                      className="sg-h2"
                      tabIndex={-1}
                      ref={headingRef}
                      style={{ marginBottom: 24 }}
                    >
                      Welcome back
                    </h2>

                    {error && (
                      <div
                        id="sg-error"
                        role="alert"
                        className="sg-enter"
                        style={{
                          display: "flex",
                          gap: 12,
                          alignItems: "flex-start",
                          border: "1px dashed var(--brand-fg)",
                          borderRadius: 40,
                          padding: "12px 20px",
                          marginBottom: 24,
                        }}
                      >
                        <Icons.AlertCircle
                          width={20}
                          height={20}
                          aria-hidden="true"
                          style={{ flexShrink: 0, marginTop: 2 }}
                        />
                        <span className="sg-small">{error}</span>
                      </div>
                    )}

                    <div style={{ marginBottom: 16 }}>
                      <label className="sg-label" htmlFor="sg-email">
                        Email address
                      </label>
                      <input
                        id="sg-email"
                        className="sg-field"
                        type="email"
                        autoComplete="username"
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        aria-invalid={error ? "true" : "false"}
                        disabled={busy}
                      />
                    </div>

                    <div style={{ marginBottom: 24 }}>
                      <label className="sg-label" htmlFor="sg-password">
                        Password
                      </label>
                      <div style={{ position: "relative" }}>
                        <input
                          id="sg-password"
                          className="sg-field"
                          style={{ paddingRight: 88 }}
                          type={showPw ? "text" : "password"}
                          autoComplete="current-password"
                          value={password}
                          onChange={(e) => setPassword(e.target.value)}
                          aria-invalid={error ? "true" : "false"}
                          disabled={busy}
                        />
                        <button
                          type="button"
                          className="sg-link"
                          onClick={() => setShowPw(!showPw)}
                          aria-pressed={showPw}
                          aria-label={showPw ? "Hide password" : "Show password"}
                          style={{ position: "absolute", right: 8, top: 4, minHeight: 40 }}
                        >
                          {showPw ? "Hide" : "Show"}
                        </button>
                      </div>
                    </div>

                    <button
                      type="submit"
                      className="sg-btn sg-btn-primary"
                      disabled={busy}
                      style={{ width: "100%" }}
                    >
                      {busy ? (
                        <>
                          <span className="sg-spin" aria-hidden="true" /> Signing you in…
                        </>
                      ) : (
                        <>
                          Sign in <Icons.ArrowRight width={16} height={16} aria-hidden="true" />
                        </>
                      )}
                    </button>
                    <p
                      className="sg-small sg-muted"
                      role="status"
                      style={{ margin: 0, marginTop: 16 }}
                    >
                      {busy
                        ? "Checking your account."
                        : "First time here? Your password is still the placeholder; you will choose a new one next."}
                    </p>
                  </form>
                )}

                {step === "setpw" && user && (
                  <form onSubmit={savePassword} noValidate className="sg-enter">
                    <p
                      className="sg-small sg-muted"
                      style={{ margin: 0, marginBottom: 8, fontWeight: 600 }}
                    >
                      Step 2 of 2 · {user.name}
                    </p>
                    <h2
                      className="sg-h2"
                      tabIndex={-1}
                      ref={headingRef}
                      style={{ marginBottom: 12 }}
                    >
                      Choose a new password
                    </h2>
                    <p className="sg-muted" style={{ margin: 0, marginBottom: 24 }}>
                      Your account still uses the placeholder password. Set your own before you can
                      reach any patient data.
                    </p>

                    {pwError && (
                      <div
                        role="alert"
                        className="sg-enter"
                        style={{
                          display: "flex",
                          gap: 12,
                          alignItems: "flex-start",
                          border: "1px dashed var(--brand-fg)",
                          borderRadius: 40,
                          padding: "12px 20px",
                          marginBottom: 24,
                        }}
                      >
                        <Icons.AlertCircle
                          width={20}
                          height={20}
                          aria-hidden="true"
                          style={{ flexShrink: 0, marginTop: 2 }}
                        />
                        <span className="sg-small">{pwError}</span>
                      </div>
                    )}

                    <div style={{ marginBottom: 16 }}>
                      <label className="sg-label" htmlFor="sg-new">
                        New password
                      </label>
                      <input
                        id="sg-new"
                        className="sg-field"
                        type="password"
                        autoComplete="new-password"
                        value={newPw}
                        onChange={(e) => setNewPw(e.target.value)}
                        aria-describedby="sg-rules"
                      />
                    </div>
                    <div style={{ marginBottom: 16 }}>
                      <label className="sg-label" htmlFor="sg-confirm">
                        Confirm new password
                      </label>
                      <input
                        id="sg-confirm"
                        className="sg-field"
                        type="password"
                        autoComplete="new-password"
                        value={confirmPw}
                        onChange={(e) => setConfirmPw(e.target.value)}
                        aria-describedby="sg-rules"
                      />
                    </div>

                    <ul
                      id="sg-rules"
                      style={{
                        listStyle: "none",
                        margin: 0,
                        marginBottom: 24,
                        padding: "0 20px",
                        display: "grid",
                        gap: 8,
                      }}
                    >
                      {rules.map((r) => (
                        <li
                          key={r.text}
                          className="sg-small"
                          style={{ display: "flex", alignItems: "center", gap: 8 }}
                        >
                          {r.ok ? (
                            <Icons.CheckCircle width={16} height={16} aria-hidden="true" />
                          ) : (
                            <Icons.Clock
                              width={16}
                              height={16}
                              aria-hidden="true"
                              className="sg-muted"
                            />
                          )}
                          <span className={r.ok ? "" : "sg-muted"}>
                            {r.text}
                            <span
                              style={{
                                position: "absolute",
                                width: 1,
                                height: 1,
                                overflow: "hidden",
                                clip: "rect(0 0 0 0)",
                              }}
                            >
                              {r.ok ? " — done" : " — not yet"}
                            </span>
                          </span>
                        </li>
                      ))}
                    </ul>

                    <div style={{ display: "flex", gap: 12, flexWrap: "wrap" }}>
                      <button type="submit" className="sg-btn sg-btn-primary">
                        Save password and continue
                      </button>
                      <button type="button" className="sg-btn sg-btn-ghost" onClick={signOut}>
                        Cancel
                      </button>
                    </div>
                  </form>
                )}

                {step === "done" && user && role && (
                  <div className="sg-enter" role="status">
                    <p
                      className="sg-small sg-muted"
                      style={{ margin: 0, marginBottom: 8, fontWeight: 600 }}
                    >
                      <Icons.CheckCircle
                        width={16}
                        height={16}
                        aria-hidden="true"
                        style={{ display: "inline", verticalAlign: "-3px", marginRight: 8 }}
                      />
                      You are signed in
                    </p>
                    <h2
                      className="sg-h2"
                      tabIndex={-1}
                      ref={headingRef}
                      style={{ marginBottom: 16 }}
                    >
                      Hello, {user.name}
                    </h2>
                    <div
                      style={{
                        display: "flex",
                        gap: 8,
                        alignItems: "center",
                        flexWrap: "wrap",
                        marginBottom: 24,
                      }}
                    >
                      <span className="sg-pill sg-pill-solid">
                        <Icons.User width={16} height={16} aria-hidden="true" /> Role: {role.label}
                      </span>
                      <span className="sg-small sg-muted">
                        Session ends after {IDLE_MINUTES} minutes of inactivity.
                      </span>
                    </div>
                    <p className="sg-muted" style={{ margin: 0, marginBottom: 24 }}>
                      Your role lands on{" "}
                      <strong style={{ color: "var(--brand-fg)" }}>{role.landing}</strong>.
                      {role.cannot
                        ? ` The ${role.cannot.join(", ").toLowerCase()} are closed to this role.`
                        : ""}
                    </p>
                    <div style={{ display: "flex", gap: 12, flexWrap: "wrap" }}>
                      <button
                        type="button"
                        className="sg-btn sg-btn-primary"
                        onClick={() => navigate(role.route)}
                      >
                        Open {role.landing.toLowerCase()}{" "}
                        <Icons.ArrowRight width={16} height={16} aria-hidden="true" />
                      </button>
                      <button type="button" className="sg-btn sg-btn-ghost" onClick={signOut}>
                        Sign out
                      </button>
                    </div>
                  </div>
                )}
              </div>
            </div>
          </section>

          {/* Seeded accounts */}
          <section className="sg-card" style={{ padding: 24 }} aria-labelledby="sg-accts">
            <h2 className="sg-h3" id="sg-accts">
              Seeded demo accounts
            </h2>
            <p className="sg-small sg-muted" style={{ margin: 0, marginTop: 8, marginBottom: 16 }}>
              Select one to fill in the email. In this prototype a first sign-in takes the exact
              placeholder {PLACEHOLDER_PASSWORD}; accounts that already chose a password accept any
              password of 8 or more characters.
            </p>
            <ul style={{ listStyle: "none", margin: 0, padding: 0, display: "grid", gap: 8 }}>
              {ACCOUNTS.map((a) => (
                <li key={a.email}>
                  <button
                    type="button"
                    className="sg-acct"
                    aria-pressed={email === a.email}
                    onClick={() => pickAccount(a)}
                  >
                    <Avatar name={a.name} />
                    <span style={{ flex: 1, minWidth: 0 }}>
                      <span style={{ display: "block", fontWeight: 600 }}>{a.name}</span>
                      <span
                        className="sg-small sg-muted"
                        style={{ display: "block", overflowWrap: "anywhere" }}
                      >
                        {a.email}
                      </span>
                      <span className="sg-small sg-muted" style={{ display: "block" }}>
                        {ROLES[a.role].label} ·{" "}
                        {!a.active
                          ? "Deactivated"
                          : a.mustSet
                            ? "First sign-in pending"
                            : "Password set"}
                      </span>
                    </span>
                  </button>
                </li>
              ))}
            </ul>
          </section>
        </div>

        {/* Access row */}
        <div className="sg-grid" style={{ marginTop: 24 }}>
          <section className="sg-card" style={{ padding: 24 }} aria-labelledby="sg-clin">
            <span className="sg-pill sg-pill-solid" style={{ marginBottom: 16 }}>
              Clinician
            </span>
            <h2 className="sg-h3" id="sg-clin" style={{ marginBottom: 12 }}>
              Lands on the worklist
            </h2>
            <ul className="sg-small sg-muted" style={{ margin: 0, paddingLeft: 20 }}>
              {ROLES.clinician.can.map((c) => (
                <li key={c}>{c}</li>
              ))}
            </ul>
          </section>
          <section className="sg-card" style={{ padding: 24 }} aria-labelledby="sg-view">
            <span className="sg-pill" style={{ marginBottom: 16 }}>
              Demo viewer
            </span>
            <h2 className="sg-h3" id="sg-view" style={{ marginBottom: 12 }}>
              Lands on the odyssey replay
            </h2>
            <p className="sg-small sg-muted" style={{ margin: 0 }}>
              Sees the replay only. Worklist, case summaries, decision capture and the evaluation
              view are refused, including by direct address.
            </p>
          </section>
          <section className="sg-card" style={{ padding: 24 }} aria-labelledby="sg-sess">
            <span className="sg-pill" style={{ marginBottom: 16 }}>
              <Icons.Clock width={16} height={16} aria-hidden="true" /> Sessions
            </span>
            <h2 className="sg-h3" id="sg-sess" style={{ marginBottom: 12 }}>
              Ends when you leave
            </h2>
            <p className="sg-small sg-muted" style={{ margin: 0 }}>
              Sign out ends the session at once. After {IDLE_MINUTES} minutes without activity it
              expires on its own and you sign in again. Deactivated accounts are refused.
            </p>
          </section>
        </div>
      </main>

      {/* Footer */}
      <footer style={{ borderTop: "1px solid color-mix(in srgb,var(--brand-fg) 18%,transparent)" }}>
        <div
          className="sg-wrap"
          style={{
            paddingTop: 24,
            paddingBottom: 24,
            display: "flex",
            justifyContent: "space-between",
            gap: 16,
            flexWrap: "wrap",
          }}
        >
          <p className="sg-small sg-muted" style={{ margin: 0, maxWidth: 640 }}>
            <strong style={{ color: "var(--brand-fg)" }}>No account yet?</strong> Accounts are
            provisioned by the team, and there is no self-registration. Ask your demo operator to
            add you.
          </p>
          <p className="sg-small sg-muted" style={{ margin: 0 }}>
            All patients and records are synthetic. Not a clinical document.
          </p>
        </div>
      </footer>
    </div>
  );
}
