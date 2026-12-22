import { NavLink, Outlet } from "react-router-dom";

export function AppLayout() {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-mark">AF</span>
          <span>Agent Fabric</span>
        </div>

        <nav className="navigation">
          <NavLink to="/" end>
            Overview
          </NavLink>
        </nav>

        <div className="sidebar-footer">
          Local development
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <span>Agent Execution Platform</span>
          <span className="environment-label">LOCAL</span>
        </header>

        <section className="page-content">
          <Outlet />
        </section>
      </main>
    </div>
  );
}
