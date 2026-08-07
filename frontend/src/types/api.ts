export interface ServiceSummary {
  id: string;
  name: string;
  description: string;
  category: string;
  provider: string;
  price: number;
  rating: number;
  trustScore: number;
  tags: string[];
}

export interface ServiceDetail extends ServiceSummary {
  longDescription: string;
  verification: string;
  responseTime: string;
  availability: string;
}

export interface ServiceCreatePayload {
  name: string;
  description: string;
  category: string;
  provider: string;
  price: number;
  rating?: number;
  trustScore?: number;
  tags?: string[];
}

export interface InvokePayload {
  serviceId: string;
  input: Record<string, unknown>;
}

export interface InvokeResponse {
  ok: boolean;
  message: string;
  invocationId: string;
}

export interface ProviderSummary {
  id: string;
  name: string;
  rating: number;
  trustScore: number;
  completedCalls: number;
  revenue: number;
  verification: string;
  badges: string[];
}

export interface WalletSummary {
  address: string;
  balance: number;
  network: string;
  pendingPayments: number;
  completedPayments: number;
  status: string;
}

export interface TransactionRecord {
  id: string;
  hash: string;
  provider: string;
  buyer: string;
  price: number;
  status: 'Completed' | 'Pending' | 'Failed';
  date: string;
  latency: string;
}

export interface AnalyticsSummary {
  servicesRegistered: number;
  providersOnline: number;
  revenue: number;
  transactions: number;
  marketHealth: number;
  systemStatus: string;
}
