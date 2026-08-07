import type {
  AnalyticsSummary,
  InvokePayload,
  InvokeResponse,
  ProviderSummary,
  ServiceCreatePayload,
  ServiceDetail,
  ServiceSummary,
  TransactionRecord,
  WalletSummary,
} from '@/types/api';

const mockServices: ServiceSummary[] = [
  {
    id: 'svc-1',
    name: 'AI Negotiation Broker',
    description: 'Automates multi-agent negotiation and route selection for premium commerce deals.',
    category: 'Agents',
    provider: 'NeoLedger',
    price: 0.42,
    rating: 4.9,
    trustScore: 98,
    tags: ['Fast', 'High Trust', 'x402 Ready'],
  },
  {
    id: 'svc-2',
    name: 'Secure Wallet Router',
    description: 'Routes funds across secure wallets with policy-based execution and auditability.',
    category: 'Payments',
    provider: 'VaultCore',
    price: 0.18,
    rating: 4.8,
    trustScore: 95,
    tags: ['Secure', 'Low Latency'],
  },
  {
    id: 'svc-3',
    name: 'Latency Optimizer',
    description: 'Finds the fastest provider path for mission-critical commerce execution.',
    category: 'Infra',
    provider: 'FluxGrid',
    price: 0.24,
    rating: 4.7,
    trustScore: 92,
    tags: ['Optimized', 'Reliable'],
  },
];

const mockProviders: ProviderSummary[] = [
  {
    id: 'prov-1',
    name: 'Northwind AI',
    rating: 4.9,
    trustScore: 98,
    completedCalls: 12400,
    revenue: 482000,
    verification: 'Verified',
    badges: ['Fast', 'High Trust', 'x402 Ready'],
  },
  {
    id: 'prov-2',
    name: 'Aegis Labs',
    rating: 4.8,
    trustScore: 95,
    completedCalls: 9800,
    revenue: 336000,
    verification: 'Audited',
    badges: ['Secure', 'Low Latency', 'Trusted'],
  },
  {
    id: 'prov-3',
    name: 'Helio Commerce',
    rating: 4.7,
    trustScore: 92,
    completedCalls: 7100,
    revenue: 224000,
    verification: 'Pending',
    badges: ['Scaling', 'Stable', 'ROI Focused'],
  },
];

const mockWallet: WalletSummary = {
  address: '0xA1C2D3F4E5B6C7D8E9F0A1B2C3D4E5F6A7B8C9D0',
  balance: 8420,
  network: 'Algorand Testnet',
  pendingPayments: 1240,
  completedPayments: 14980,
  status: 'Secure',
};

const mockTransactions: TransactionRecord[] = [
  { id: 'tx-401', hash: '0x9b7f…42a1', provider: 'Northwind AI', buyer: 'Mina Chen', price: 4200, status: 'Completed', date: '2026-08-07', latency: '42ms' },
  { id: 'tx-402', hash: '0x1c3d…8fa2', provider: 'Aegis Labs', buyer: 'Jon Park', price: 1980, status: 'Pending', date: '2026-08-06', latency: '68ms' },
  { id: 'tx-403', hash: '0x4ef2…0b73', provider: 'Helio Commerce', buyer: 'Jules Ortiz', price: 860, status: 'Failed', date: '2026-08-05', latency: '112ms' },
];

const mockAnalytics: AnalyticsSummary = {
  servicesRegistered: 128,
  providersOnline: 42,
  revenue: 3.8,
  transactions: 9200,
  marketHealth: 92,
  systemStatus: 'Nominal',
};

const delay = (ms = 400) => new Promise((resolve) => window.setTimeout(resolve, ms));

export const agentApi = {
  getServices: async (): Promise<ServiceSummary[]> => {
    await delay();
    return mockServices;
  },

  getServiceById: async (id: string): Promise<ServiceDetail> => {
    await delay();
    const service = mockServices.find((entry) => entry.id === id);
    if (!service) {
      throw new Error('Service not found');
    }
    return {
      ...service,
      longDescription: `${service.description} This endpoint is prepared for live backend integration.`,
      verification: 'Verified',
      responseTime: '120ms',
      availability: '99.8%',
    };
  },

  createService: async (payload: ServiceCreatePayload): Promise<ServiceDetail> => {
    await delay();
    const created: ServiceDetail = {
      id: `svc-${Date.now()}`,
      name: payload.name,
      description: payload.description,
      category: payload.category,
      provider: payload.provider,
      price: payload.price,
      rating: payload.rating ?? 4.8,
      trustScore: payload.trustScore ?? 94,
      tags: payload.tags ?? ['New', 'Integration Ready'],
      longDescription: payload.description,
      verification: 'Pending',
      responseTime: '150ms',
      availability: '98.5%',
    };
    mockServices.push(created);
    return created;
  },

  invokeService: async (payload: InvokePayload): Promise<InvokeResponse> => {
    await delay();
    return {
      ok: true,
      message: `Invocation accepted for ${payload.serviceId}`,
      invocationId: `inv-${Date.now()}`,
    };
  },

  getProviders: async (): Promise<ProviderSummary[]> => {
    await delay();
    return mockProviders;
  },

  getWallet: async (): Promise<WalletSummary> => {
    await delay();
    return mockWallet;
  },

  getTransactions: async (): Promise<TransactionRecord[]> => {
    await delay();
    return mockTransactions;
  },

  getAnalytics: async (): Promise<AnalyticsSummary> => {
    await delay();
    return mockAnalytics;
  },
};
