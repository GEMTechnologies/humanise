import React from "react";

const Icons = {
  Upload: () => (
    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
    </svg>
  ),
  Paste: () => (
    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" />
    </svg>
  ),
  Sparkles: () => (
    <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
      <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
    </svg>
  ),
  Settings: () => (
    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
    </svg>
  ),
  Github: () => (
    <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 24 24">
      <path d="M12 0c-6.626 0-12 5.373-12 12 0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399 3.003-.404 1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v 3.293c0 .319.192.694.801.576 4.765-1.589 8.199-6.086 8.199-11.386 0-6.627-5.373-12-12-12z" />
    </svg>
  ),
};

interface SidebarProps {
  mode: string;
  onModeChange: (mode: string) => void;
  onPaste: () => void;
  onUpload: () => void;
  onSample: () => void;
}

export default function Sidebar({
  mode,
  onModeChange,
  onPaste,
  onUpload,
  onSample,
}: SidebarProps) {
  return (
    <aside className="w-64 bg-slate-900 text-white flex flex-col border-r border-slate-800 h-screen overflow-y-auto">
      {/* Logo Section */}
      <div className="p-6 border-b border-slate-800">
        <div className="flex items-center gap-3 mb-2">
          <div className="w-8 h-8 bg-emerald-500 rounded-lg flex items-center justify-center">
            <Icons.Sparkles />
          </div>
          <h1 className="text-lg font-bold">AI Humanizer</h1>
        </div>
        <p className="text-xs text-slate-400">Bypass AI Detection</p>
      </div>

      {/* Quick Actions */}
      <div className="p-4 space-y-2 border-b border-slate-800">
        <ActionButton icon={<Icons.Paste />} label="Paste Text" onClick={onPaste} />
        <ActionButton icon={<Icons.Upload />} label="Upload File" onClick={onUpload} />
        <ActionButton icon={<Icons.Sparkles />} label="Sample Text" onClick={onSample} />
      </div>

      {/* Mode Selector */}
      <div className="p-4 border-b border-slate-800">
        <p className="text-xs font-semibold text-slate-400 uppercase mb-3 tracking-wider">Mode</p>
        <div className="space-y-2">
          <ModeOption
            label="Basic"
            active={mode === "Basic"}
            onClick={() => onModeChange("Basic")}
            subtitle="Instant, rule-based"
          />
          <ModeOption
            label="Advanced"
            active={mode === "Advanced"}
            onClick={() => onModeChange("Advanced")}
            subtitle="AI-powered, 0% detect"
            premium
          />
        </div>
      </div>

      {/* Settings */}
      <div className="p-4 border-b border-slate-800">
        <p className="text-xs font-semibold text-slate-400 uppercase mb-3 tracking-wider">Settings</p>
        <label className="flex items-center gap-2 text-sm cursor-pointer hover:text-slate-300">
          <input type="checkbox" className="w-4 h-4 rounded" defaultChecked />
          <span>UK English</span>
        </label>
      </div>

      {/* Spacer */}
      <div className="flex-1" />

      {/* Footer Links */}
      <div className="p-4 space-y-2 border-t border-slate-800">
        <FooterLink icon={<Icons.Settings />} label="Settings" />
        <FooterLink icon={<Icons.Github />} label="GitHub" href="https://github.com" />
        <p className="text-xs text-slate-500 text-center mt-4">v1.0.0</p>
      </div>
    </aside>
  );
}

function ActionButton({
  icon,
  label,
  onClick,
}: {
  icon: React.ReactNode;
  label: string;
  onClick: () => void;
}) {
  return (
    <button
      onClick={onClick}
      className="w-full flex items-center gap-2 px-3 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-white text-sm font-medium transition-colors"
    >
      {icon}
      {label}
    </button>
  );
}

function ModeOption({
  label,
  active,
  onClick,
  subtitle,
  premium,
}: {
  label: string;
  active: boolean;
  onClick: () => void;
  subtitle: string;
  premium?: boolean;
}) {
  return (
    <button
      onClick={onClick}
      className={`w-full text-left px-3 py-2.5 rounded-lg text-sm font-medium transition-all ${
        active
          ? "bg-emerald-600 text-white"
          : "bg-slate-800 text-slate-300 hover:bg-slate-700"
      }`}
    >
      <div className="flex items-center justify-between">
        <span>{label}</span>
        {premium && <span className="text-xs opacity-75">★</span>}
      </div>
      <p className="text-xs opacity-70 mt-1">{subtitle}</p>
    </button>
  );
}

function FooterLink({
  icon,
  label,
  href,
}: {
  icon: React.ReactNode;
  label: string;
  href?: string;
}) {
  return (
    <a
      href={href}
      target="_blank"
      rel="noopener noreferrer"
      className="flex items-center gap-2 px-3 py-2 text-slate-400 hover:text-white text-sm transition-colors"
    >
      {icon}
      {label}
    </a>
  );
}
