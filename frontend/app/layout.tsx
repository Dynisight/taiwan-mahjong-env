// Modified 2026 by TW16 Mahjong Env contributors (see MODIFICATIONS.md).
import type { Metadata, Viewport } from "next";
import { AccountLoader } from "@/components/Account/AccountLoader";
import { LevelUpShow } from "@/components/Game/LevelUpShow";
import { Toasts } from "@/components/Game/Toasts";
import { LocaleSync } from "@/components/I18n/LocaleToggle";
import { SentryInit } from "@/components/Monitoring/SentryInit";
import { ServiceWorker } from "@/components/Pwa/ServiceWorker";
import "@/lib/fonts";
import "./globals.css";

export const metadata: Metadata = {
  title: "TW16 麻將",
  description: "台灣十六張麻將：線上對戰、AI 對手與牌技練習",
  applicationName: "TW16 麻將",
  authors: [{ name: "ShiYu Huang (黃士育)", url: "https://github.com/ShiYu0318" }],
  creator: "ShiYu Huang (黃士育)",
  appleWebApp: { capable: true, title: "TW16 麻將", statusBarStyle: "black-translucent" },
  icons: {
    icon: [{ url: "/icons/icon-192.png", sizes: "192x192" }],
    apple: "/icons/apple-touch-icon.png",
  },
};

export const viewport: Viewport = {
  themeColor: "#12302b",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="zh-Hant-TW">
      <body className="min-h-dvh antialiased">
        {children}
        <ServiceWorker />
        <LocaleSync />
        <AccountLoader />
        <SentryInit />
        <Toasts />
        <LevelUpShow />
      </body>
    </html>
  );
}
