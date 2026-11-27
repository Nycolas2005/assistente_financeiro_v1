import { Moon, Sun, WalletCards } from "lucide-react";
import { Link, NavLink, Outlet } from "react-router-dom";

const navigation = [
  { label: "Dashboard", to: "/dashboard", icon: "⌂" },
  { label: "Accounts", to: "/accounts", icon: "▣" },
  { label: "Transactions", to: "/transactions", icon: "↕" },
  { label: "Reports", to: "/reports", icon: "◒" },
];

type AppLayoutProps = { theme: "light" | "dark"; onToggleTheme: () => void };

export function AppLayout({ theme, onToggleTheme }: AppLayoutProps) {
  return (
    <div className="min-h-screen bg-surface text-ink">
      <aside className="fixed inset-y-0 left-0 hidden w-64 border-r border-border bg-elevated px-5 py-6 lg:block">
        <Brand />
        <nav className="mt-10 space-y-1" aria-label="Main navigation">
          {navigation.map((item) => (
            <NavigationItem key={item.to} {...item} />
          ))}
          <NavigationItem label="Settings" to="/settings" icon="⚙" />
        </nav>
        <ThemeButton theme={theme} onToggleTheme={onToggleTheme} />
      </aside>

      <div className="lg:pl-64">
        <header className="sticky top-0 z-10 border-b border-border bg-surface/95 px-4 py-4 backdrop-blur sm:px-8 lg:hidden">
          <Brand />
        </header>
        <main className="mx-auto min-h-screen max-w-7xl px-4 pb-28 pt-8 sm:px-8 lg:px-10 lg:pb-10 lg:pt-10">
          <Outlet />
        </main>
      </div>

      <nav
        className="fixed inset-x-0 bottom-0 z-20 flex border-t border-border bg-elevated/95 px-2 pb-[env(safe-area-inset-bottom)] pt-2 backdrop-blur lg:hidden"
        aria-label="Mobile navigation"
      >
        {navigation.map((item) => (
          <NavigationItem key={item.to} {...item} mobile />
        ))}
        <NavigationItem label="Settings" to="/settings" icon="⚙" mobile />
      </nav>
    </div>
  );
}

function Brand() {
  return (
    <Link to="/dashboard" className="flex items-center gap-3 font-semibold tracking-tight">
      <WalletCards className="text-accent" aria-hidden="true" />
      <span>Personal Finance</span>
    </Link>
  );
}

function NavigationItem({
  label,
  to,
  icon,
  mobile = false,
}: {
  label: string;
  to: string;
  icon: string;
  mobile?: boolean;
}) {
  return (
    <NavLink
      to={to}
      className={({ isActive }) =>
        `flex ${mobile ? "min-w-0 flex-1 flex-col items-center gap-1 py-2 text-[10px]" : "items-center gap-3 rounded-lg px-3 py-3 text-sm"} ${isActive ? "bg-accent/10 font-medium text-accent" : "text-muted hover:bg-surface hover:text-ink"}`
      }
    >
      <span className={mobile ? "text-lg leading-none" : "text-base"} aria-hidden="true">
        {icon}
      </span>
      <span>{label}</span>
    </NavLink>
  );
}

function ThemeButton({ theme, onToggleTheme }: AppLayoutProps) {
  const Icon = theme === "dark" ? Sun : Moon;
  return (
    <button
      type="button"
      onClick={onToggleTheme}
      className="mt-8 flex items-center gap-3 px-3 py-3 text-sm text-muted hover:text-ink"
    >
      <Icon size={17} aria-hidden="true" />
      {theme === "dark" ? "Light theme" : "Dark theme"}
    </button>
  );
}
