import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Saveetha Buddy — Your Campus. Your Language. Your Buddy.",
  description:
    "Independent prototype multilingual, multimodal campus support assistant for Saveetha University & SIMATS Engineering.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link
          rel="preconnect"
          href="https://fonts.gstatic.com"
          crossOrigin="anonymous"
        />
        <link
          href="https://fonts.googleapis.com/css2?family=Afacad+Flux:wght@600;700&family=Instrument+Sans:wght@400;500;600&family=Noto+Sans+Devanagari:wght@400;600&family=Noto+Sans+Tamil:wght@400;600&family=Noto+Sans+Telugu:wght@400;600&family=Source+Code+Pro:wght@500&display=swap"
          rel="stylesheet"
        />
      </head>
      <body className="font-sans antialiased bg-light-surface text-light-on-surface dark:bg-dark-surface dark:text-slate-100">
        {children}
      </body>
    </html>
  );
}
