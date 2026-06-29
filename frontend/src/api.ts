import axios from 'axios';

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL ?? 'http://localhost:8000/api/v1',
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export type Page<T> = {
  items: T[];
  total: number;
  page: number;
  size: number;
};

export type Dashboard = {
  sales_today: string;
  sales_month: string;
  critical_stock: number;
  pending_accounts: number;
  open_orders: number;
  top_products: { name: string; quantity: number }[];
  sales_evolution: { day: string; total: number }[];
};

export type Customer = {
  id: number;
  name: string;
  document: string;
  phone?: string;
  whatsapp?: string;
  address: string;
  district: string;
  city: string;
  notes?: string;
};

export type Product = {
  id: number;
  name: string;
  internal_code: string;
  category: string;
  brand?: string;
  unit: string;
  sale_price: string;
  cost_price: string;
  minimum_stock: string;
  current_stock: string;
  is_active: boolean;
};

export type Order = {
  id: number;
  customer_id: number;
  courier_id?: number;
  status: string;
  payment_method: string;
  total: string;
  created_at: string;
};
