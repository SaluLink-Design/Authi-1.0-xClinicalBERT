import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'Authi 1.0 - Clinical Note Analysis',
  description: 'AI-powered clinical note analysis using ClinicalBERT',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="antialiased">{children}</body>
    </html>
  );
}

