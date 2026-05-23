import { useState } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import { ChevronDown, ChevronRight, Factory, Settings, Video } from "lucide-react";
import { useFactories, useLines } from "../../api/cameras";
import type { Factory as FactoryType } from "../../types";

function FactoryNode({ factory, onSelectLine }: { factory: FactoryType; onSelectLine: (lineId: string) => void }) {
  const [open, setOpen] = useState(true);
  const { data: lines } = useLines(factory.id);

  return (
    <div>
      <button
        onClick={() => setOpen((o) => !o)}
        className="flex items-center gap-1 w-full px-2 py-1 rounded hover:bg-notion-hover text-sm text-notion-text transition-colors"
      >
        {open ? <ChevronDown size={12} /> : <ChevronRight size={12} />}
        <Factory size={13} className="text-notion-text-secondary" />
        <span className="truncate">{factory.name}</span>
      </button>
      {open && lines && (
        <div className="ml-4 border-l border-notion-border pl-2 mt-0.5 space-y-0.5">
          {lines.map((line) => (
            <button
              key={line.id}
              onClick={() => onSelectLine(line.id)}
              className="flex items-center gap-1.5 w-full px-2 py-1 rounded hover:bg-notion-hover text-sm text-notion-text-secondary transition-colors text-left"
            >
              <Video size={12} />
              <span className="truncate">{line.name}</span>
              <span className="ml-auto text-xs opacity-50">{line.material_type}</span>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

export default function Sidebar() {
  const { data: factories } = useFactories();
  const navigate = useNavigate();

  const handleLineSelect = (lineId: string) => {
    navigate(`/?line=${lineId}`);
  };

  return (
    <aside className="w-56 shrink-0 border-r border-notion-border bg-notion-bg flex flex-col h-full">
      <div className="px-4 py-4 border-b border-notion-border">
        <span className="text-sm font-semibold text-notion-text tracking-tight">Manufacturing QC</span>
      </div>

      <nav className="flex-1 overflow-y-auto px-2 py-3 space-y-0.5">
        <NavLink
          to="/"
          end
          className={({ isActive }) =>
            `flex items-center gap-2 px-2 py-1.5 rounded text-sm transition-colors ${
              isActive
                ? "bg-notion-hover text-notion-text font-medium"
                : "text-notion-text-secondary hover:bg-notion-hover"
            }`
          }
        >
          <Video size={14} />
          Dashboard
        </NavLink>
        <NavLink
          to="/settings"
          className={({ isActive }) =>
            `flex items-center gap-2 px-2 py-1.5 rounded text-sm transition-colors ${
              isActive
                ? "bg-notion-hover text-notion-text font-medium"
                : "text-notion-text-secondary hover:bg-notion-hover"
            }`
          }
        >
          <Settings size={14} />
          Settings
        </NavLink>

        {factories && factories.length > 0 && (
          <>
            <div className="pt-3 pb-1 px-2 text-xs font-medium text-notion-text-secondary uppercase tracking-wider">
              Factories
            </div>
            {factories.map((f) => (
              <FactoryNode key={f.id} factory={f} onSelectLine={handleLineSelect} />
            ))}
          </>
        )}
      </nav>
    </aside>
  );
}
