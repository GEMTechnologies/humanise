"use client";

import { useState } from "react";
import Sidebar from "@/components/Sidebar";

// Icon Components
const Icons = {
  Copy: () => <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" /></svg>,
  Check: () => <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" /></svg>,
  Trash: () => <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" /></svg>,
  Loader: () => <svg className="w-5 h-5 animate-spin" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 2v20m10-10H2" /></svg>,
};

export default function Home() {
  const [input, setInput] = useState("");
  const [variants, setVariants] = useState({ variant1: "", variant2: "", variant3: "" });
  const [loading, setLoading] = useState({ v1: false, v2: false, v3: false });
  const [mode, setMode] = useState("Basic");
  const [tone, setTone] = useState("neutral");
  const [academic, setAcademic] = useState(false);
  const [copied, setCopied] = useState<"v1" | "v2" | "v3" | null>(null);

  const handleHumanize = async () => {
    if (!input.trim()) return;

    // 🔍 DIAGNOSTIC: Log what we're about to send
    console.log("=".repeat(60));
    console.log("🔍 DIAGNOSTIC: handleHumanize called");
    console.log("📝 Input text length:", input.length);
    console.log("📝 Input text (first 100 chars):", input.substring(0, 100));
    console.log("📝 Input text (last 100 chars):", input.substring(Math.max(0, input.length - 100)));
    console.log("⚙️ Mode:", mode);
    console.log("🎨 Tone:", tone);
    console.log("🎓 Academic:", academic);
    console.log("=".repeat(60));

    // Reset variants
    setVariants({ variant1: "", variant2: "", variant3: "" });

    if (mode === "Advanced") {
      // Generate 3 variants - STREAM results as they complete (don't wait for all 3)
      console.log("🚀 Starting streaming generation of 3 variants in Advanced mode");

      // Set all loading states to true
      setLoading({ v1: true, v2: true, v3: true });

      try {
        // Create 3 fetch promises with DIFFERENT TONES for variety
        // v1: Strict Copy Edit (Safest) | v2: Structural (Low AI Detection) | v3: Flow (Balanced)
        const tones = academic ? ["academic_v1", "academic_v2", "academic_v3"] : ["academic", "professional", "casual"];

        // Function to fetch and update ONE variant
        const fetchVariant = async (variant: "v1" | "v2" | "v3", toneIndex: number) => {
          const payload = { text: input, mode: mode, tone: tones[toneIndex], academic: academic };
          console.log(`📤 Fetching variant ${variant}...`);

          try {
            const res = await fetch("http://localhost:8000/api/humanize", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify(payload),
            });
            const data = await res.json();

            // Update this specific variant as soon as it arrives
            setVariants(prev => ({
              ...prev,
              [variant === "v1" ? "variant1" : variant === "v2" ? "variant2" : "variant3"]: data.humanized_text || "[Error]"
            }));

            // Mark this variant as done loading
            setLoading(prev => ({
              ...prev,
              [variant]: false
            }));

            console.log(`✅ Variant ${variant} received`);
          } catch (err) {
            console.error(`❌ Error fetching ${variant}:`, err);
            setVariants(prev => ({
              ...prev,
              [variant === "v1" ? "variant1" : variant === "v2" ? "variant2" : "variant3"]: "[Error]"
            }));
            setLoading(prev => ({
              ...prev,
              [variant]: false
            }));
          }
        };

        // Start all 3 requests in parallel, but update UI as each completes
        Promise.all([
          fetchVariant("v1", 0),
          fetchVariant("v2", 1),
          fetchVariant("v3", 2)
        ]).then(() => {
          console.log("🎉 All 3 variants complete!");
        });

      } catch (err) {
        console.error("❌ Error:", err);
        setVariants({
          variant1: "[Error]",
          variant2: "[Error]",
          variant3: "[Error]"
        });
        setLoading({ v1: false, v2: false, v3: false });
      }

    } else {
      // Basic mode: single call
      setLoading({ v1: true, v2: false, v3: false });
      try {
        // 🔍 DIAGNOSTIC: Log the exact payload being sent
        const payload = { text: input, mode: mode, tone: tone, academic: academic };
        console.log("📤 Sending payload (first 100 chars of text):", payload.text.substring(0, 100));

        const res = await fetch("http://localhost:8000/api/humanize", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const data = await res.json();
        setVariants({ variant1: data.humanized_text, variant2: "", variant3: "" });
      } catch (error) {
        console.error("❌ Error in Basic mode:", error);
        setVariants({ variant1: "Error connecting to server.", variant2: "", variant3: "" });
      } finally {
        setLoading({ v1: false, v2: false, v3: false });
      }
    }
  };

  const copyToClipboard = (text: string, variant: "v1" | "v2" | "v3") => {
    if (text) {
      navigator.clipboard.writeText(text);
      setCopied(variant);
      setTimeout(() => setCopied(null), 2000);
    }
  };

  const isAnyLoading = loading.v1 || loading.v2 || loading.v3;

  return (
    <div className="flex h-screen bg-gray-50">
      {/* Sidebar */}
      <Sidebar
        mode={mode}
        onModeChange={setMode}
        onPaste={async () => {
          try {
            console.log("🔍 DIAGNOSTIC: Paste button clicked");
            const text = await navigator.clipboard.readText();
            console.log("📋 Clipboard content length:", text.length);
            console.log("📋 Clipboard content (first 100 chars):", text.substring(0, 100));
            setInput(text);
            console.log("✅ Input state updated with clipboard content");
          } catch (error) {
            console.error("❌ Failed to read clipboard:", error);
            alert("Failed to read clipboard. Please paste manually using Ctrl+V");
          }
        }}
        onUpload={() => alert("Upload feature coming soon")}
        onSample={() => {
          const sampleText = "Furthermore, this demonstrates the importance of comprehensive analysis. Additionally, the methodology employed shows significant results.";
          console.log("🔍 DIAGNOSTIC: Sample button clicked");
          console.log("📝 Setting sample text:", sampleText);
          setInput(sampleText);
        }}
      />

      {/* Main Content */}
      <main className="flex-1 flex flex-col overflow-hidden">
        {/* Header */}
        <header className="h-auto bg-white border-b border-gray-200 flex flex-col px-6 py-3 shadow-sm">
          <div className="flex items-center justify-between mb-2">
            <h2 className="text-lg font-semibold text-gray-800">Text Humanizer</h2>
            <div className="flex items-center gap-2">
              <label className="flex items-center gap-2 cursor-pointer">
                <input
                  type="checkbox"
                  checked={academic}
                  onChange={(e) => setAcademic(e.target.checked)}
                  className="w-4 h-4 rounded border-gray-300 text-emerald-600"
                />
                <span className="text-xs font-medium text-gray-700">🎓 Thesis Mode (0% AI)</span>
              </label>
              <span className="text-xs px-2 py-1 bg-emerald-100 text-emerald-700 rounded-full font-medium">Ready</span>
            </div>
          </div>
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2">
              <label className="text-sm font-medium text-gray-700">Tone:</label>
              <select
                value={tone}
                disabled={academic}
                onChange={(e) => setTone(e.target.value)}
                className={`text-sm px-3 py-1 rounded border border-gray-300 bg-white hover:border-gray-400 focus:outline-none focus:ring-2 focus:ring-emerald-500 ${academic ? "opacity-50 cursor-not-allowed" : ""
                  }`}
              >
                <option value="academic">Academic</option>
                <option value="professional">Professional</option>
                <option value="casual">Casual</option>
                <option value="neutral">Neutral</option>
              </select>
            </div>
            {academic && (
              <span className="text-xs bg-blue-100 text-blue-700 px-2 py-1 rounded font-medium">
                Using thesis-appropriate settings
              </span>
            )}
          </div>
        </header>

        {/* Editor Area */}
        <div className="flex-1 flex gap-4 p-4 overflow-hidden">
          {/* Input Column */}
          <div className="w-1/3 flex flex-col bg-white rounded-lg border border-gray-200 shadow-sm overflow-hidden">
            <div className="px-4 py-3 border-b border-gray-200 bg-gray-50">
              <p className="text-sm font-semibold text-gray-700">Input Text</p>
              <p className="text-xs text-gray-500 mt-1">{input.length} characters</p>
            </div>
            <textarea
              className="flex-1 p-4 text-sm text-gray-700 resize-none focus:outline-none"
              placeholder="Paste or type AI-generated text here..."
              value={input}
              onChange={(e) => {
                console.log("🔍 DIAGNOSTIC: Textarea onChange triggered");
                console.log("📝 New value length:", e.target.value.length);
                console.log("📝 New value (first 50 chars):", e.target.value.substring(0, 50));
                setInput(e.target.value);
              }}
              spellCheck={false}
            />
            <div className="h-12 px-4 border-t border-gray-200 bg-gray-50 flex items-center justify-end gap-2">
              <button
                onClick={() => setInput("")}
                className="text-xs px-3 py-1 rounded text-gray-600 hover:bg-gray-200 transition-colors"
              >
                Clear
              </button>
            </div>
          </div>

          {/* Results Column */}
          <div className="flex-1 flex flex-col gap-4 overflow-hidden">
            {/* Variant Tabs */}
            <div className="flex gap-2 border-b border-gray-200">
              {[1, 2, 3].map((num) => (
                <button
                  key={num}
                  className="px-4 py-2 text-sm font-medium border-b-2 transition-colors"
                  style={{
                    borderColor: true ? "#10b981" : "transparent",
                    color: true ? "#1f2937" : "#9ca3af",
                  }}
                >
                  Variant {num}
                  {[loading.v1, loading.v2, loading.v3][num - 1] && (
                    <Icons.Loader />
                  )}
                </button>
              ))}
            </div>

            {/* Results Grid */}
            <div className="flex-1 flex gap-3 overflow-hidden">
              <ResultCard
                variant="v1"
                title="Variant 1"
                text={variants.variant1}
                loading={loading.v1}
                copied={copied === "v1"}
                onCopy={() => copyToClipboard(variants.variant1, "v1")}
              />
              <ResultCard
                variant="v2"
                title="Variant 2"
                text={variants.variant2}
                loading={loading.v2}
                copied={copied === "v2"}
                onCopy={() => copyToClipboard(variants.variant2, "v2")}
              />
              <ResultCard
                variant="v3"
                title="Variant 3"
                text={variants.variant3}
                loading={loading.v3}
                copied={copied === "v3"}
                onCopy={() => copyToClipboard(variants.variant3, "v3")}
              />
            </div>
          </div>
        </div>

        {/* Action Bar */}
        <div className="h-16 bg-white border-t border-gray-200 flex items-center justify-center gap-4 px-6">
          <button
            onClick={handleHumanize}
            disabled={isAnyLoading || !input}
            className="px-6 py-2 bg-emerald-600 hover:bg-emerald-700 disabled:bg-gray-300 disabled:cursor-not-allowed text-white font-semibold rounded-lg shadow-sm transition-all text-sm"
          >
            {isAnyLoading ? "Processing..." : "Humanize"}
          </button>
          <span className="text-xs text-gray-500">
            {mode === "Advanced" && "3 AI-generated variants • ~30-60s"}
            {mode === "Basic" && "Instant rule-based rewrite"}
          </span>
        </div>
      </main>
    </div>
  );
}

function ResultCard({
  variant,
  title,
  text,
  loading,
  copied,
  onCopy,
}: {
  variant: string;
  title: string;
  text: string;
  loading: boolean;
  copied: boolean;
  onCopy: () => void;
}) {
  const [showDetectors, setShowDetectors] = useState(false);

  const testOnDetector = async (detector: string, url: string) => {
    if (!text) return;
    // Copy text to clipboard
    await navigator.clipboard.writeText(text);
    // Open detector in new tab
    window.open(url, '_blank');
    setShowDetectors(false);
  };

  const detectors = [
    { name: 'GPTZero', url: 'https://gptzero.me/' },
    { name: 'ZeroGPT', url: 'https://www.zerogpt.com/' },
    { name: 'Originality', url: 'https://originality.ai/ai-checker' },
  ];

  return (
    <div className="flex-1 relative flex flex-col bg-white rounded-lg border border-gray-200 shadow-sm overflow-hidden">
      <div className="px-4 py-3 border-b border-gray-200 bg-gray-50 flex items-center justify-between">
        <p className="text-sm font-semibold text-gray-700">{title}</p>
        <div className="flex items-center gap-2 relative">
          <div className="relative">
            <button
              onClick={() => setShowDetectors(!showDetectors)}
              disabled={!text}
              className="px-2 py-1 text-xs bg-blue-50 text-blue-600 hover:bg-blue-100 disabled:opacity-50 disabled:cursor-not-allowed rounded transition-colors"
              title="Test on AI detectors"
            >
              🔍 Test AI ▼
            </button>
            {showDetectors && text && (
              <div className="absolute top-full left-0 mt-1 bg-white border border-gray-200 rounded shadow-lg z-10 min-w-[120px]">
                {detectors.map((d) => (
                  <button
                    key={d.name}
                    onClick={() => testOnDetector(d.name, d.url)}
                    className="w-full px-3 py-2 text-xs text-left hover:bg-gray-100 transition-colors"
                  >
                    {d.name}
                  </button>
                ))}
              </div>
            )}
          </div>
          <button
            onClick={onCopy}
            disabled={!text}
            className="p-1 text-gray-500 hover:text-emerald-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {copied ? <Icons.Check /> : <Icons.Copy />}
          </button>
        </div>
      </div>
      {loading && (
        <div className="flex-1 flex flex-col items-center justify-center bg-gray-50">
          <div className="w-6 h-6 border-2 border-emerald-200 border-t-emerald-600 rounded-full animate-spin mb-2" />
          <p className="text-xs text-gray-500">Generating variant...</p>
        </div>
      )}
      {!loading && (
        <textarea
          className="flex-1 p-4 text-sm text-gray-700 resize-none focus:outline-none bg-white"
          placeholder="Results will appear here..."
          value={text}
          readOnly
        />
      )}
      <div className="h-10 px-4 border-t border-gray-200 bg-gray-50 flex items-center text-xs text-gray-500">
        {text.length} characters
      </div>
    </div>
  );
}
