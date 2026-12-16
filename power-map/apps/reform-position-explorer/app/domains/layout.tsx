import type { Metadata } from 'next';

export const metadata: Metadata = {
  title: 'Institutional Domains | MAW-AUS',
  description: 'A cross-domain directory of evidence-backed Australian institutional power applications.',
  openGraph: {
    title: 'Institutional Domains | MAW-AUS',
    description: 'One evidence architecture for multiple Australian institutional mechanisms.',
    type: 'website',
    url: '/domains',
    images: [],
  },
  twitter: {
    card: 'summary',
    title: 'Institutional Domains | MAW-AUS',
    description: 'One evidence architecture for multiple Australian institutional mechanisms.',
    images: [],
  },
};

export default function DomainsLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return children;
}
