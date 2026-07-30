import { createBrowserRouter } from "react-router-dom";
import { AppShell } from "@/app/layout/AppShell";
import { UploadPage } from "@/pages/UploadPage";
import { QueryPage } from "@/pages/QueryPage";
import { ReportsPage } from "@/pages/ReportsPage";
import { HistoryPage } from "@/pages/HistoryPage";

export const router = createBrowserRouter([
  {
    path: "/",
    element: (
      <AppShell>
        <UploadPage />
      </AppShell>
    ),
  },
  {
    path: "/query",
    element: (
      <AppShell>
        <QueryPage />
      </AppShell>
    ),
  },
  {
    path: "/reports",
    element: (
      <AppShell>
        <ReportsPage />
      </AppShell>
    ),
  },
  {
    path: "/history",
    element: (
      <AppShell>
        <HistoryPage />
      </AppShell>
    ),
  },
]);
