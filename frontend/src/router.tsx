import { createBrowserRouter, Navigate } from 'react-router-dom';
import { AppLayout } from './ui/AppLayout';
import { LoginPage } from './views/LoginPage';
import { DashboardPage } from './views/DashboardPage';
import { CustomersPage } from './views/CustomersPage';
import { ProductsPage } from './views/ProductsPage';
import { OrdersPage } from './views/OrdersPage';
import { FinancePage } from './views/FinancePage';
import { DirectoryPage } from './views/DirectoryPage';

const Protected = ({ children }: { children: JSX.Element }) => {
  return localStorage.getItem('token') ? children : <Navigate to="/login" replace />;
};

export const router = createBrowserRouter([
  { path: '/login', element: <LoginPage /> },
  {
    path: '/',
    element: (
      <Protected>
        <AppLayout />
      </Protected>
    ),
    children: [
      { index: true, element: <DashboardPage /> },
      { path: 'clientes', element: <CustomersPage /> },
      { path: 'produtos', element: <ProductsPage /> },
      { path: 'pedidos', element: <OrdersPage /> },
      { path: 'financeiro', element: <FinancePage /> },
      { path: 'cadastros', element: <DirectoryPage /> },
    ],
  },
]);
