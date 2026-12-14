import { Compass } from "lucide-react";
import { Link } from "react-router";

export default function Logo({ claro = false }) {
  return (
    <Link to="/" className="flex items-center gap-2" aria-label="SIGOT, ir al inicio">
      <span className="flex size-9 items-center justify-center rounded-xl bg-teal-700 text-white shadow-sm">
        <Compass className="size-5" />
      </span>
      <span className={`text-xl font-extrabold tracking-tight ${claro ? "text-white" : "text-slate-800"}`}>
        SIGOT<span className="text-orange-500">.</span>
      </span>
    </Link>
  );
}
