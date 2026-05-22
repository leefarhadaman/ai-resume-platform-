"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { Brain, LayoutDashboard, BarChart3, LogOut } from "lucide-react";
import { api } from "@/lib/api";
import { useAppStore } from "@/lib/store";

export function Navbar() {
  const router = useRouter();
  const { user, setUser } = useAppStore();

  const handleLogout = () => {
    api.logout();
    setUser(null);
    router.push("/login");
  };

  return (
    <nav className="bg-white border-b border-slate-200 px-6 py-3.5">
      <div className="max-w-6xl mx-auto flex items-center justify-between">
        <Link
          href="/dashboard"
          className="flex items-center gap-2 font-bold text-slate-900 hover:text-blue-600 transition-colors"
        >
          <Brain className="w-5 h-5 text-blue-600" />
          Resume Intelligence
        </Link>

        <div className="flex items-center gap-1">
          <Link
            href="/dashboard"
            className="flex items-center gap-1.5 px-3 py-2 text-sm text-slate-600 hover:text-slate-900 hover:bg-slate-50 rounded-lg transition-colors"
          >
            <LayoutDashboard className="w-4 h-4" />
            Dashboard
          </Link>
          <Link
            href="/analyze"
            className="flex items-center gap-1.5 px-3 py-2 text-sm text-slate-600 hover:text-slate-900 hover:bg-slate-50 rounded-lg transition-colors"
          >
            <BarChart3 className="w-4 h-4" />
            Analyze
          </Link>
        </div>

        <div className="flex items-center gap-3">
          <span className="text-sm text-slate-500">{user?.email}</span>
          <button
            onClick={handleLogout}
            className="flex items-center gap-1.5 text-sm text-slate-500 hover:text-slate-700 px-2 py-1.5 rounded-lg hover:bg-slate-50 transition-colors"
            aria-label="Sign out"
          >
            <LogOut className="w-4 h-4" />
          </button>
        </div>
      </div>
    </nav>
  );
}
