// pages/index.js
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Textarea } from "@/components/ui/textarea";
import { Loader2, Settings } from "lucide-react";
import maplibregl from "maplibre-gl";
import Head from "next/head";
import { useEffect, useState } from "react";

const LANGUAGES = [
  { code: "en", label: "English" },
  { code: "ar", label: "العربية" },
  { code: "es", label: "Español" }
];

const REGIONS = ["global", "mena", "usa", "europe", "asia"];

export default function VeritasDashboard() {
  const [tab, setTab] = useState("insights");
  const [text, setText] = useState("");
  const [language, setLanguage] = useState("en");
  const [region, setRegion] = useState("mena");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [liveArticles, setLiveArticles] = useState([]);

  const analyze = async () => {
    setLoading(true);
    try {
      const res = await fetch("/api/v1/articles/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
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

  useEffect(() => {
    if (tab === "live") {
      let previousCount = 0;

      const fetchLiveFeed = async () => {
        try {
          const res = await fetch(`/api/v1/articles/live-news?region=${region}`);
          const data = await res.json();
          const current = data.data[region] || [];
          setLiveArticles(current);

          const newAlerts = current.filter(
            (a) =>
              a.analysis?.certainty_score >= 70 &&
              a.analysis?.ai_warning?.includes("⚠️")
          );

          if (newAlerts.length > previousCount) {
            const audio = new Audio("/alert.mp3");
            audio.play().catch(() => { });
            if (Notification.permission === "granted") {
              new Notification("⚠️ New AI Alert Detected", {
                body: `${newAlerts.length - previousCount} new urgent alerts found`,
                icon: "/veritas-logo-2.png"
              });
            } else if (Notification.permission !== "denied") {
              Notification.requestPermission();
            }
          }

          previousCount = newAlerts.length;
        } catch (err) {
          console.error("Live feed error:", err);
        }
      };

      fetchLiveFeed();
      const interval = setInterval(fetchLiveFeed, 30000);
      return () => clearInterval(interval);
    }
  }, [tab, region]);

  // Map Effect
  useEffect(() => {
    if (tab !== "impact") return;

    let map;
    const fetchMapData = async () => {
      try {
        const res = await fetch("/api/v1/map_alerts");
        const data = await res.json();

        map = new maplibregl.Map({
          container: "impact-map",
          style: "https://demotiles.maplibre.org/style.json",
          center: [0, 20],
          zoom: 1.5
        });

        data.forEach((point) => {
          const el = document.createElement("div");
          el.className = "alert-marker";
          el.style.backgroundColor = point.certainty > 80 ? "red" : "orange";
          el.style.width = `${Math.min(20, 8 + point.certainty / 5)}px`;
          el.style.height = `${Math.min(20, 8 + point.certainty / 5)}px`;
          el.style.borderRadius = "50%";
          el.style.border = "2px solid white";

          const popup = new maplibregl.Popup({ offset: 15 }).setHTML(`
            <strong>${point.country}</strong><br />
            ${point.title}<br/>
            Certainty: ${point.certainty}%<br/>
            ${point.warning}<br/>
            <a href="${point.url}" target="_blank" class="text-blue-500 hover:underline">Read article</a>
          `);

          new maplibregl.Marker(el)
            .setLngLat([point.lng, point.lat])
            .setPopup(popup)
            .addTo(map);
        });

      } catch (err) {
        console.error("Failed to load map data:", err);
      }
    };

    fetchMapData();

    return () => {
      if (map) map.remove();
    };
  }, [tab]);

  return (
    <>
      <Head>
        <title>Veritas AI News Dashboard</title>
        <meta name="description" content="Uncover real-world impact behind headlines with Veritas AI." />
      </Head>

      <div className="min-h-screen bg-background text-foreground">
        {/* Topbar */}
        <header className="flex items-center justify-between p-4 border-b shadow-sm bg-white dark:bg-gray-900">
          <div className="flex items-center gap-3">
            <img src="/veritas-logo-2.png" alt="Veritas AI" className="h-10 w-auto" />
            <span className="text-2xl font-bold tracking-tight text-primary">Veritas</span>
          </div>

          <div className="flex items-center gap-4">
            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
              className="rounded-md border px-2 py-1 text-sm dark:bg-gray-800 dark:text-white"
            >
              {LANGUAGES.map((lang) => (
                <option key={lang.code} value={lang.code}>
                  {lang.label}
                </option>
              ))}
            </select>
            <Button variant="ghost" size="icon">
              <Settings className="h-5 w-5" />
            </Button>
          </div>
        </header>

        {/* Tabs */}
        <main className="p-4">
          <Tabs value={tab} onValueChange={setTab} className="w-full">
            <TabsList className="grid w-full grid-cols-4 mb-4">
              <TabsTrigger value="live">🔴 Live Feed</TabsTrigger>
              <TabsTrigger value="alerts">⚠️ Alerts</TabsTrigger>
              <TabsTrigger value="insights">📊 Insights</TabsTrigger>
              <TabsTrigger value="impact">🌍 Impact Map</TabsTrigger>
            </TabsList>

            {/* Live Feed Tab */}
            <TabsContent value="live">
              <div className="mb-4">
                <Label className="text-sm font-medium">🌍 Region:</Label>
                <select
                  value={region}
                  onChange={(e) => setRegion(e.target.value)}
                  className="ml-2 border px-2 py-1 rounded-md text-sm"
                >
                  {REGIONS.map((r) => <option key={r} value={r}>{r.toUpperCase()}</option>)}
                </select>
              </div>
              <div className="grid gap-4">
                {liveArticles.map((article, i) => (
                  <Card key={i} className="bg-white border shadow-sm">
                    <CardContent className="p-4 space-y-2">
                      <div className="text-sm text-gray-500">{new Date(article.published_at).toLocaleString()}</div>
                      <h3 className="text-lg font-semibold text-gray-800">{article.title}</h3>
                      <p className="text-sm text-gray-700 line-clamp-3">{article.analysis?.ai_result}</p>
                      <div className="flex flex-wrap gap-2 mt-2">
                        <Badge variant="outline">📈 Certainty: {article.analysis?.certainty_score}%</Badge>
                        <Badge variant={article.analysis?.ai_warning?.includes("⚠️") ? "destructive" : "default"}>{article.analysis?.ai_warning}</Badge>
                      </div>
                      <a href={article.url} target="_blank" rel="noopener noreferrer" className="text-sm text-blue-600 underline">Read full article</a>
                    </CardContent>
                  </Card>
                ))}
                {liveArticles.length === 0 && <p className="text-sm text-gray-500">No live articles found for this region.</p>}
              </div>
            </TabsContent>

            {/* Alerts Tab */}
            <TabsContent value="alerts">
              <div className="mb-4">
                <Label className="text-sm font-medium">⚠️ Showing high-certainty alerts (≥70% + warning)</Label>
              </div>
              <div className="grid gap-4">
                {liveArticles
                  .filter(
                    (a) =>
                      a.analysis?.certainty_score >= 70 &&
                      a.analysis?.ai_warning?.includes("⚠️")
                  )
                  .map((article, i) => (
                    <Card key={i} className="bg-white border-l-4 border-red-500 shadow-sm relative">
                      <CardContent className="p-4 space-y-2">
                        <button
                          onClick={() =>
                            setLiveArticles((prev) =>
                              prev.filter((_, index) => index !== i)
                            )
                          }
                          className="absolute top-2 right-2 text-sm text-red-400 hover:text-red-600"
                          aria-label="Dismiss alert"
                        >
                          ❌
                        </button>
                        <div className="text-sm text-gray-500">{new Date(article.published_at).toLocaleString()}</div>
                        <h3 className="text-lg font-semibold text-red-800">{article.title}</h3>
                        <p className="text-sm text-gray-700 line-clamp-3">{article.analysis?.ai_result}</p>
                        <div className="flex flex-wrap gap-2 mt-2">
                          <Badge variant="destructive">⚠️ {article.analysis?.ai_warning}</Badge>
                          <Badge variant="outline">📈 Certainty: {article.analysis?.certainty_score}%</Badge>
                          <Badge variant="outline">🌍 Source: {article.source || "Unknown"}</Badge>
                        </div>
                        <a
                          href={article.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-sm text-blue-600 underline"
                        >
                          Read full article
                        </a>
                      </CardContent>
                    </Card>
                  ))}
                {liveArticles.filter(
                  (a) =>
                    a.analysis?.certainty_score >= 70 &&
                    a.analysis?.ai_warning?.includes("⚠️")
                ).length === 0 && (
                    <p className="text-sm text-gray-500">No urgent alerts found at this moment.</p>
                  )}
              </div>
            </TabsContent>

            {/* Insights Tab */}
            <TabsContent value="insights">
              <div className="space-y-10 max-w-5xl mx-auto">
                <Card className="bg-white shadow-lg border">
                  <CardContent className="p-6 space-y-6">
                    <div className="space-y-2">
                      <Label htmlFor="news-input" className="text-lg font-medium">📰 Paste News Article</Label>
                      <Textarea
                        id="news-input"
                        rows={10}
                        placeholder="Paste the news text here..."
                        className="rounded-lg border border-gray-300"
                        value={text}
                        onChange={(e) => setText(e.target.value)}
                      />
                    </div>

                    <Button
                      onClick={analyze}
                      disabled={loading || !text.trim()}
                      className="w-full text-lg py-3"
                    >
                      {loading ? <><Loader2 className="animate-spin mr-2 h-5 w-5" /> Analyzing...</> : "🚀 Analyze News Impact"}
                    </Button>
                  </CardContent>
                </Card>

                {result && (
                  <Card className="bg-white shadow-xl border">
                    <CardContent className="p-6 space-y-4">
                      <div className="flex flex-wrap gap-3">
                        <Badge variant="outline">🌍 Language: {result.language}</Badge>
                        <Badge variant="outline">📈 Certainty: {result.certainty_score}%</Badge>
                        <Badge variant={result.ai_warning?.includes("⚠️") ? "destructive" : "default"}>
                          {result.ai_warning}
                        </Badge>
                      </div>

                      <div>
                        <Label className="font-semibold text-base">Predicted Impact by Sector:</Label>
                        <ul className="list-disc ml-6 mt-1 text-sm">
                          {Object.entries(result.predicted_impact).map(([sector, impact]) => (
                            <li key={sector}><strong>{sector.toUpperCase()}:</strong> {impact}</li>
                          ))}
                        </ul>
                      </div>

                      <div>
                        <Label className="font-semibold text-base">🧠 AI Insight:</Label>
                        <p className="mt-2 text-gray-700 whitespace-pre-line text-sm">
                          {result.ai_result}
                        </p>
                      </div>
                    </CardContent>
                  </Card>
                )}
              </div>
            </TabsContent>

            {/* Impact Map Tab */}
            <TabsContent value="impact">
              <div className="h-[600px] w-full rounded border overflow-hidden relative">
                <div id="impact-map" className="h-full w-full" />
              </div>
            </TabsContent>
          </Tabs>
        </main>
      </div>
    </>
  );
}