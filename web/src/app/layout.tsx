import type { Metadata } from "next";
import { Cormorant_Garamond, Lemonada } from "next/font/google";
import "./globals.css";

const cormorant = Cormorant_Garamond({
  subsets: ["latin"],
  weight: ["300", "400", "500", "600", "700"],
  variable: "--font-editorial",
});

const lemonada = Lemonada({
  subsets: ["latin"],
  weight: ["300", "400", "500", "600", "700"],
  variable: "--font-lemon",
});

export const metadata: Metadata = {
  title: "PLATE-E-FIED | License Plate Detection",
  description: "AI-powered license plate recognition",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className={`${cormorant.variable} ${lemonada.variable} font-body antialiased`}>
        {children}
      </body>
    </html>
  );
}
