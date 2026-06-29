import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { Button, Grid, MenuItem, Paper, Stack, TextField } from '@mui/material';
import AccountBalanceWalletIcon from '@mui/icons-material/AccountBalanceWallet';
import { api, Page } from '../api';
import { Section } from '../ui/Section';
import { DataGrid } from './DataGrid';

export function FinancePage() {
  const queryClient = useQueryClient();
  const [account, setAccount] = useState({ kind: 'receivable', description: '', amount: '0', due_date: new Date().toISOString().slice(0, 10), status: 'open' });
  const accounts = useQuery({ queryKey: ['accounts'], queryFn: async () => (await api.get<Page<Record<string, unknown>>>('/accounts')).data });
  const mutation = useMutation({ mutationFn: async () => api.post('/accounts', account), onSuccess: () => queryClient.invalidateQueries({ queryKey: ['accounts'] }) });

  return (
    <Section title="Financeiro">
      <Grid container spacing={2}>
        <Grid item xs={12} md={4}>
          <Paper elevation={0} sx={{ p: 2, border: '1px solid #d9e2ec' }}>
            <Stack spacing={2}>
              <TextField select label="Tipo" value={account.kind} onChange={(event) => setAccount({ ...account, kind: event.target.value })} size="small">
                <MenuItem value="receivable">Conta a receber</MenuItem>
                <MenuItem value="payable">Conta a pagar</MenuItem>
              </TextField>
              <TextField label="Descricao" value={account.description} onChange={(event) => setAccount({ ...account, description: event.target.value })} size="small" />
              <TextField label="Valor" value={account.amount} onChange={(event) => setAccount({ ...account, amount: event.target.value })} size="small" />
              <TextField type="date" label="Vencimento" value={account.due_date} onChange={(event) => setAccount({ ...account, due_date: event.target.value })} size="small" InputLabelProps={{ shrink: true }} />
              <Button startIcon={<AccountBalanceWalletIcon />} variant="contained" onClick={() => mutation.mutate()}>Salvar conta</Button>
            </Stack>
          </Paper>
        </Grid>
        <Grid item xs={12} md={8}>
          <DataGrid rows={accounts.data?.items ?? []} columns={['id', 'kind', 'description', 'amount', 'due_date', 'status']} />
        </Grid>
      </Grid>
    </Section>
  );
}
