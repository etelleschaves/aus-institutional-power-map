import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  metadataBase: new URL(process.env.NEXT_PUBLIC_SITE_URL ?? 'http://localhost:3000'),
  title: '2026 Reform Position Explorer | MAW-AUS',
  description:
    'An evidence-backed map of institutional positions on Australia’s 2026 superannuation performance-test reform.',
  openGraph: {
    title: '2026 Reform Position Explorer | MAW-AUS',
    description:
      'Evidence-backed institutional positions on Australia’s superannuation performance test.',
    type: 'website',
    url: '/',
    images: [{ url: '/og.png', width: 1200, height: 630 }],
  },
  twitter: {
    card: 'summary_large_image',
    title: '2026 Reform Position Explorer | MAW-AUS',
    description:
      'Evidence-backed institutional positions on Australia’s superannuation performance test.',
    images: ['/og.png'],
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en-AU">
      <body>{children}</body>
    </html>
  );
}
