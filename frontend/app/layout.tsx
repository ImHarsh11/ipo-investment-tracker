import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = { title: "Kite IPO — Investment Tracker", description: "Personal IPO application tracker" };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) { return <html lang="en"><body>{children}</body></html>; }
