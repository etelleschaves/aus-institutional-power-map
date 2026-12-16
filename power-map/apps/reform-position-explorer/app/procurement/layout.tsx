import type { Metadata } from 'next';

export const metadata: Metadata = {
  title: 'Commonwealth Procurement Landscape | MAW-AUS',
  description:
    'An evidence-backed view of FY2025–26 Commonwealth MAS Panel contract notices, agencies, suppliers, categories, and reported notice values.',
  openGraph: {
    title: 'Commonwealth Procurement Landscape | MAW-AUS',
    description:
      'Evidence-backed Commonwealth MAS Panel contract notices, with explicit source and interpretation boundaries.',
    type: 'website',
    url: '/procurement',
    images: [],
  },
  twitter: {
    card: 'summary',
    title: 'Commonwealth Procurement Landscape | MAW-AUS',
    description:
      'Evidence-backed Commonwealth MAS Panel contract notices, agencies, suppliers, and categories.',
    images: [],
  },
};

export default function ProcurementLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return children;
}
