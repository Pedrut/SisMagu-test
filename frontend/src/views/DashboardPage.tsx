import { useQuery } from '@tanstack/react-query';
import { Box, Grid, Paper, Typography } from '@mui/material';
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { api, Dashboard } from '../api';
import { Section } from '../ui/Section';

function money(value: string | number) {
  return Number(value).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
}

export function DashboardPage() {
  const { data } = useQuery({
    queryKey: ['dashboard'],
    queryFn: async () => (await api.get<Dashboard>('/dashboard')).data,
  });

  const cards = [
    ['Vendas do dia', money(data?.sales_today ?? 0)],
    ['Vendas do mes', money(data?.sales_month ?? 0)],
    ['Estoque critico', data?.critical_stock ?? 0],
    ['Contas pendentes', data?.pending_accounts ?? 0],
    ['Pedidos abertos', data?.open_orders ?? 0],
  ];

  return (
    <Section title="Dashboard gerencial">
      <Grid container spacing={2}>
        {cards.map(([label, value]) => (
          <Grid item xs={12} sm={6} md={2.4} key={label}>
            <Paper elevation={0} sx={{ p: 2, border: '1px solid #d9e2ec', height: 112 }}>
              <Typography color="text.secondary" variant="body2">{label}</Typography>
              <Typography variant="h5" sx={{ mt: 1, fontWeight: 900 }}>{value}</Typography>
            </Paper>
          </Grid>
        ))}
        <Grid item xs={12} md={7}>
          <Paper elevation={0} sx={{ p: 2, border: '1px solid #d9e2ec', height: 360 }}>
            <Typography sx={{ fontWeight: 800, mb: 2 }}>Evolucao das vendas</Typography>
            <ResponsiveContainer width="100%" height="85%">
              <BarChart data={data?.sales_evolution ?? []}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="day" />
                <YAxis />
                <Tooltip formatter={(value) => money(Number(value))} />
                <Bar dataKey="total" fill="#1864ab" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>
        <Grid item xs={12} md={5}>
          <Paper elevation={0} sx={{ p: 2, border: '1px solid #d9e2ec', height: 360 }}>
            <Typography sx={{ fontWeight: 800, mb: 2 }}>Produtos mais vendidos</Typography>
            <Box sx={{ display: 'grid', gap: 1.5 }}>
              {(data?.top_products ?? []).map((product) => (
                <Box key={product.name} sx={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px solid #edf2f7', pb: 1 }}>
                  <Typography>{product.name}</Typography>
                  <Typography sx={{ fontWeight: 800 }}>{product.quantity}</Typography>
                </Box>
              ))}
            </Box>
          </Paper>
        </Grid>
      </Grid>
    </Section>
  );
}
