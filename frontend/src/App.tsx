import { createElement, useEffect, useState } from "react";
import { NavLink, Navigate, Outlet, Route, Routes, useLocation, useParams } from "react-router-dom";

import { api } from "@/api/client";
import { clearSessionToken } from "@/lib/api";

import SignIn from "@/screens/SignIn";
import Worklist from "@/screens/Worklist";
import CaseSummary from "@/screens/CaseSummary";
import PatientPortal from "@/screens/PatientPortal";
import * as PortalModule from "@/screens/PatientPortal";
import OdysseyReplay from "@/screens/OdysseyReplay";
import DemoConsole from "@/screens/DemoConsole";
import VisitPrep from "@/screens/VisitPrep";

const navLinkClass = ({ isActive }: { isActive: boolean }) =>
  [
    "block rounded-[var(--brand-radius)] px-3 py-2 text-sm font-medium transition-colors",
    isActive ? "bg-[var(--brand-hover)] text-[var(--brand-fg)]" : "text-[var(--brand-fg-muted)]",
  ].join(" ");

// The screens behind sign-in render inside the side menu. Login and the other
// screens shown before sign-in render on their own, with no menu around them.
function isViewer(role: string) {
  return role.toLowerCase().includes("viewer");
}

function Shell() {
  const location = useLocation();
  const [role, setRole] = useState<string | null>(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    let live = true;
    api
      .GET("/api/auth/me")
      .then(({ data }) => {
        if (!live) return;
        if (data) setRole(data.role);
        else setFailed(true);
      })
      .catch(() => live && setFailed(true));
    return () => {
      live = false;
    };
    // Checked again on every move to another screen, so an ended or expired session
    // returns the user to sign-in on their next action.
  }, [location.pathname]);

  async function signOut() {
    try {
      await api.POST("/api/auth/logout");
    } catch {
      // The local session is cleared either way.
    }
    clearSessionToken();
    setFailed(true);
  }

  if (failed) {
    clearSessionToken();
    return <Navigate to="/sign-in" replace />;
  }
  if (role === null) return <p className="p-6 text-sm">{"Loading…"}</p>;

  const viewer = isViewer(role);
  // A demo viewer reaches the odyssey replay only; every other view is refused,
  // by menu and by direct address, before its screen (and its data) is rendered.
  if (viewer && !location.pathname.startsWith("/odyssey-replay")) {
    return <Navigate to="/odyssey-replay" replace />;
  }

  return (
    <div className="flex min-h-screen">
      <aside
        className="w-56 shrink-0 border-r p-4"
        style={{
          backgroundColor: "var(--brand-surface)",
          borderColor: "var(--brand-border)",
        }}
      >
        <p
          className="mb-4 px-3 text-sm font-semibold"
          style={{ fontFamily: "var(--brand-font-heading)" }}
        >
          {"DiagnosAI"}
        </p>
        <nav className="flex flex-col gap-1">
          {!viewer && (
            <>
              <NavLink to="/worklist" className={navLinkClass}>
                {"Worklist"}
              </NavLink>
              <NavLink to="/case-summary" className={navLinkClass}>
                {"Case summary"}
              </NavLink>
              <NavLink to="/patient-portal" className={navLinkClass}>
                {"My health story"}
              </NavLink>
            </>
          )}
          <NavLink to="/odyssey-replay" className={navLinkClass}>
            {"Odyssey replay"}
          </NavLink>
          {!viewer && (
            <NavLink to="/demo-console" className={navLinkClass}>
              {"Demo console"}
            </NavLink>
          )}
        </nav>
        <button
          type="button"
          onClick={signOut}
          className="mt-4 block w-full rounded-[var(--brand-radius)] px-3 py-2 text-left text-sm font-medium text-[var(--brand-fg-muted)]"
        >
          {"Sign out"}
        </button>
      </aside>
      <main className="flex-1 overflow-auto">
        <Outlet />
      </main>
    </div>
  );
}

// Read from the module only when the invite route renders, so the other routes
// never depend on this export.
function InvitePortalRoute() {
  return createElement(PortalModule.InvitePortal);
}

function VisitPrepRoute() {
  const { token } = useParams();
  return <VisitPrep token={token ?? ""} />;
}

export default function App() {
  return (
    <Routes>
      <Route path="/sign-in" element={<SignIn />} />
      <Route path="/portal/:token" element={<InvitePortalRoute />} />
      <Route path="/portal/:token/visit-prep" element={<VisitPrepRoute />} />
      <Route element={<Shell />}>
        <Route path="/worklist" element={<Worklist />} />
        <Route path="/case-summary" element={<CaseSummary />} />
        <Route path="/case-summary/:patientId" element={<CaseSummary key="by-id" />} />
        <Route path="/patient-portal" element={<PatientPortal />} />
        <Route path="/odyssey-replay" element={<OdysseyReplay />} />
        <Route path="/demo-console" element={<DemoConsole />} />
      </Route>
      <Route path="*" element={<Navigate to="/sign-in" replace />} />
    </Routes>
  );
}
