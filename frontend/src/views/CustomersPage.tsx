import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { Button, Grid, Paper, Stack, TextField } from '@mui/material';
import AddIcon from '@mui/icons-material/Add';
import { DataGrid } from './DataGrid';
import { api, Customer, Page } from '../api';
import { Section } from '../ui/Section';

const empty = { name: '', document: '', phone: '', whatsapp: '', address: '', district: '', city: '', notes: '' };

export function CustomersPage() {
  const queryClient = useQueryClient();
  const [form, setForm] = useState(empty);
  const { data } = useQuery({ queryKey: ['customers'], queryFn: async () => (await api.get<Page<Customer>>('/customers')).data });
  const mutation = useMutation({
    mutationFn: async () => api.post('/customers', form),
    onSuccess: () => {
      setForm(empty);
      queryClient.invalidateQueries({ queryKey: ['customers'] });
    },
  });

  return (
    <Section title="Clientes" actions={<Button startIcon={<AddIcon />} variant="contained" onClick={() => mutation.mutate()}>Salvar cliente</Button>}>
      <Grid container spacing={2}>
        <Grid item xs={12} md={4}>
          <Paper elevation={0} sx={{ p: 2, border: '1px solid #d9e2ec' }}>
            <Stack spacing={2}>
              {Object.keys(empty).map((key) => (
                <TextField key={key} label={key} value={form[key as keyof typeof empty]} onChange={(event) => setForm({ ...form, [key]: event.target.value })} size="small" fullWidth />
              ))}
            </Stack>
          </Paper>
        </Grid>
        <Grid item xs={12} md={8}>
          <DataGrid rows={(data?.items ?? []) as unknown as Record<string, unknown>[]} columns={['id', 'name', 'document', 'whatsapp', 'district', 'city']} />
        </Grid>
      </Grid>
    </Section>
  );
}
