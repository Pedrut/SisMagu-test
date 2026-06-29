import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { Button, Grid, Paper, Stack, TextField, Typography } from '@mui/material';
import SaveIcon from '@mui/icons-material/Save';
import { api, Page } from '../api';
import { Section } from '../ui/Section';
import { DataGrid } from './DataGrid';

export function DirectoryPage() {
  const queryClient = useQueryClient();
  const [supplier, setSupplier] = useState({ legal_name: '', trade_name: '', cnpj: '', phone: '', email: '', address: '' });
  const [courier, setCourier] = useState({ name: '', cpf: '', phone: '', vehicle: '', plate: '', is_active: true });
  const suppliers = useQuery({ queryKey: ['suppliers'], queryFn: async () => (await api.get<Page<Record<string, unknown>>>('/suppliers')).data });
  const couriers = useQuery({ queryKey: ['couriers'], queryFn: async () => (await api.get<Page<Record<string, unknown>>>('/couriers')).data });
  const supplierMutation = useMutation({ mutationFn: async () => api.post('/suppliers', supplier), onSuccess: () => queryClient.invalidateQueries({ queryKey: ['suppliers'] }) });
  const courierMutation = useMutation({ mutationFn: async () => api.post('/couriers', courier), onSuccess: () => queryClient.invalidateQueries({ queryKey: ['couriers'] }) });

  return (
    <Section title="Fornecedores e entregadores">
      <Grid container spacing={2}>
        <Grid item xs={12} md={4}>
          <Paper elevation={0} sx={{ p: 2, border: '1px solid #d9e2ec', mb: 2 }}>
            <Typography sx={{ fontWeight: 800, mb: 2 }}>Fornecedor</Typography>
            <Stack spacing={2}>
              {Object.keys(supplier).map((key) => <TextField key={key} label={key} value={supplier[key as keyof typeof supplier]} onChange={(event) => setSupplier({ ...supplier, [key]: event.target.value })} size="small" />)}
              <Button startIcon={<SaveIcon />} variant="contained" onClick={() => supplierMutation.mutate()}>Salvar fornecedor</Button>
            </Stack>
          </Paper>
          <Paper elevation={0} sx={{ p: 2, border: '1px solid #d9e2ec' }}>
            <Typography sx={{ fontWeight: 800, mb: 2 }}>Entregador</Typography>
            <Stack spacing={2}>
              {Object.keys(courier).filter((key) => key !== 'is_active').map((key) => <TextField key={key} label={key} value={String(courier[key as keyof typeof courier])} onChange={(event) => setCourier({ ...courier, [key]: event.target.value })} size="small" />)}
              <Button startIcon={<SaveIcon />} variant="contained" onClick={() => courierMutation.mutate()}>Salvar entregador</Button>
            </Stack>
          </Paper>
        </Grid>
        <Grid item xs={12} md={8}>
          <Grid container spacing={2}>
            <Grid item xs={12}><DataGrid rows={suppliers.data?.items ?? []} columns={['id', 'legal_name', 'trade_name', 'cnpj', 'phone']} /></Grid>
            <Grid item xs={12}><DataGrid rows={couriers.data?.items ?? []} columns={['id', 'name', 'cpf', 'phone', 'vehicle', 'plate']} /></Grid>
          </Grid>
        </Grid>
      </Grid>
    </Section>
  );
}
