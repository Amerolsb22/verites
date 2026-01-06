import { Html, Head, Main, NextScript } from "next/document";

export default function Document() {
  return (
    <Html lang="en">
      <Head>
        {/* SEO Meta Tags */}
        <meta name="description" content="Veritas-Live — Real-time, AI-enhanced news analysis and predictions." />
        <meta name="keywords" content="Veritas-Live, News, Predictions, AI News, Real-time News" />
        <meta name="author" content="Veritas-Live Team" />
        <meta name="robots" content="index, follow" />

        {/* Open Graph Meta Tags */}
        <meta property="og:title" content="Veritas-Live — See The Future of News" />
        <meta property="og:description" content="Real-time AI-enhanced news analysis and predictive insights at your fingertips." />
        <meta property="og:image" content="/og-image.png" /> {/* You'll upload this image */}
        <meta property="og:url" content="https://veritas-live.com" />
        <meta property="og:type" content="website" />

        {/* Twitter Card Tags */}
        <meta name="twitter:card" content="summary_large_image" />
        <meta name="twitter:title" content="Veritas-Live — See The Future of News" />
        <meta name="twitter:description" content="Real-time AI-enhanced news analysis and predictive insights at your fingertips." />
        <meta name="twitter:image" content="/og-image.png" />

        {/* MapLibre GL CSS */}
        <link
          rel="stylesheet"
          href="https://unpkg.com/maplibre-gl@2.4.0/dist/maplibre-gl.css"
        />
      </Head>
      <body className="bg-white dark:bg-dark text-black dark:text-white">
        <Main />
        <NextScript />
      </body>
    </Html>
  );
}