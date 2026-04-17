import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ちいかわ相関図メーカー",
  description: "人物・画像・関係性・グループを編集できる相関図ツール"
};

export default function RootLayout({
  children
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="ja">
      <body>{children}</body>
    </html>
  );
}
