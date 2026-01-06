// components/NewsImpactAnalyzer.js
import { useState } from "react";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Loader2 } from "lucide-react";

const LANGUAGES = [
  { code: "en", label: "English" },
  { code: "ar", label: "العربية" },
  { code: "es", label: "Español" }
];

export default function NewsImpactAnalyzer() {
  const [text, setText] = useState("");
  const [language, setLanguage] = useState("en");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const analyze = async () => {
    setLoading(true);
    try {
      const res = await fetch("/api/articles/analyze", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ content: text, lang: language }),
      });
      const data = await res.json();
      setResult(data);
    } catch (err) {
      console.error("Analysis error:", err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="w-full max-w-4xl mx-auto mt-12 space-y-6">
      <Card className="p-4 bg-white shadow-xl border-2 border-dashed border-neutral-300">
        <CardContent className="space-y-4">
          <h2 className="text-xl font-bold">📰 Paste Your News Article</h2>

          <div className="space-y-2">
            <label htmlFor="language" className="block font-semibold text-gray-700">
              🌍 Select Language
            </label>
            <select
              id="language"
              className="w-full rounded-md border border-gray-300 p-2"
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
            >
              {LANGUAGES.map((lang) => (
                <option key={lang.code} value={lang.code}>
                  {lang.label}
                </option>
              ))}
            </select>
          </div>

          <Textarea
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="Paste news text here..."
            rows={8}
            className="rounded-xl border-gray-300"
          />
          <Button
            onClick={analyze}
            className="w-full text-lg py-2"
            disabled={loading || !text.trim()}
          >
            {loading ? <><Loader2 className="mr-2 h-4 w-4 animate-spin" /> Analyzing...</> : "🚀 Analyze Impact"}
          </Button>
        </CardContent>
      </Card>

      {result && (
        <Card className="p-4 bg-gradient-to-br from-neutral-50 to-white border shadow-lg">
          <CardContent className="space-y-4">
            <div className="text-sm text-gray-500">🌍 Detected Language: <strong>{result.language}</strong></div>
            <div className="text-sm text-gray-500">📊 Predicted Sector Impact:</div>
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
              {Object.entries(result.predicted_impact).map(([sector, impact]) => (
                <div key={sector} className="border rounded-lg px-3 py-2 text-sm bg-neutral-100">
                  {impact} <strong>{sector.toUpperCase()}</strong>
                </div>
              ))}
            </div>
            <div className="text-sm text-gray-500">📈 Certainty Score: <strong>{result.certainty_score}%</strong></div>
            <div className="text-sm text-gray-500">🧠 AI Warning: <strong>{result.ai_warning}</strong></div>
            <div className="text-sm text-gray-500">📖 AI Insight:</div>
            <div className="whitespace-pre-wrap text-base bg-neutral-50 border rounded-lg p-3">
              {result.ai_result}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
