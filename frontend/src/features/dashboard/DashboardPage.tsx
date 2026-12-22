import { useEffect, useState } from "react";
import { apiGet } from "../../lib/api-client";

interface ApiStatus {
  service: string;
  message: string;
}

export function DashboardPage() {
  const [apiStatus, setApiStatus] = useState<ApiStatus | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;

    apiGet<ApiStatus>("/")
      .then((data) => {
        if (active) setApiStatus(data);
      })
      .catch(() => {
        if (active) setError("Backend API is unavailable.");
      });

    return () => {
      active = false;
    };
  }, []);

  return (
    <div className="dashboard">
      <div className="page-heading">
        <div>
          <p className="eyebrow">PLATFORM</p>
          <h1>Overview</h1>
          <p className="subtitle">
            Welcome to your Agent Fabric workspace.
          </p>
        </div>
      </div>

      <div className="status-card">
        <div>
          <h2>Backend connectivity</h2>
          <p>
            {apiStatus
              ? `${apiStatus.service} is responding.`
              : error ?? "Checking backend connection..."}
          </p>
        </div>

        <span className={`status-indicator ${apiStatus ? "online" : error ? "offline" : "checking"}`}>
          {apiStatus ? "Connected" : error ? "Unavailable" : "Checking"}
        </span>
      </div>

      <div className="welcome-card">
        <p className="eyebrow">GETTING STARTED</p>
        <h2>Your agent platform starts here.</h2>
        <p>
          Agent Fabric provides a foundation for building, executing,
          governing and observing AI agents and workflows.
        </p>
      </div>
    </div>
  );
}
