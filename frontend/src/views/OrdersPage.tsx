import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { Button, Grid, MenuItem, Paper, Stack, TextField } from '@mui/material';
import AddShoppingCartIcon from '@mui/icons-material/AddShoppingCart';
import { api, Customer, Order, Page, Product } from '../api';
import { Section } from '../ui/Section';
import { DataGrid } from './DataGrid';

export function OrdersPage() {
  const queryClient = useQueryClient();
  const [form, setForm] = useState({ customer_id: '', product_id: '', quantity: '1', payment_method: 'PIX' });
  const customers = useQuery({ queryKey: ['customers'], queryFn: async () => (await api.get<Page<Customer>>('/customers')).data });
  const products = useQuery({ queryKey: ['products'], queryFn: async () => (await api.get<Page<Product>>('/products')).data });
  const orders = useQuery({ queryKey: ['orders'], queryFn: async () => (await api.get<Page<Order>>('/orders')).data });
  const mutation = useMutation({
    mutationFn: async () => api.post('/orders', { customer_id: Number(form.customer_id), payment_method: form.payment_method, items: [{ product_id: Number(form.product_id), quantity: form.quantity }] }),
    onSuccess: () => {
      setForm({ customer_id: '', product_id: '', quantity: '1', payment_method: 'PIX' });
      queryClient.invalidateQueries({ queryKey: ['orders'] });
      queryClient.invalidateQueries({ queryKey: ['products'] });
    },
  });

  return (
    <Section title="Pedidos de venda">
      <Grid container spacing={2}>
        <Grid item xs={12} md={4}>
          <Paper elevation={0} sx={{ p: 2, border: '1px solid #d9e2ec' }}>
            <Stack spacing={2}>
              <TextField select label="Cliente" value={form.customer_id} onChange={(event) => setForm({ ...form, customer_id: event.target.value })} size="small">
                {(customers.data?.items ?? []).map((item) => <MenuItem key={item.id} value={item.id}>{item.name}</MenuItem>)}
              </TextField>
              <TextField select label="Produto" value={form.product_id} onChange={(event) => setForm({ ...form, product_id: event.target.value })} size="small">
                {(products.data?.items ?? []).map((item) => <MenuItem key={item.id} value={item.id}>{item.name}</MenuItem>)}
              </TextField>
              <TextField label="Quantidade" value={form.quantity} onChange={(event) => setForm({ ...form, quantity: event.target.value })} size="small" />
              <TextField select label="Pagamento" value={form.payment_method} onChange={(event) => setForm({ ...form, payment_method: event.target.value })} size="small">
                {['Dinheiro', 'PIX', 'Cartao', 'Boleto'].map((method) => <MenuItem key={method} value={method}>{method}</MenuItem>)}
              </TextField>
              <Button startIcon={<AddShoppingCartIcon />} variant="contained" onClick={() => mutation.mutate()}>Criar pedido</Button>
            </Stack>
          </Paper>
        </Grid>
        <Grid item xs={12} md={8}>
          <DataGrid rows={(orders.data?.items ?? []) as unknown as Record<string, unknown>[]} columns={['id', 'customer_id', 'status', 'payment_method', 'total', 'created_at']} />
        </Grid>
      </Grid>
    </Section>
  );
}
