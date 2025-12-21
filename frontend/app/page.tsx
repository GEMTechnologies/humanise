"use client";

import { useState } from "react";

// Simple Icon Components to avoid dependencies
const Icons = {
  History: () => <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>,
  Stats: () => <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 002 2h2a2 2 0 002-2z" /></svg>,
  Tone: () => <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14.828 14.828a4 4 0 01-5.656 0M9 10h.01M15 10h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>,
  Settings: () => <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" /><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" /></svg>,
  Delete: () => <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" /></svg>,
  Copy: () => <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" /></svg>,
  Diamond: () => <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20"><path d="M10 2l6 4-2 12-4 2-4-2-2-12 6-4z" /></svg>,
};

export default function Home() {
  const [input, setInput] = useState("");
  const [variants, setVariants] = useState({ variant1: "", variant2: "", variant3: "" });
  const [loading, setLoading] = useState({ v1: false, v2: false, v3: false });
  const [mode, setMode] = useState("Basic");

  const handleHumanize = async () => {
    if (!input.trim()) return;

    // Reset variants
    setVariants({ variant1: "", variant2: "", variant3: "" });

    if (mode === "Advanced") {
      // Generate 3 variants SEQUENTIALLY (one after another)
      // This way user sees results as they come in, not all at once
      console.log("🚀 Starting SEQUENTIAL generation of 3 variants in Advanced mode");

      // Variant 1
      console.log("📤 Generating Variant 1...");
      setLoading({ v1: true, v2: false, v3: false });
      try {
        const res1 = await fetch("http://localhost:8000/api/humanize", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ text: input, mode: mode }),
        });
        const data1 = await res1.json();
        console.log("✅ Variant 1 complete:", data1.humanized_text?.substring(0, 50));
        setVariants(prev => ({ ...prev, variant1: data1.humanized_text }));
        setLoading(prev => ({ ...prev, v1: false }));
      } catch (err) {
        console.error("❌ Variant 1 error:", err);
        setVariants(prev => ({ ...prev, variant1: "[Error] Failed to generate" }));
        setLoading(prev => ({ ...prev, v1: false }));
      }

      // Variant 2
      console.log("📤 Generating Variant 2...");
      setLoading(prev => ({ ...prev, v2: true }));
      try {
        const res2 = await fetch("http://localhost:8000/api/humanize", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ text: input, mode: mode }),
        });
        const data2 = await res2.json();
        console.log("✅ Variant 2 complete:", data2.humanized_text?.substring(0, 50));
        setVariants(prev => ({ ...prev, variant2: data2.humanized_text }));
        setLoading(prev => ({ ...prev, v2: false }));
      } catch (err) {
        console.error("❌ Variant 2 error:", err);
        setVariants(prev => ({ ...prev, variant2: "[Error] Failed to generate" }));
        setLoading(prev => ({ ...prev, v2: false }));
      }

      // Variant 3
      console.log("📤 Generating Variant 3...");
      setLoading(prev => ({ ...prev, v3: true }));
      try {
        const res3 = await fetch("http://localhost:8000/api/humanize", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ text: input, mode: mode }),
        });
        const data3 = await res3.json();
        console.log("✅ Variant 3 complete:", data3.humanized_text?.substring(0, 50));
        setVariants(prev => ({ ...prev, variant3: data3.humanized_text }));
        setLoading(prev => ({ ...prev, v3: false }));
      } catch (err) {
        console.error("❌ Variant 3 error:", err);
        setVariants(prev => ({ ...prev, variant3: "[Error] Failed to generate" }));
        setLoading(prev => ({ ...prev, v3: false }));
      }

      console.log("🎉 All 3 variants complete!");

    } else {
      // Basic mode: single call
      setLoading({ v1: true, v2: false, v3: false });
      try {
        const res = await fetch("http://localhost:8000/api/humanize", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ text: input, mode: mode }),
        });
        const data = await res.json();
        setVariants({ variant1: data.humanized_text, variant2: "", variant3: "" });
      } catch (error) {
        setVariants({ variant1: "Error connecting to server.", variant2: "", variant3: "" });
      } finally {
        setLoading({ v1: false, v2: false, v3: false });
      }
    }
  };

  const copyToClipboard = (text: string) => {
    if (text) navigator.clipboard.writeText(text);
  };

  const isAnyLoading = loading.v1 || loading.v2 || loading.v3;

  return (
    <div className="min-h-screen bg-[#F9F9F9] text-gray-800 font-sans flex flex-col">
      {/* Navbar */}
      <nav className="h-16 bg-white border-b border-gray-200 flex items-center justify-between px-4 md:px-6 shadow-sm z-50">
        <div className="flex items-center gap-4">
          {/* Logo Placeholder */}
          <div className="flex items-center gap-2 font-bold text-xl text-emerald-600">
            <div className="w-8 h-8 bg-emerald-100 rounded-lg flex items-center justify-center">
              <Icons.Tone />
            </div>
            QuillBot
          </div>
        </div>
        <div className="flex items-center gap-4">
          <button className="px-5 py-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-full font-semibold text-sm transition-colors shadow-sm flex items-center gap-2">
            <Icons.Diamond />
            Upgrade to Premium
          </button>
          <div className="w-8 h-8 rounded-full bg-gray-200 flex items-center justify-center text-gray-500">
            <span className="text-xs font-bold">U</span>
          </div>
        </div>
      </nav>

      {/* Main Content Area */}
      <div className="flex-1 flex overflow-hidden">

        {/* Right Sidebar (Navigation) - Mimicking layout */}
        <aside className="w-16 bg-white border-l border-gray-200 hidden lg:flex flex-col items-center py-6 gap-8 absolute right-0 top-16 bottom-0 z-40">
          <SidebarItem icon={<Icons.History />} label="History" />
          <SidebarItem icon={<Icons.Stats />} label="Statistics" />
          <SidebarItem icon={<Icons.Tone />} label="Tone" />
          <div className="flex-1" />
          <SidebarItem icon={<Icons.Settings />} label="Settings" />
        </aside>

        {/* Central Workspace */}
        <div className="flex-1 flex flex-col items-center p-4 md:p-8 lg:pr-24 overflow-y-auto w-full">

          <div className="text-center mb-8 space-y-2">
            <h1 className="text-3xl font-bold text-gray-800">Humanize AI text instantly with AI Humanizer</h1>
            <p className="text-gray-500 text-sm md:text-base">
              Paste or type any text, whether human or AI-generated, to make it sound more authentic and natural.
            </p>
          </div>

          {/* The "Card" */}
          <div className="w-full max-w-6xl bg-white rounded-2xl shadow-sm border border-gray-200 flex flex-col h-[70vh] min-h-[500px]">

            {/* Languages Bar */}
            <div className="px-6 py-3 border-b border-gray-100 flex items-center gap-6 text-sm font-medium text-gray-500">
              <span className="text-emerald-600 border-b-2 border-emerald-600 pb-3 -mb-3.5 cursor-pointer">English (UK)</span>
              <span className="hover:text-gray-800 cursor-pointer">French</span>
              <span className="hover:text-gray-800 cursor-pointer">Spanish</span>
              <span className="hover:text-gray-800 cursor-pointer">German</span>
              <span className="hover:text-gray-800 cursor-pointer">All ▾</span>
            </div>

            {/* Modes Bar */}
            <div className="px-6 py-3 border-b border-gray-200 flex items-center gap-6 bg-[#FCFCFC]">
              <span className="text-sm font-bold text-gray-400 uppercase tracking-wide mr-2">Modes:</span>
              <ModeButton label="Basic" active={mode === "Basic"} onClick={() => setMode("Basic")} />
              <ModeButton label="Advanced" active={mode === "Advanced"} onClick={() => setMode("Advanced")} isPremium />
            </div>

            {/* Editors Split View - 1 Input + 3 Outputs */}
            <div className="flex-1 flex flex-col md:flex-row divide-y md:divide-y-0 md:divide-x divide-gray-200 relative overflow-hidden">

              {/* Left Input - 30% width */}
              <div className="md:w-[30%] relative flex flex-col group">
                <textarea
                  className="flex-1 w-full p-4 text-base text-gray-700 bg-white placeholder-gray-300 resize-none focus:outline-none"
                  placeholder="Paste text to humanize..."
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  spellCheck={false}
                />
                {input && (
                  <button onClick={() => setInput("")} className="absolute top-2 right-2 text-gray-400 hover:text-red-500 p-1">
                    <Icons.Delete />
                  </button>
                )}

                {/* Bottom Left Tools */}
                <div className="h-12 border-t border-gray-100 flex items-center px-3 justify-between bg-white text-xs font-medium text-gray-500">
                  <div className="flex items-center gap-1">
                    <ToolPill label="% Human" color="green" />
                  </div>
                </div>
              </div>

              {/* Right Side - 3 Variant Columns */}
              <div className="flex-1 flex divide-x divide-gray-200 relative">

                {/* Variant 1 */}
                <div className="flex-1 relative flex flex-col bg-[#FDFDFD]">
                  <div className="h-8 bg-gray-50 border-b border-gray-200 flex items-center justify-center">
                    <span className="text-xs font-semibold text-gray-600">Variant 1</span>
                  </div>
                  <textarea
                    className="flex-1 w-full p-4 text-sm text-gray-700 bg-transparent resize-none focus:outline-none"
                    placeholder="Humanized output will appear here..."
                    value={variants.variant1}
                    readOnly
                  />
                  {loading.v1 && (
                    <div className="absolute inset-0 top-8 bg-white/80 flex flex-col items-center justify-center">
                      <div className="animate-spin rounded-full h-12 w-12 border-b-4 border-emerald-600 mb-3"></div>
                      <p className="text-sm text-gray-600 font-medium">Processing with Enhanced 4-Pass Engine (0% AI)...</p>
                      <p className="text-xs text-gray-400 mt-1">Estimated time: 20-60 seconds</p>
                    </div>
                  )}
                  {variants.variant1 && (
                    <button onClick={() => copyToClipboard(variants.variant1)} className="absolute top-10 right-2 text-gray-400 hover:text-emerald-600 p-1">
                      <Icons.Copy />
                    </button>
                  )}
                  <div className="h-12 border-t border-gray-100 flex items-center px-3 bg-white"></div>
                </div>

                {/* Variant 2 */}
                <div className="flex-1 relative flex flex-col bg-[#FAFAFA]">
                  <div className="h-8 bg-gray-50 border-b border-gray-200 flex items-center justify-center">
                    <span className="text-xs font-semibold text-gray-600">Variant 2</span>
                  </div>
                  <textarea
                    className="flex-1 w-full p-4 text-sm text-gray-700 bg-transparent resize-none focus:outline-none"
                    placeholder={loading.v1 ? "Waiting for Variant 1..." : "Will generate after Variant 1..."}
                    value={variants.variant2}
                    readOnly
                  />
                  {loading.v2 && (
                    <div className="absolute inset-0 top-8 bg-white/80 flex items-center justify-center">
                      <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-emerald-600"></div>
                    </div>
                  )}
                  {variants.variant2 && (
                    <button onClick={() => copyToClipboard(variants.variant2)} className="absolute top-10 right-2 text-gray-400 hover:text-emerald-600 p-1">
                      <Icons.Copy />
                    </button>
                  )}
                  <div className="h-12 border-t border-gray-100 flex items-center px-3 bg-white"></div>
                </div>

                {/* Variant 3 */}
                <div className="flex-1 relative flex flex-col bg-[#FDFDFD]">
                  <div className="h-8 bg-gray-50 border-b border-gray-200 flex items-center justify-center">
                    <span className="text-xs font-semibold text-gray-600">Variant 3</span>
                  </div>
                  <textarea
                    className="flex-1 w-full p-4 text-sm text-gray-700 bg-transparent resize-none focus:outline-none"
                    placeholder={loading.v1 || loading.v2 ? "Waiting for previous variants..." : "Will generate after Variant 2..."}
                    value={variants.variant3}
                    readOnly
                  />
                  {loading.v3 && (
                    <div className="absolute inset-0 top-8 bg-white/80 flex items-center justify-center">
                      <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-emerald-600"></div>
                    </div>
                  )}
                  {variants.variant3 && (
                    <button onClick={() => copyToClipboard(variants.variant3)} className="absolute top-10 right-2 text-gray-400 hover:text-emerald-600 p-1">
                      <Icons.Copy />
                    </button>
                  )}
                  <div className="h-12 border-t border-gray-100 flex items-center px-3 bg-white"></div>
                </div>

              </div>
            </div>
          </div>

          {/* Main Action Bar (Floating Center Bottom of Card) */}
          <div className="absolute bottom-6 left-1/2 -translate-x-1/2 flex items-center justify-center gap-4 z-30">
            <button
              onClick={handleHumanize}
              disabled={isAnyLoading || !input}
              className="px-8 py-3 bg-emerald-600 hover:bg-emerald-700 disabled:bg-gray-300 disabled:text-gray-500 text-white font-bold rounded-full shadow-lg hover:shadow-emerald-500/25 transition-all active:scale-95 text-sm uppercase tracking-wide"
            >
              {isAnyLoading ? "Processing..." : "Re-humanize"}
            </button>
          </div>


          {/* Disclaimer */}
          <p className="mt-4 text-xs text-gray-400 flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-red-400"></span>
            Changed Words
            <span className="w-2 h-2 rounded-full bg-yellow-400 ml-2"></span>
            Structural Changes
            <span className="w-2 h-2 rounded-full bg-blue-400 ml-2"></span>
            Longest Unchanged Words
          </p>

        </div>
      </div>
    </div>
  );
}

// Sub-components for cleaner code
function SidebarItem({ icon, label }: { icon: any, label: string }) {
  return (
    <div className="flex flex-col items-center gap-1 group cursor-pointer">
      <div className="p-3 text-gray-400 group-hover:text-emerald-600 group-hover:bg-emerald-50 rounded-xl transition-colors">
        {icon}
      </div>
      <span className="text-[10px] font-medium text-gray-400 group-hover:text-emerald-600">{label}</span>
    </div>
  )
}

function ModeButton({ label, active, onClick, isPremium = false }: { label: string, active: boolean, onClick: any, isPremium?: boolean }) {
  return (
    <button
      onClick={onClick}
      className={`relative px-1 py-2 text-sm font-medium transition-colors ${active ? "text-emerald-600" : "text-gray-500 hover:text-gray-800"}`}
    >
      {label}
      {active && <div className="absolute bottom-0 left-0 right-0 h-0.5 bg-emerald-600 rounded-full" />}
      {isPremium && <span className="ml-1 text-[10px] text-orange-500 align-top">★</span>}
    </button>
  )
}

function ToolPill({ label, color }: { label: string, color: string }) {
  return (
    <div className="flex items-center gap-1 px-2 py-1 rounded bg-gray-50 border border-gray-100 cursor-pointer hover:border-emerald-200">
      <div className={`w-3 h-3 rounded-full ${color === 'green' ? 'bg-emerald-500' : color === 'yellow' ? 'bg-amber-400' : 'bg-orange-400'}`} /> // Mock pie chart
      <span>{label}</span>
    </div>
  )
}
