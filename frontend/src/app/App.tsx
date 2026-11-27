import { useEffect, useState } from "react";
import { Navigate, Outlet } from "react-router-dom";

import { AppLayout } from "../components/AppLayout";

export function App() {
  const [theme, setTheme] = useState<"light" | "dark">(() => {
    const storedTheme = localStorage.getItem("theme");
    return storedTheme === "light" ? "light" : "dark";
  });

  useEffect(() => {
    document.documentElement.classList.toggle("dark", theme === "dark");
    localStorage.setItem("theme", theme);
  }, [theme]);

  return (
    <AppLayout theme={theme} onToggleTheme={() => setTheme(theme === "dark" ? "light" : "dark")} />
  );
}

export function RootRedirect() {
  return <Navigate to="/dashboard" replace />;
}

export function PageOutlet() {
  return <Outlet />;
}
