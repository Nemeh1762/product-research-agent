import type { Metadata } from "next";
import { Vazirmatn } from "next/font/google";
import "./globals.css";

// One font that has both Arabic and Latin letters.
const vazirmatn = Vazirmatn({
  variable: "--font-vazirmatn",
  subsets: ["arabic", "latin"],
});

export const metadata: Metadata = {
  title: "Product research agent",
  description: "Search, compare and recommend products with traceable sources",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className={`${vazirmatn.variable} antialiased`}>
      <body className="font-sans">{children}</body>
    </html>
  );
}
