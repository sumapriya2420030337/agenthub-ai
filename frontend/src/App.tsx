import { Suspense, lazy } from 'react';
import { Route, Routes } from 'react-router-dom';
import { MainLayout } from '@/layouts/MainLayout';
import { PageTransition } from '@/components/layout/PageTransition';
import { Spinner } from '@/components/ui/Spinner';

const HomePage = lazy(() => import('@/pages/HomePage').then((module) => ({ default: module.HomePage })));
const MarketplacePage = lazy(() => import('@/pages/MarketplacePage').then((module) => ({ default: module.MarketplacePage })));
const PublishPage = lazy(() => import('@/pages/PublishPage').then((module) => ({ default: module.PublishPage })));
const BrokerPage = lazy(() => import('@/pages/BrokerPage').then((module) => ({ default: module.BrokerPage })));
const LiveCommercePage = lazy(() => import('@/pages/LiveCommercePage').then((module) => ({ default: module.LiveCommercePage })));
const DashboardPage = lazy(() => import('@/pages/DashboardPage').then((module) => ({ default: module.DashboardPage })));
const ProvidersPage = lazy(() => import('@/pages/ProvidersPage').then((module) => ({ default: module.ProvidersPage })));
const WalletPage = lazy(() => import('@/pages/WalletPage').then((module) => ({ default: module.WalletPage })));
const TransactionsPage = lazy(() => import('@/pages/TransactionsPage').then((module) => ({ default: module.TransactionsPage })));
const SettingsPage = lazy(() => import('@/pages/SettingsPage').then((module) => ({ default: module.SettingsPage })));

function App() {
  return (
    <Routes>
      <Route element={<MainLayout />}>
        <Route
          path="/"
          element={
            <Suspense fallback={<div className="flex min-h-[40vh] items-center justify-center"><Spinner /></div>}>
              <PageTransition>
                <HomePage />
              </PageTransition>
            </Suspense>
          }
        />
        <Route
          path="/marketplace"
          element={
            <Suspense fallback={<div className="flex min-h-[40vh] items-center justify-center"><Spinner /></div>}>
              <PageTransition>
                <MarketplacePage />
              </PageTransition>
            </Suspense>
          }
        />
        <Route
          path="/publish"
          element={
            <Suspense fallback={<div className="flex min-h-[40vh] items-center justify-center"><Spinner /></div>}>
              <PageTransition>
                <PublishPage />
              </PageTransition>
            </Suspense>
          }
        />
        <Route
          path="/broker"
          element={
            <Suspense fallback={<div className="flex min-h-[40vh] items-center justify-center"><Spinner /></div>}>
              <PageTransition>
                <BrokerPage />
              </PageTransition>
            </Suspense>
          }
        />
        <Route
          path="/live-commerce"
          element={
            <Suspense fallback={<div className="flex min-h-[40vh] items-center justify-center"><Spinner /></div>}>
              <PageTransition>
                <LiveCommercePage />
              </PageTransition>
            </Suspense>
          }
        />
        <Route
          path="/dashboard"
          element={
            <Suspense fallback={<div className="flex min-h-[40vh] items-center justify-center"><Spinner /></div>}>
              <PageTransition>
                <DashboardPage />
              </PageTransition>
            </Suspense>
          }
        />
        <Route
          path="/providers"
          element={
            <Suspense fallback={<div className="flex min-h-[40vh] items-center justify-center"><Spinner /></div>}>
              <PageTransition>
                <ProvidersPage />
              </PageTransition>
            </Suspense>
          }
        />
        <Route
          path="/wallet"
          element={
            <Suspense fallback={<div className="flex min-h-[40vh] items-center justify-center"><Spinner /></div>}>
              <PageTransition>
                <WalletPage />
              </PageTransition>
            </Suspense>
          }
        />
        <Route
          path="/transactions"
          element={
            <Suspense fallback={<div className="flex min-h-[40vh] items-center justify-center"><Spinner /></div>}>
              <PageTransition>
                <TransactionsPage />
              </PageTransition>
            </Suspense>
          }
        />
        <Route
          path="/settings"
          element={
            <Suspense fallback={<div className="flex min-h-[40vh] items-center justify-center"><Spinner /></div>}>
              <PageTransition>
                <SettingsPage />
              </PageTransition>
            </Suspense>
          }
        />
      </Route>
    </Routes>
  );
}

export default App;
